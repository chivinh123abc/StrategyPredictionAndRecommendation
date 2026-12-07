"""Export observed lane results and replay old vs new Top 5 on the same legal board."""

from pathlib import Path
import json
import sys
from unittest.mock import patch

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'src/07_recommender')]
from analysis_data import load_clean_tables
from content_based import ContentBasedRecommender
from draft_advisor import AdvisorPolicy, DraftAdvisor
from draft_meta import MetaPolicy
from draft_safety import pick_order_key
from historical_recommender import HistoricalRecommender
from matchup_evidence import pro_observations, ChampionCatalog, CATALOG
import simulate_draft_match as sim


def export_evidence():
    advisor = DraftAdvisor(meta_policy=MetaPolicy(as_of='2026-12-06'),explain_matchups=False)
    snap = advisor.context('ALL')[0]
    obs = pro_observations(snap.matches,snap.players,ChampionCatalog.read(CATALOG))
    obs=obs[pd.to_datetime(obs.ended_at,utc=True).le(snap.cutoff)].copy()
    obs['ahead_at_15']=obs.gold_diff_15.gt(0)
    stats = obs.groupby(['role','champion','opponent']).agg(
        games=('match_id','nunique'),ahead_at_15=('ahead_at_15','sum'),wins=('win','sum'),gold15_samples=('gold_diff_15','count'),
        mean_gold_diff_15=('gold_diff_15','mean')).reset_index()
    stats['losses'] = stats.games-stats.wins
    stats.to_csv(HERE/'observed_lanes.csv',index=False)
    obs[['match_id','role','champion','opponent','win','gold_diff_15']].to_csv(HERE/'lane_games.csv',index=False)


def old_key(row, enabled):
    pref,sparse,tier,score,lane,*tail=pick_order_key(row,enabled)
    return pref,sparse,tier,lane,score,*tail


def measures(df):
    if df.empty:return {'queries':0}
    result={'queries':len(df),'champions':df.target.nunique()}
    for name in ('old','new'):
        hit=df[name].between(1,5)
        result[name]=dict(top1=float(df[name].eq(1).mean()),top5=float(hit.mean()),
                          macro5=float(hit.groupby(df.target).mean().mean()))
    return result


def replay(destination=HERE, keys=None, turns=None, weight_overrides=None, season_trial=False, region='WLDS', partner_trial=None):
    manifest=json.loads((HERE.parent/'ban_phase_comparison_20261128/results.json').read_text('utf8'))['manifest']
    test=[m for m in manifest if m['split']=='test']
    train=set(test[0]['training_gameids'])
    gameids={gid for m in test for gid in m['target_gameids']}
    assert not train & gameids
    _,matches,players=load_clean_tables()
    if region=='ALL':
        train=set(matches.loc[pd.to_datetime(matches.date,utc=True)<=pd.Timestamp(test[0]['cutoff']),'gameid'])
        assert not train & gameids
    p=players[players.gameid.isin(train)]
    advisor=DraftAdvisor(historical=HistoricalRecommender.from_frames(matches[matches.gameid.isin(train)],p,min_games=1),
                         content=ContentBasedRecommender(players=p,min_games=5),policy=AdvisorPolicy(candidate_min_games=1),
                         meta_policy=MetaPolicy(as_of=test[0]['cutoff']),explain_matchups=False)
    snap=advisor.context(region)[0]
    roles={c:sorted([(n,r) for (r,name),n in snap.role_counts.items() if name==c],reverse=True)
           for _,c in snap.role_counts}
    queries=[];skipped=0
    target_roles=players[players.gameid.isin(gameids)].set_index(['gameid','champion']).position.to_dict()
    for line in (ROOT/'data/processed/wlds_draft_states.jsonl').read_text('utf8').splitlines():
        s=json.loads(line)
        if s['gameid'] not in gameids or s['action']!='pick' or (turns and s['turn'] not in turns):continue
        side=s['actor_side'].lower(); enemy=('red' if side=='blue' else 'blue')
        state=sim.DraftState(first_side=s['first_pick_side'].lower(),used_champions=s['used_champions'])
        state.history=[{}]*(s['turn']-1)
        state.bans={side:s['own_bans'],enemy:s['enemy_bans']}
        for who,choices in [(side,s['own_picks']),(enemy,s['enemy_picks'])]:
            for c in choices:
                role=next((r for _,r in roles.get(c,[]) if r not in state.picks[who]),None)
                if role:state.picks[who][role]=c
        if set(state.unavailable)!=set(s['unavailable']):
            skipped+=1
            continue
        roster=(snap.roster(s['actor_team']) or {}).get('players',{})
        target=s['target_champion']
        record=dict(game=s['gameid'],turn=s['turn'],target=target,phase=1 if s['turn']<=12 else 2,
                    sparse=sum(n for n,r in roles.get(target,[]))<advisor.policy.min_games)
        if partner_trial:
            role=target_roles.get((s['gameid'],target))
            record['partner_pick']=({'bot':'sup','sup':'bot'}.get(role) in state.picks[side] and role not in state.picks[side])
        for name,key in (keys or [('old',old_key),('new',pick_order_key)]):
            advisor.policy.season_pairs=bool(partner_trial) or (season_trial and name=='new')
            advisor.policy.lane_partner_weight=partner_trial if partner_trial and name=='new' else 1.0
            with patch.object(sim,'pick_order_key',key), patch.dict(advisor.policy.weights,(weight_overrides or {}).get(name,{})):
                rows=sim.pick_candidates(advisor,state,side,roster,region,pair_safety=True,prioritize_team=season_trial or bool(partner_trial))[:5]
            record[name]=next((i for i,r in enumerate(rows,1) if r['champion']==target),0)
        queries.append(record)
    df=pd.DataFrame(queries)
    df.to_csv(destination/'replay.csv',index=False)
    result=dict(scope='WLDS 16.20',advisor_region=region,cutoff=test[0]['cutoff'],games=len(gameids),skipped_unknown_role=skipped,
                overall=measures(df),sparse=measures(df[df['sparse']]),phase={int(k):measures(v) for k,v in df.groupby('phase')})
    if partner_trial:
        result['partner_pick']=measures(df[df.partner_pick])
    (destination/'metrics.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result,flush=True)


if __name__=='__main__':
    export_evidence()
    replay()

