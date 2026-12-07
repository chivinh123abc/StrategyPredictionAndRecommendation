"""Retrospective temporal replay of opening bans; no product scoring changes."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender')]
from analysis_data import load_clean_tables
from ban_planner import BanPlanner,CONTEXTUAL_BAN_VERSION
from content_based import ContentBasedRecommender
from draft_advisor import DraftAdvisor,AdvisorPolicy
from draft_meta import MetaPolicy,patch_code
from draft_states import build_states
from historical_recommender import HistoricalRecommender
from simulate_draft_match import DraftState

OUT=Path(__file__).resolve().parent
METHODS=['v5','total_ban_frequency','phase1_ban_frequency']
PROTOCOL={'experiment':'opening_ban_temporal_replay_v1','region':'WLDS','year':2026,'patch':'16.20',
    'phase':1,'minimum_finished_prior_patch_games':10,'candidate_min_games':1,'evidence_min_games':5,
    'methods':METHODS,'primary_comparison':'phase1_ban_frequency minus v5, test Recall@5',
    'history':'Only games finished strictly before earliest start of target reconstructed series; rolling history.',
    'baselines':'Raw observed ban count on target patch in same historical snapshot; denominator constant within query.',
    'common_pool':'All legal candidates produced by v5; all methods apply the same v5 evidence tier first.',
    'ties':'Baselines: descending count then champion name, without using v5 score as a tiebreak.',
    'split':'First half of eligible series validation, second half test; no tuning or selection on either.',
    'metrics':['Recall@1','Recall@3','Recall@5','MRR@5','candidate_coverage','paired_series_wins_ties_losses'],
    'limits':['Retrospective: prior audits inspected global counts, so this is not a pristine blind prospective test.',
        'Series/first-pick/ban order reconstructed from stored fields; not VOD-verified.',
        'Existing builder assumes Hard Fearless and rejects inconsistent series.',
        'Measures retrieval of observed professional bans, not strategic optimality or win uplift.',
        'Phase 2 excluded to avoid relying on unverified current-game pick order/role inference.',
        'No learned model, weight tuning, production edit or API restart.']}
PROTECTED=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db',
           'models/draft_model.pkl','models/snowball_model.pkl']
CODE=['src/07_recommender/'+p for p in ['ban_planner.py','ban_pair_availability.py','draft_advisor.py',
    'draft_meta.py','draft_states.py','historical_recommender.py','content_based.py','simulate_draft_match.py']]+['src/api/app.py','web/src/App.tsx']


def fingerprints(paths):return {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}


def metrics(rows,method):
    ranks=[r['methods'][method]['rank'] for r in rows]
    if not rows:return {'queries':0}
    return {'queries':len(rows),'recall_at_1':float(np.mean([r==1 for r in ranks])),
        'recall_at_3':float(np.mean([r is not None and r<=3 for r in ranks])),
        'recall_at_5':float(np.mean([r is not None and r<=5 for r in ranks])),
        'mrr_at_5':float(np.mean([1/r if r is not None and r<=5 else 0 for r in ranks])),
        'candidate_coverage':float(np.mean([r is not None for r in ranks]))}


def paired(rows,method):
    groups=defaultdict(list)
    for r in rows:groups[r['series_id']].append(r)
    differences=[metrics(g,method)['recall_at_5']-metrics(g,'v5')['recall_at_5'] for g in groups.values()]
    return {'series':len(differences),'wins':sum(d>1e-12 for d in differences),
        'ties':sum(abs(d)<=1e-12 for d in differences),'losses':sum(d < -1e-12 for d in differences),
        'macro_series_delta_recall_at_5':float(np.mean(differences)) if differences else None}


def main():
    if CONTEXTUAL_BAN_VERSION!='fixed_capacity_standalone_evidence_v5':
        raise RuntimeError('Historical v5 comparison: do not overwrite with a different product policy.')
    OUT.mkdir(exist_ok=True)
    protocol_path=OUT/'protocol.json'
    if protocol_path.exists():assert json.loads(protocol_path.read_text(encoding='utf-8'))==PROTOCOL
    else:protocol_path.write_text(json.dumps(PROTOCOL,ensure_ascii=False,indent=2),encoding='utf-8')
    started=perf_counter();protected_before=fingerprints(PROTECTED);code_before=fingerprints(CODE)
    _,matches,players=load_clean_tables()
    states,builder=build_states(matches,'WLDS')
    selected=[s for s in states if s['date'].startswith('2026') and s['patch']=='16.20']
    series=defaultdict(list)
    for s in selected:series[s['series_id']].append(s)
    starts={sid:min(pd.Timestamp(s['date']) for s in group) for sid,group in series.items()}
    dates=pd.to_datetime(matches.date,utc=True)
    durations=pd.to_numeric(matches.gamelength,errors='coerce')
    ends=(dates+pd.to_timedelta(durations.where(durations.gt(0)),unit='s')).groupby(matches.gameid).max()
    eligible=[];excluded=[]
    for sid in sorted(series,key=lambda sid:(starts[sid],sid)):
        ids=set(ends[ends.lt(starts[sid])].index)
        past=matches[matches.gameid.isin(ids)&matches.league.str.upper().eq('WLDS')]
        patch_history=past[past.patch.map(patch_code).eq('16.20')].gameid.nunique()
        if patch_history<PROTOCOL['minimum_finished_prior_patch_games']:
            excluded.append({'series_id':sid,'reason':'warmup_patch_history','patch_games':int(patch_history)})
        else:eligible.append(sid)
    split_at=len(eligible)//2
    manifest=[];queries=[]
    (OUT/'progress.json').write_text(json.dumps({'eligible_series':len(eligible),'excluded':excluded},indent=2),encoding='utf-8')
    for index,sid in enumerate(eligible):
        cutoff=starts[sid]-pd.Timedelta(nanoseconds=1)
        prior_ids=set(ends[ends.lt(starts[sid])].index)
        past=matches[matches.gameid.isin(prior_ids)&matches.league.str.upper().eq('WLDS')].copy()
        past_players=players[players.gameid.isin(past.gameid)].copy()
        target_ids={s['gameid'] for s in series[sid]}
        assert not target_ids & set(past.gameid)
        assert ends.loc[list(set(past.gameid))].max()<starts[sid]
        advisor=DraftAdvisor(historical=HistoricalRecommender.from_frames(past,past_players,min_games=1),
            content=ContentBasedRecommender(players=past_players,min_games=5),
            policy=AdvisorPolicy(candidate_min_games=1),meta_policy=MetaPolicy(as_of=cutoff.isoformat()),explain_matchups=False)
        snapshot=advisor.context('WLDS')[0]
        assert not target_ids & set(snapshot.matches.gameid)
        patch=snapshot.matches[snapshot.matches.gameid.isin(snapshot.patch_games)]
        assert snapshot.target_patch=='16.20'
        counts={}
        for name,columns in [('total_ban_frequency',[f'ban{i}' for i in range(1,6)]),
                             ('phase1_ban_frequency',['ban1','ban2','ban3'])]:
            counter=Counter()
            for _,g in patch.groupby('gameid'):
                counter.update({v for v in g[columns].values.ravel() if pd.notna(v) and str(v).lower() not in ['none','noban','null','']})
            counts[name]=counter
        split='validation' if index<split_at else 'test'
        manifest.append({'series_id':sid,'split':split,'start':str(starts[sid]),'cutoff':str(cutoff),
            'training_latest_end':str(ends.loc[list(set(past.gameid))].max()),
            'source_past_games':int(past.gameid.nunique()),'snapshot':snapshot.metadata(),
            'training_gameids':sorted(set(past.gameid)),'target_gameids':sorted(target_ids)})
        by_game=defaultdict(list)
        for s in series[sid]:
            if s['action']=='ban' and s['turn']<=6:by_game[s['gameid']].append(s)
        for gameid,opening in sorted(by_game.items(),key=lambda kv:(kv[1][0]['date'],kv[0])):
            opening.sort(key=lambda s:s['turn']);first=opening[0]
            actor=first['actor_side'].lower();enemy='red' if actor=='blue' else 'blue'
            names={actor:first['actor_team'],enemy:first['opponent_team']}
            rosters={side:(snapshot.roster(team) or {}).get('players',{}) for side,team in names.items()}
            planner=BanPlanner(advisor,rosters,names,'WLDS')
            for s in opening:
                actor=s['actor_side'].lower();enemy='red' if actor=='blue' else 'blue'
                state=DraftState(first_side=s['first_pick_side'].lower(),used_champions=s['used_champions'])
                state.history=[{}]*(s['turn']-1)
                state.bans[actor]=list(s['own_bans']);state.bans[enemy]=list(s['enemy_bans'])
                assert not s['own_picks'] and not s['enemy_picks']
                assert set(state.unavailable)==set(s['unavailable'])
                candidates=planner.contextual(state,actor)
                pool={r['champion'] for r in candidates}
                assert not pool & set(state.unavailable)
                tiers={r['champion']:r['ban_evidence']['priority_tier'] for r in candidates}
                rankings={'v5':[r['champion'] for r in candidates]}
                for method in METHODS[1:]:
                    rankings[method]=sorted(pool,key=lambda c:(tiers[c],-counts[method][c],c))
                assert all(set(r)==pool for r in rankings.values())
                target=s['target_champion']
                queries.append({'series_id':sid,'gameid':gameid,'date':s['date'],'split':split,'turn':s['turn'],
                    'actor_team':s['actor_team'],'opponent_team':s['opponent_team'],'slot':s['slot'],
                    'used_champions':s['used_champions'],'own_bans':s['own_bans'],'enemy_bans':s['enemy_bans'],
                    'target':target,'candidate_count':len(pool),'candidate_pool':sorted(pool),
                    'methods':{method:{'rank':rank.index(target)+1 if target in pool else None,'top5':rank[:5]}
                               for method,rank in rankings.items()}})
        if index%5==0 or index==len(eligible)-1:
            print(f'{index+1}/{len(eligible)} series; {len(queries)} opening queries; {split}',flush=True)
    summary={}
    for split in ['validation','test','all']:
        group=[r for r in queries if split=='all' or r['split']==split]
        summary[split]={'games':len({r['gameid'] for r in group}),'series':len({r['series_id'] for r in group}),
            'methods':{method:metrics(group,method) for method in METHODS},
            'paired_vs_v5':{method:paired(group,method) for method in METHODS[1:]}}
    by_slot={slot:{method:metrics([r for r in queries if r['split']=='test' and r['slot']==slot],method) for method in METHODS}
             for slot in sorted({r['slot'] for r in queries})}
    assert len({(r['gameid'],r['turn']) for r in queries})==len(queries)
    assert protected_before==fingerprints(PROTECTED) and code_before==fingerprints(CODE)
    result={'version':CONTEXTUAL_BAN_VERSION,'protocol':PROTOCOL,'summary':summary,'test_by_slot':by_slot,
        'excluded_warmup_series':excluded,'builder':builder,'manifest':manifest,
        'runtime_seconds':perf_counter()-started,'protected_sha256':protected_before,'production_sha256':code_before,
        'checks':{'strict_prior_finished_history':True,'no_target_series_history':True,
                  'identical_candidate_pools':True,'same_evidence_tier':True,'no_current_game_picks':True,
                  'no_production_or_db_model_changes':True,'unique_queries':True}}
    (OUT/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'queries.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in queries),encoding='utf-8')
    flat=[{'gameid':r['gameid'],'series_id':r['series_id'],'split':r['split'],'turn':r['turn'],'slot':r['slot'],
        'target':r['target'],'candidate_count':r['candidate_count'],
        **{m+'_rank':r['methods'][m]['rank'] for m in METHODS}} for r in queries]
    pd.DataFrame(flat).to_csv(OUT/'ranks.csv',index=False,encoding='utf-8-sig')
    print(json.dumps(summary,ensure_ascii=False),flush=True)


if __name__=='__main__':main()
