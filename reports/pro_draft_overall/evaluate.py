"""Temporal replay on LCK game ones outside the Worlds weight comparison."""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'src'), str(ROOT/'src/07_recommender')]
from src.api.app import AdvisorPolicy, BanPlanner, DraftAdvisor, MetaPolicy, pick_candidates
from analysis_data import load_clean_tables
from content_based import ContentBasedRecommender
from draft_states import game_states
from historical_recommender import HistoricalRecommender
from simulate_draft_match import DraftState


def metrics(rows):
    top5 = rows['rank'].between(1,5)
    return dict(turns=len(rows), champions=rows.target.nunique(), top1=int(rows['rank'].eq(1).sum()),
                top5=int(top5.sum()), macro5=float(top5.groupby(rows.target).mean().mean()))


def run():
    _, matches, players = load_clean_tables()
    games = matches[(matches.league=='LCK') & (matches.year==2026) & (matches.game==1)]
    dates = pd.to_datetime(matches.date,utc=True)
    records, scopes = [], []
    for patch in sorted(games.patch.unique())[-2:]:
        cohort = games[games.patch.eq(patch)].drop_duplicates('gameid').sort_values('date')
        # First third for warm-up, freeze before the remaining game ones.
        test = cohort.iloc[len(cohort)//3:]
        cutoff = pd.to_datetime(test.date.iloc[0],utc=True)-pd.Timedelta(microseconds=1)
        train = matches[dates+pd.to_timedelta(matches.gamelength,unit='s')<=cutoff]
        p = players[players.gameid.isin(train.gameid)]
        assert not set(test.gameid)&set(train.gameid)
        advisor = DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1,season_pairs=True,lane_partner_weight=1.25),
                               historical=HistoricalRecommender.from_frames(train,p,min_games=1),
                               content=ContentBasedRecommender(players=p,min_games=5),
                               meta_policy=MetaPolicy(as_of=cutoff.isoformat(),patch=str(patch)),explain_matchups=False)
        snap=advisor.context('ALL')[0]
        rejected={}
        for gid in test.gameid:
            g=matches[matches.gameid.eq(gid)]
            try:
                moves,_=game_states(g,[],str(gid))
            except ValueError as exc:
                rejected[str(gid)]=str(exc)
                continue
            state=DraftState(first_side=moves[0]['first_pick_side'].lower())
            names={r.side.lower():r.teamname for r in g.itertuples()}
            rosters={s:(snap.roster(n) or {}).get('players',{}) for s,n in names.items()}
            planner=BanPlanner(advisor,rosters,names,'ALL')
            for move in moves:
                side,action=state.schedule[len(state.history)]
                target=move['target_champion']
                if action=='pick':
                    ranked=pick_candidates(advisor,state,side,rosters[side],'ALL',pair_safety=True,prioritize_team=True)[:5]
                    advisor.policy.lane_partner_weight=1.0
                    baseline=pick_candidates(advisor,state,side,rosters[side],'ALL',pair_safety=True,prioritize_team=True)[:5]
                    advisor.policy.lane_partner_weight=1.25
                else:
                    ranked=planner.recommend(state,side,top_k=5)
                    baseline=ranked
                rank=next((i for i,r in enumerate(ranked,1) if r['champion']==target),0)
                records.append(dict(game=gid,turn=move['turn'],action=action,patch=patch,target=target,rank=rank,
                                    baseline_rank=next((i for i,r in enumerate(baseline,1) if r['champion']==target),0),
                                    sparse=sum(n for (r,c),n in snap.role_counts.items() if c==target)<advisor.policy.min_games,
                                    phase=1 if move['turn']<=12 else 2))
                role=None
                if action=='pick':
                    options=[(n,r) for (r,c),n in snap.role_counts.items() if c==target and r not in state.picks[side]]
                    if not options:
                        rejected[str(gid)]=f'unknown free role after turn {move["turn"]}'
                        break
                    role=max(options)[1]
                state.apply(side,action,target,role)
        scopes.append(dict(patch=str(patch),cutoff=cutoff.isoformat(),scheduled_games=len(test),rejections=rejected))
    df=pd.DataFrame(records)
    df.to_csv(HERE/'replay.csv',index=False)
    result={'scopes':scopes,'overall':{},'by_patch_phase':{},'sparse':{}}
    for action,g in df.groupby('action'):
        result['overall'][action]=metrics(g)
        if g['sparse'].any():result['sparse'][action]=metrics(g[g['sparse']])
        for (patch,phase),group in g.groupby(['patch','phase']):
            result['by_patch_phase'][f'{action}/{patch}/{phase}']=metrics(group)
    result['pick_by_role']=by_role(df,players)
    picks=df[df.action.eq('pick')]
    result['pick_baseline']=metrics(picks.assign(rank=picks.baseline_rank))
    (HERE/'results.json').write_text(json.dumps(result,indent=2),encoding='utf8')


def by_role(df,players):
    # Final roles label evaluation groups only after the replay is complete.
    players=players[players.gameid.isin(df.game)]
    picks=df[df.action.eq('pick')].merge(players[['gameid','champion','position']],
        left_on=['game','target'],right_on=['gameid','champion'],how='left',validate='many_to_one')
    return {role:metrics(group) for role,group in picks.groupby('position',dropna=False)}


if __name__=='__main__':
    run()
