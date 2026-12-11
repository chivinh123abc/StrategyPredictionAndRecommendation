"""Freeze the historical snapshot before Worlds, then replay the observed draft prefix."""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'src'), str(ROOT / 'src/07_recommender')]
from analysis_data import load_clean_tables
from draft_states import build_states
from src.api.app import AdvisorPolicy, BanPlanner, DraftAdvisor, MetaPolicy
from simulate_draft_match import DraftState


def main(year):
    _, matches, _ = load_clean_tables()
    event = matches[matches.league.str.upper().eq('WLDS') & matches.year.eq(year)]
    if event.empty:
        raise ValueError(f'No WLDS observations in the cleaned database for {year}')
    cutoff = pd.to_datetime(event.date, utc=True).min() - pd.Timedelta(microseconds=1)
    adviser = DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1), meta_policy=MetaPolicy(as_of=cutoff.isoformat()),
                           explain_matchups=False)
    snap = adviser.context('ALL')[0]
    assert not set(event.gameid).intersection(snap.matches.gameid)
    moves, manifest = build_states(event, 'WLDS')
    rows, truncated = [], []
    for game, turns in pd.DataFrame(moves).groupby('gameid', sort=False):
        first = turns.iloc[0]
        state = DraftState(first_side=first.first_pick_side.lower(), used_champions=first.used_champions)
        names = {r.actor_side.lower():r.actor_team for r in turns.itertuples()}
        rosters = {s:(snap.roster(n) or {}).get('players', {}) for s,n in names.items()}
        planner = BanPlanner(adviser, rosters, names, 'ALL')
        for r in turns.itertuples():
            side, target = r.actor_side.lower(), r.target_champion
            role = None
            if r.action == 'ban':
                usual = sorted(snap.ban_rate.keys()-state.unavailable, key=lambda c:(-snap.ban_rate[c],c))
                contextual = [row['champion'] for row in planner.recommend(state, side, top_k=5)]
                rows.append(dict(game=game, number=r.game_number, turn=r.turn, patch=r.patch, target=target,
                                 phase=1 if r.turn<=6 else 2, sparse=snap.patch_presence.get(target,0)<adviser.policy.min_games,
                                 **{k:pool.index(target)+1 if target in pool[:5] else 0
                                    for k,pool in [('frequency',usual),('contextual',contextual)]}))
            else:
                options = [(n,role) for (role,c),n in snap.role_counts.items()
                           if c==target and role not in state.picks[side]]
                if not options:
                    truncated.append([game,r.turn])
                    break
                role = max(options)[1]
            state.apply(side,r.action,target,role)
    df = pd.DataFrame(rows)
    destination = HERE if year==2026 else HERE/str(year)
    destination.mkdir(exist_ok=True)
    df.to_csv(destination/'ban_replay.csv',index=False)
    def metrics(group):
        return {k:dict(turns=len(group),top1=int(group[k].eq(1).sum()),top5=int(group[k].gt(0).sum()),
                       macro5=round(group[k].gt(0).groupby(group.target).mean().mean(),4)) for k in ['frequency','contextual']}
    output=dict(cutoff=cutoff.isoformat(),snapshot=snap.metadata(),overall=metrics(df),
                truncated=truncated,rejected=manifest['rejected_games'])
    for field in ['number','phase','patch','turn','sparse']:
        output[field]={str(k):metrics(g) for k,g in df.groupby(field)}
    (destination/'ban_results.json').write_text(json.dumps(output,indent=2),encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--year',type=int,default=2026)
    main(parser.parse_args().year)
