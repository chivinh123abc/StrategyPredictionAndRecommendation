"""Paired temporal replay, with historical series locks for the Fearless trials."""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'src'), str(ROOT/'src/07_recommender')]
from src.api.app import AdvisorPolicy, DraftAdvisor, MetaPolicy, pick_candidates
from analysis_data import load_clean_tables
from content_based import ContentBasedRecommender
from draft_states import build_states, game_states
from historical_recommender import HistoricalRecommender
from simulate_draft_match import DraftState


def run(archive_trial=False, role_trial=False, before_worlds=False, pair_trial=False, flex_trial=False, year=2026):
    destination=HERE.parent/'season_weighting' if archive_trial else HERE
    if role_trial:
        destination=HERE.parent/'fearless_role_meta'
    if before_worlds:
        destination=HERE.parent/'before_worlds_role_meta'
    if pair_trial:
        destination=HERE.parent/'fearless_pair_priority'
    if flex_trial:
        destination=HERE.parent/('before_worlds_role_presence' if before_worlds else 'fearless_role_presence')
    if year!=2026:
        destination=destination/str(year)
    variants={'baseline':None,'decay_050':0.5,'decay_075':0.75} if archive_trial else {'baseline':None,'trial':None}
    if role_trial:
        variants={'presence':.75,'role_pick':.75}
    if pair_trial:
        variants={'presence':.75,'supported_pair':.75}
    if flex_trial:
        variants={'presence':.75,'role_presence':.75}
    _, matches, players = load_clean_tables()
    dates = pd.to_datetime(matches.date, utc=True)
    rows, skipped = [], []
    for league in (['WLDS'] if before_worlds else ['LCK','WLDS']):
        games = matches[matches.league.str.upper().eq(league) & matches.year.eq(year)]
        if games.empty:
            raise ValueError(f'No {league} observations in the cleaned database for {year}')
        if role_trial:
            states,manifest=build_states(games,league)
            locks={s['gameid']:s['used_champions'] for s in states if s['turn']==1}
            skipped.extend(manifest['rejected_games'])
        else:
            games=games[games.game.eq(1)]
        patches=sorted(games.patch.unique())
        for patch in (patches if before_worlds else patches[-2:]):
            cohort = games[games.patch.eq(patch)].drop_duplicates('gameid').sort_values('date')
            test = cohort.iloc[len(cohort)//3:]
            if before_worlds:
                test=cohort
            cutoff = pd.to_datetime(test.date.iloc[0], utc=True) - pd.Timedelta(microseconds=1)
            if before_worlds:
                cutoff=pd.to_datetime(games.date,utc=True).min()-pd.Timedelta(microseconds=1)
            train = matches[dates + pd.to_timedelta(matches.gamelength, unit='s') <= cutoff]
            assert not set(test.gameid) & set(train.gameid)
            p = players[players.gameid.isin(train.gameid)]
            advisor = DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1,season_pairs=True,lane_partner_weight=1.25),
                historical=HistoricalRecommender.from_frames(train,p,min_games=1),
                content=ContentBasedRecommender(players=p,min_games=5),
                meta_policy=MetaPolicy(as_of=cutoff.isoformat(),patch=None if before_worlds else str(patch)),explain_matchups=False)
            snap = advisor.context('ALL')[0]
            for gid in test.gameid:
                g = matches[matches.gameid.eq(gid)]
                if role_trial and str(gid) not in locks:
                    continue
                used=locks[str(gid)] if role_trial else []
                try:
                    moves,_ = game_states(g,used,str(gid))
                except ValueError as exc:
                    skipped.append(dict(game=gid,reason=str(exc)))
                    continue
                state = DraftState(first_side=moves[0]['first_pick_side'].lower(),used_champions=used)
                for move in moves:
                    side,action = state.schedule[len(state.history)]
                    target = move['target_champion']
                    role = None
                    if action == 'pick':
                        team = g[g.side.str.lower().eq(side)].teamname.iloc[0]
                        roster = (snap.roster(team) or {}).get('players',{})
                        actual = players[players.gameid.eq(gid) & players.champion.eq(target)]
                        label = actual.position.iloc[0] if len(actual)==1 else 'unknown'
                        record = dict(game=gid,league=league,patch=patch,side=side,turn=move['turn'],
                                      game_number=int(g.game.iloc[0]),phase=1 if move['turn']<=12 else 2,role=label,target=target,
                                      sparse=snap.role_counts.get((label,target),0)<advisor.policy.min_games)
                        history=advisor.context('ALL')[1]
                        base=history.stats('ALL')[0]
                        record['in_pool']=target not in state.unavailable and any(
                            r not in state.picks[side] and snap.eligible(r,target,advisor.policy.candidate_min_games)
                            and base.get((r,target),(0,0))[1]>=history.min_games for r in ['top','jng','mid','bot','sup'])
                        for method,decay in variants.items():
                            advisor.policy.archive_decay=decay
                            advisor.policy.pick_meta=method if method in ('role_pick','role_presence') else 'presence'
                            advisor.policy.prefer_observed_partner=method=='supported_pair'
                            mode=method=='trial'
                            ranked = pick_candidates(advisor,state,side,roster,'ALL',pair_safety=True,
                                                     prioritize_team=True,plan_next=mode)
                            record[method] = next(
                                (i for i,r in enumerate(ranked,1) if r['champion']==target),0)
                            if mode:
                                future=next((m for m in moves[move['turn']:] if
                                    state.schedule[m['turn']-1]==(side,'pick')),None)
                                plan=ranked[0].get('continuation',{}) if ranked else {}
                                record.update(next_target=future['target_champion'] if future else None,
                                    predicted=ranked[0]['champion'] if ranked else None,
                                    next_predicted=plan.get('champion'))
                        rows.append(record)
                        options = [(n,r) for (r,c),n in snap.role_counts.items() if c==target and r not in state.picks[side]]
                        if not options:
                            skipped.append(dict(game=gid,reason=f"unknown free role after turn {move['turn']}"))
                            break
                        role = max(options)[1]
                    state.apply(side,action,target,role)
            print(league,patch,len(rows),flush=True)
    df=pd.DataFrame(rows)
    destination.mkdir(parents=True,exist_ok=True)
    df.to_csv(destination/'replay.csv',index=False)
    def metrics(g):
        result={'turns':len(g),'in_pool':int(g.in_pool.sum()),'champions':g.target.nunique()}
        for mode in variants:
            hit=g[mode].between(1,5)
            result[mode]=dict(top1=int(g[mode].eq(1).sum()),top5=int(hit.sum()),
                              macro5=round(hit.groupby(g.target).mean().mean(),4),
                              shortlist_coverage=int(g[mode].gt(0).sum()))
        return result
    output={'overall':metrics(df),'excluded_or_truncated':skipped}
    if not archive_trial and not role_trial:
        future=df[df.next_target.notna()]
        output['next_pick']={'windows':len(future),'plans_shown':int(future.next_predicted.notna().sum()),
                         'both_ordered_hits':int(((future.predicted==future.target)&
                                                  (future.next_predicted==future.next_target)).sum())}
    for k in ['league','patch','role','phase','side','turn','sparse','game_number']:
        output[k]={str(v):metrics(g) for v,g in df.groupby(k)}
    (destination/'results.json').write_text(json.dumps(output,indent=2),encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    method=parser.add_mutually_exclusive_group()
    for flag in ('season-weighting','role-meta','pair-priority','role-presence'):
        method.add_argument('--'+flag,action='store_true')
    parser.add_argument('--before-worlds',action='store_true')
    parser.add_argument('--year',type=int,default=2026)
    args=parser.parse_args()
    if args.before_worlds and (args.pair_priority or args.season_weighting):
        parser.error('--before-worlds supports the role meta comparisons')
    run(archive_trial=args.season_weighting,
        role_trial=args.role_meta or args.before_worlds or args.pair_priority or args.role_presence,
        before_worlds=args.before_worlds,pair_trial=args.pair_priority,flex_trial=args.role_presence,year=args.year)
