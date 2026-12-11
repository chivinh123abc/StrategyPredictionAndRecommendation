"""Replay dated Pro drafts by league or on a league-and-patch stratified sample."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'src'), str(ROOT/'src/07_recommender')]
from analysis_data import load_clean_tables
from draft_states import build_states
from src.api.app import AdvisorPolicy, BanPlanner, DraftAdvisor, MetaPolicy, pick_candidates
from simulate_draft_match import DraftState


@lru_cache(maxsize=1)
def source(year,league):
    _, matches, players = load_clean_tables()
    event = matches[matches.year.eq(year) & matches.league.str.upper().eq(league)]
    if event.empty:
        raise ValueError(f'No {league} games for {year}')
    end = pd.to_datetime(matches.date,utc=True) + pd.to_timedelta(matches.gamelength,unit='s')
    event_ids = set(event.gameid)
    labels = players[players.gameid.isin(event_ids)].groupby(['gameid','champion']).position.agg(tuple)
    return matches,event,end,event_ids,labels


def evaluate_game(job):
    year,gid,turns,common_trial,league=job
    matches,event,end,event_ids,labels=source(year,league)
    records=[]
    first = turns.iloc[0]
    cutoff = pd.Timestamp(first.date) - pd.Timedelta(microseconds=1)
    advisor = DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1,season_pairs=True,lane_partner_weight=1.25),
                           meta_policy=MetaPolicy(as_of=cutoff.isoformat()),explain_matchups=False)
    snap = advisor.context('ALL')[0]
    available = set(matches.loc[end.le(cutoff),'gameid'])
    assert gid not in available and set(snap.matches.gameid) <= available
    names = {r.actor_side.lower():r.actor_team for r in turns.itertuples()}
    rosters = {s:(snap.roster(team) or {}).get('players',{}) for s,team in names.items()}
    planner = BanPlanner(advisor,rosters,names,'ALL')
    state = DraftState(first_side=first.first_pick_side.lower(),used_champions=first.used_champions)
    common_floor={}
    for pos in ['top','jng','mid','bot','sup']:
        counts=sorted((v for (p,c),v in snap.role_counts.items() if p==pos),reverse=True)
        common_floor[pos]=counts[min(4,len(counts)-1)] if counts else float('inf')
    for r in turns.itertuples():
        side, target = r.actor_side.lower(), r.target_champion
        assigned = None
        if r.action=='pick':
            advisor.policy.pick_meta='role_presence'
            advisor.policy.archive_decay=.75
            ranked=pick_candidates(advisor,state,side,rosters[side],'ALL',pair_safety=True,prioritize_team=True)
            if common_trial:
                advisor.policy.pick_meta='common_pick'
                trial=pick_candidates(advisor,state,side,rosters[side],'ALL',pair_safety=True,prioritize_team=True)
            actual=labels.get((gid,target),())
            role=actual[0] if len(actual)==1 else 'unknown'
            n=snap.role_counts.get((role,target),0)
            options=[(v,pos) for (pos,c),v in snap.role_counts.items() if c==target and pos not in state.picks[side]]
            assigned=max(options)[1] if options else None
        else:
            if common_trial:
                state.apply(side,r.action,target,None)
                continue
            advisor.policy.pick_meta='presence'
            advisor.policy.archive_decay=None
            ranked=planner.recommend(state,side,top_k=5)
            role='ban'
            n=snap.patch_presence.get(target,0)
        names5=[x['champion'] for x in ranked[:5]]
        records.append(dict(game=gid,turn=r.turn,action=r.action,target=target,role=role,
                            phase=1 if r.turn<=12 else 2,patch=r.patch,game_number=r.game_number,
                            cutoff=cutoff.isoformat(),snapshot_patch=snap.target_patch,
                            prior_worlds=len(available & event_ids),recent_worlds=len(set(snap.matches.gameid)&event_ids),
                            sparse=n<5,rolling=names5.index(target)+1 if target in names5 else 0))
        if common_trial:
            hits=[row['champion'] for row in trial[:5]]
            records[-1].update(league=league,trial=hits.index(target)+1 if target in hits else 0,
                               common=n>=common_floor.get(role,float('inf')),
                               in_pool=any(snap.eligible(pos,target,1) for pos in common_floor if pos not in state.picks[side])
                                       and target not in state.unavailable)
        if r.action=='pick' and assigned is None:
            break
        state.apply(side,r.action,target,assigned)
    return records


def evaluate(year,workers,common_trial=False,league='WLDS'):
    _,matches,_=load_clean_tables()
    season=matches[matches.year.eq(year)]
    leagues=sorted(season.league.str.upper().unique()) if league=='ALL' else [league]
    jobs=[]
    coverage={}
    for code in leagues:
        moves,manifest=build_states(season,code)
        frame=pd.DataFrame(moves)
        coverage[code]=dict(source_games=season.loc[season.league.str.upper().eq(code),'gameid'].nunique(),
                            valid_games=manifest['games'],sampled_games=0)
        if frame.empty:
            continue
        if league=='LCK':
            frame=frame[frame.patch.astype(float).eq(frame.patch.astype(float).max())]
        if league=='ALL':
            games=frame[['gameid','patch']].drop_duplicates().sort_values('gameid')
            sampled=[g.sample(n=min(3,len(g)),random_state=2026) for _,g in games.groupby('patch')]
            frame=frame[frame.gameid.isin(pd.concat(sampled).gameid)]
        coverage[code]['sampled_games']=frame.gameid.nunique()
        jobs.extend((year,gid,turns,common_trial,code) for gid,turns in frame.groupby('gameid',sort=False))
    if not jobs:
        raise ValueError(f'No replayable drafts for {league} in {year}')
    records=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for index,rows in enumerate(pool.map(evaluate_game,jobs),1):
            records.extend(rows)
            if index%10==0:
                print(index,'/',len(jobs),flush=True)
    if common_trial:
        out=HERE.parent/'common_pick'/str(year)
        if league!='WLDS':
            out=out/league
        out.mkdir(parents=True,exist_ok=True)
        df=pd.DataFrame(records).rename(columns={"prior_worlds":"prior_event_games","recent_worlds":"recent_event_games"})
        df.to_csv(out/'replay.csv',index=False)
        def trial_metrics(g):
            result=dict(turns=len(g),in_pool=int(g.in_pool.sum()),champions=g.target.nunique())
            for mode in ['rolling','trial']:
                hit=g[mode].between(1,5)
                result[mode]=dict(top1=int(g[mode].eq(1).sum()),top5=int(hit.sum()),
                                  macro5=round(hit.groupby(g.target).mean().mean(),4))
            return result
        result={'overall':trial_metrics(df),'sampling':coverage}
        for field in ['league','common','role','sparse','game_number','patch','turn','phase']:
            result[field]={str(k):trial_metrics(g) for k,g in df.groupby(field)}
        (out/'results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
        return
    folder='' if year==2026 else str(year)
    old_pick=pd.read_csv(HERE.parent/'before_worlds_role_presence'/folder/'replay.csv').rename(columns={'role_presence':'frozen'})
    old_ban=pd.read_csv(HERE.parent/'before_worlds_role_meta'/folder/'ban_replay.csv').rename(columns={'contextual':'frozen'})
    keys=['game','turn','target','action']
    frozen=pd.concat([old_pick.assign(action='pick'),old_ban.assign(action='ban')])
    df=pd.DataFrame(records).merge(frozen[keys+['frozen']],on=keys,how='outer',validate='one_to_one',indicator=True)
    out=HERE/str(year)
    out.mkdir(exist_ok=True)
    df.to_csv(out/'replay.csv',index=False)
    paired=df[df._merge.eq('both')]
    def metrics(g):
        result={'turns':len(g),'champions':g.target.nunique()}
        for m in ['frozen','rolling']:
            hit=g[m].between(1,5)
            result[m]={'top1':int(g[m].eq(1).sum()),'top5':int(hit.sum()),'macro5':round(hit.groupby(g.target).mean().mean(),4)}
        return result
    summary={'coverage':df.groupby(['action','_merge'],observed=True).size().to_string(),
             'games':len(set(x['game'] for x in records)),'rejected':manifest['rejected_games']}
    for fields in [['action'],['action','turn'],['action','patch'],['action','phase'],['action','role'],['action','sparse'],['action','game_number']]:
        summary['/'.join(fields)]={'/'.join(map(str,key)):metrics(g) for key,g in paired.groupby(fields)}
    (out/'results.json').write_text(json.dumps(summary,indent=2),encoding='utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--year',type=int,default=2026)
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--common-pick',action='store_true')
    parser.add_argument('--league',choices=['WLDS','LCK','ALL'],default='WLDS')
    args=parser.parse_args()
    if args.league!='WLDS' and not args.common_pick:
        parser.error('Multi-league comparisons require --common-pick')
    evaluate(args.year,args.workers,args.common_pick,args.league)
