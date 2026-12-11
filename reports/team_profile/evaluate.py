"""Compare general and lightly personalized draft policies on the published ALL sample."""
from concurrent.futures import ProcessPoolExecutor
from copy import copy
from functools import partial
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rolling_worlds'))
from evaluate import source, build_states, AdvisorPolicy, DraftAdvisor, MetaPolicy, BanPlanner, DraftState, pick_candidates


def replay(job, final_review=False):
    league,turns=job
    first=turns.iloc[0]
    matches,_,ends,_,labels=source(2026,league)
    cutoff=pd.Timestamp(first.date)-pd.Timedelta(microseconds=1)
    base=DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1,season_pairs=True,lane_partner_weight=1.25),
                      meta_policy=MetaPolicy(as_of=cutoff.isoformat()),explain_matchups=False)
    snap=base.context('ALL')[0]
    assert set(snap.matches.gameid)<=set(matches.loc[ends.le(cutoff),'gameid'])
    light=copy(base)
    light.policy=copy(base.policy)
    light.policy.light_personalization=True
    if final_review:
        base.policy.light_personalization=True
    names={r.actor_side.lower():r.actor_team for r in turns.itertuples()}
    rosters={s:(snap.roster(n) or {}).get('players',{}) for s,n in names.items()}
    planners=[BanPlanner(a,rosters,names,'ALL') for a in (base,light)]
    state=DraftState(first_side=first.first_pick_side.lower(),used_champions=first.used_champions)
    rows=[]
    for r in turns.itertuples():
        side=r.actor_side.lower()
        target=r.target_champion
        row=dict(game=r.gameid,league=league,turn=r.turn,action=r.action,target=target,
                 phase=1 if r.turn<=12 else 2,patch=r.patch)
        actual=labels.get((r.gameid,target),())
        role=actual[0] if r.action=='pick' and len(actual)==1 else 'unknown'
        row['role']=role if r.action=='pick' else 'ban'
        row['sparse']=(snap.role_counts.get((role,target),0) if r.action=='pick'
                       else snap.patch_presence.get(target,0))<5
        for key,a,planner in zip(('base','light'),(base,light),planners):
            if r.action=='pick':
                a.policy.pick_meta='common_pick'
                a.policy.archive_decay=.75
                ranked=pick_candidates(a,state,side,rosters[side],'ALL',pair_safety=True,prioritize_team=True,
                                       plan_next=final_review and key=='light')
            else:
                if final_review and key=='light':
                    row[key]=row['base']
                    continue
                a.policy.pick_meta='presence'
                a.policy.archive_decay=None
                ranked=planner.recommend(state,side,top_k=5)
            top=[x['champion'] for x in ranked[:5]]
            row[key]=top.index(target)+1 if target in top else 0
        rows.append(row)
        assigned=None
        if r.action=='pick':
            options=[(v,p) for (p,c),v in snap.role_counts.items() if c==target and p not in state.picks[side]]
            if not options:break
            assigned=max(options)[1]
        state.apply(side,r.action,target,assigned)
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--final-review',action='store_true',help='Compare the current web pick policy with and without next-pick planning.')
    final_review=parser.parse_args().final_review
    output=HERE.parent/'final_review' if final_review else HERE
    output.mkdir(exist_ok=True)
    prior=pd.read_csv(HERE.parent/'common_pick/2026/ALL/replay.csv')
    jobs=[]
    for league,part in prior.groupby('league'):
        _,event,_,_,_=source(2026,league)
        states,_=build_states(event,league)
        frame=pd.DataFrame(states)
        jobs.extend((league,g) for _,g in frame[frame.gameid.isin(part.game)].groupby('gameid'))
    rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for i,result in enumerate(pool.map(partial(replay, final_review=final_review),jobs),1):
            rows.extend(result)
            if i%20==0:print(i,len(jobs),flush=True)
    df=pd.DataFrame(rows).merge(prior[['game','turn','trial','common','in_pool']],how='left',on=['game','turn'],validate='one_to_one')
    picks=df[df.action.eq('pick')]
    assert len(picks)==len(prior)
    if not final_review:
        assert picks.base.eq(picks.trial).all()
    df.to_csv(output/'replay.csv',index=False)
    def metrics(g):
        result={'turns':len(g),'champions':g.target.nunique()}
        for key in ['base','light']:
            hit=g[key].gt(0)
            result[key]=[int(g[key].eq(1).sum()),int(hit.sum()),round(hit.groupby(g.target).mean().mean(),4)]
        return result
    report={'pick_pool':int(picks.in_pool.sum()),'common_pick':metrics(picks[picks.common.eq(True)])}
    for fields in [['action'],['action','league'],['action','patch'],['action','phase'],['action','role'],['action','turn'],['action','sparse']]:
        report['/'.join(fields)]={'/'.join(map(str,key)):metrics(g) for key,g in df.groupby(fields)}
    (output/'results.json').write_text(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
