"""Frozen pre-series replay across regions and both ban phases; no model fitting."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender')]
from analysis_data import load_clean_tables
from ban_history import BanHistory
from ban_planner import BanPlanner,CONTEXTUAL_BAN_VERSION
from content_based import ContentBasedRecommender
from draft_advisor import DraftAdvisor,AdvisorPolicy
from draft_meta import MetaPolicy,patch_code
from draft_quality import quality_report
from draft_states import build_states
from evaluate_draft_policy import assign_observed
from historical_recommender import HistoricalRecommender
from simulate_draft_match import DraftState

METHODS=['v5','phase_frequency','reciprocal_rank_union']
PROTECTED=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db','models/draft_model.pkl','models/snowball_model.pkl']


def fingerprints():return {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in PROTECTED}


def average_ranks(values):
    groups=defaultdict(list)
    for c,v in values.items():groups[v].append(c)
    output={};offset=1
    for value in sorted(groups,reverse=True):
        names=groups[value];rank=offset+(len(names)-1)/2
        for c in names:output[c]=rank
        offset+=len(names)
    return output


def compare(rows):
    trial=rows['reciprocal_rank_union'];baseline=rows['v5'];phase=rows['phase_frequency']
    checks={}
    keys=['recall_at_5','macro_champion_recall5']
    checks['overall_micro_macro_at_least_v5']=all(trial['overall'][k]>=baseline['overall'][k] for k in keys)
    checks['overall_micro_improves_v5']=trial['overall']['recall_at_5']>baseline['overall']['recall_at_5']
    checks['overall_micro_macro_at_least_phase']=all(trial['overall'][k]>=phase['overall'][k] for k in keys)
    for field in ['region','phase']:
        checks[field+'_micro_macro_at_least_v5']=all(trial[field][g][k]>=baseline[field][g][k] for g in baseline[field] for k in keys)
    return checks


def main():
    protocol=json.loads((OUT/'protocol.json').read_text(encoding='utf-8'))
    assert CONTEXTUAL_BAN_VERSION=='fixed_capacity_standalone_evidence_v5'
    started=perf_counter();before=fingerprints()
    _,matches,players=load_clean_tables()
    dates=pd.to_datetime(matches.date,utc=True)
    duration=pd.to_numeric(matches.gamelength,errors='coerce')
    ends=(dates+pd.to_timedelta(duration.where(duration.gt(0)),unit='s')).groupby(matches.gameid).max()
    selected=[];builders={}
    for region in protocol['regions']:
        states,builder=build_states(matches,region);builders[region]=builder
        groups=defaultdict(list)
        for s in states:
            if s['date'].startswith(str(protocol['year'])):groups[s['series_id']].append(s)
        eligible=[]
        for sid,group in groups.items():
            start=min(pd.Timestamp(s['date']) for s in group);target=group[0]['patch']
            past=matches[matches.gameid.isin(ends[ends.lt(start)].index)&matches.league.str.upper().eq(region)]
            if past.empty:continue
            if patch_code(past.sort_values('date').iloc[-1].patch)!=target:continue
            if past[past.patch.map(patch_code).eq(target)].gameid.nunique()<10:continue
            eligible.append((start,sid,group))
        eligible.sort(key=lambda x:(x[0],x[1]))
        indices=sorted({round(i*(len(eligible)-1)/3) for i in range(4)}) if eligible else []
        for block,index in enumerate(indices):selected.append((region,block,*eligible[index]))
    # Persist selection before rankings/labels are evaluated.
    selection=[{'region':r,'time_block':b,'series_id':sid,'start':str(start),
                'gameid':min(g,key=lambda s:(s['date'],s['gameid']))['gameid']} for r,b,start,sid,g in selected]
    (OUT/'selection.json').write_text(json.dumps(selection,indent=2),encoding='utf-8')
    queries=[];manifest=[];skipped=[]
    for index,(region,block,start,sid,group) in enumerate(selected):
        past=matches[matches.gameid.isin(ends[ends.lt(start)].index)&matches.league.str.upper().eq(region)].copy()
        p=players[players.gameid.isin(past.gameid)].copy();target_ids={s['gameid'] for s in group}
        assert not target_ids&set(past.gameid)
        advisor=DraftAdvisor(historical=HistoricalRecommender.from_frames(past,p,min_games=1),
            content=ContentBasedRecommender(players=p,min_games=5),policy=AdvisorPolicy(candidate_min_games=1),
            meta_policy=MetaPolicy(as_of=(start-pd.Timedelta(nanoseconds=1)).isoformat()),explain_matchups=False)
        snapshot=advisor.context(region)[0];history=BanHistory(snapshot)
        gameid=selection[index]['gameid'];states=sorted([s for s in group if s['gameid']==gameid],key=lambda s:s['turn'])
        first=states[0];actor=first['actor_side'].lower();other=BanPlanner.other(actor)
        names={actor:first['actor_team'],other:first['opponent_team']}
        rosters={side:(snapshot.roster(team) or {}).get('players',{}) for side,team in names.items()}
        planner=BanPlanner(advisor,rosters,names,region)
        manifest.append({'region':region,'series_id':sid,'start':str(start),'target_gameids':sorted(target_ids),
            'training_gameids':sorted(set(past.gameid)),'latest_training_end':str(ends.loc[list(set(past.gameid))].max()),
            'snapshot':snapshot.metadata()})
        for s in states:
            if s['action']!='ban':continue
            actor=s['actor_side'].lower();enemy=BanPlanner.other(actor)
            state=DraftState(first_side=s['first_pick_side'].lower(),used_champions=s['used_champions'])
            state.history=[{}]*(s['turn']-1)
            for side,key in [(actor,'own'),(enemy,'enemy')]:
                state.picks[side]=assign_observed(s[key+'_picks'],snapshot)
                state.bans[side]=list(s[key+'_bans'])
            if any(snapshot.role_probabilities(c).get(role,0)<=0 for side in state.picks for role,c in state.picks[side].items()):
                skipped.append({'gameid':gameid,'turn':s['turn'],'reason':'revealed_pick_role_unknown_in_frozen_history'});continue
            assert set(state.unavailable)==set(s['unavailable'])
            base=planner.contextual(state,actor);context={r['champion']:r['contextual_score'] for r in base}
            tiers={r['champion']:r['ban_evidence']['priority_tier'] for r in base}
            pool=set(context)|{r['champion'] for r in history.pool(state.unavailable,min_games=5)}
            phase=1 if s['turn']<=6 else 2;counts=history.counts[f'phase{phase}']
            cr=average_ranks(context);pr=average_ranks({c:counts[c] for c in pool})
            score={c:(1/cr[c] if c in cr else 0)+1/pr[c] for c in pool}
            orders={'v5':[r['champion'] for r in base],
                'phase_frequency':sorted(pool,key=lambda c:(tiers.get(c,0),-counts[c],c)),
                'reciprocal_rank_union':sorted(pool,key=lambda c:(tiers.get(c,0),-score[c],c))}
            target=s['target_champion'];support=history.counts['all'][target]
            q={'series_id':sid,'gameid':gameid,'turn':s['turn'],'target':target,'region':region,'patch':s['patch'],
               'phase':phase,'time_block':block,'history_support':'zero' if support==0 else '1_to_4' if support<5 else '5_plus',
               'history_ban_games':support,'unavailable':sorted(state.unavailable),'context_tiers':tiers,'union_pool':sorted(pool),'methods':{}}
            for method,order in orders.items():
                assert not set(order)&set(state.unavailable)
                assert all(tiers.get(a,0)<=tiers.get(b,0) for a,b in zip(order,order[1:]))
                q['methods'][method]={'rank':order.index(target)+1 if target in order else None,'top5':order[:5]}
            queries.append(q)
        print(f'{index+1}/{len(selected)} {region} {snapshot.target_patch}: {len(queries)} queries',flush=True)
        (OUT/'queries.jsonl').write_text(''.join(json.dumps(q,ensure_ascii=False)+'\n' for q in queries),encoding='utf-8')
    reports={method:quality_report([{**q,'rank':q['methods'][method]['rank']} for q in queries]) for method in METHODS}
    gates=compare(reports);pairs=defaultdict(lambda:[0,0])
    for q in queries:
        for i,m in enumerate(['v5','reciprocal_rank_union']):
            rank=q['methods'][m]['rank'];pairs[q['series_id']][i]+=rank is not None and rank<=5
    paired={'wins':sum(b>a for a,b in pairs.values()),'ties':sum(b==a for a,b in pairs.values()),'losses':sum(b<a for a,b in pairs.values())}
    gates['series_wins_at_least_losses']=paired['wins']>=paired['losses']
    assert before==fingerprints()
    result={'protocol':protocol,'methods':reports,'manifest':manifest,'builder':builders,'skipped_queries':skipped,
        'paired_vs_v5':paired,'gates':gates,'ranking_eligible':all(gates.values()),'ranking_adopted':False,
        'protected_sha256':before,'runtime_seconds':perf_counter()-started}
    (OUT/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'overall':{m:r['overall'] for m,r in reports.items()},'gates':gates},indent=2),flush=True)


if __name__=='__main__':main()
