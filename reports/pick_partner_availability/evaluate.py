"""Paired first-pick bot replay and controlled partner lockouts."""
import json
import sys
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'src/07_recommender'), str(ROOT/'src/01_data_pipeline')]
from analysis_data import load_clean_tables
from draft_advisor import DraftAdvisor
from draft_meta import MetaPolicy
from draft_states import build_states
from historical_recommender import HistoricalRecommender
from pair_reservation import reserve_pairs
from simulate_draft_match import DraftState


def compare(advisor, region, state, roster):
    side = state.first_side
    rows = []
    for role in ('bot', 'sup'):
        candidates = advisor.recommend_picks(role, {}, {}, state.unavailable, roster.get(role),
                                             10000, region=region, draft_slot='F1')
        rows.extend(dict(r, role=role) for r in candidates)
    rows = [r for r in reserve_pairs(rows, advisor, state, side, region) if r['role']=='bot']
    for r in rows:
        info = r['pair_reservation']
        lost = sum(p['games'] for p in info['blocked_partners'] if p['reason']=='unavailable')
        r['trial'] = r['score'] * (1-lost/(info['role_games']+advisor.meta_policy.prior_games))
    def order(metric):
        return sorted(rows,key=lambda r:(r['evidence_status']=='sparse_candidate',
                      r['pair_reservation']['priority_tier'],-r[metric],-r['games'],r['champion']))
    return order('score'), order('trial')


def main():
    _, matches, players = load_clean_tables()
    current = DraftAdvisor(meta_policy=MetaPolicy(as_of='2026-11-29'),explain_matchups=False)
    scenarios = {}
    # Fixed input of the published November lockout experiment.
    fixture_roster = dict(top='Doran', jng='Oner', mid='Faker', bot='Peyz', sup='Keria')
    for blocked in ([], ['Alistar'], ['Karma'], ['Alistar','Karma'], ['Milio']):
        state = DraftState()
        state.history = [{} for _ in range(6)]
        state.used_champions = blocked
        base, _ = compare(current,'ALL',state,fixture_roster)
        scenarios[str(blocked)] = {r['champion']:{'base':r['ranking_score'],'trial':round(100*r['trial'],2),
            'pair':r['pair_reservation'],'components':r['score_components']}
            for r in base if r['champion'] in ('Lucian','Ezreal')}
    replay = []
    states, _ = build_states(matches,'WLDS')
    patch = [s for s in states if s['patch']=='16.20' and s['turn']==7]
    ends = pd.to_datetime(matches.date,utc=True)+pd.to_timedelta(matches.gamelength,unit='s')
    first_bot = set(zip(players.loc[players.position.eq('bot'),'gameid'],players.loc[players.position.eq('bot'),'champion']))
    for sid in sorted({s['series_id'] for s in patch}):
        group = [s for s in patch if s['series_id']==sid]
        start = min(pd.Timestamp(s['date']) for s in group)
        targets = [s for s in group if (s['gameid'],s['target_champion']) in first_bot]
        if not targets:continue
        past = matches[ends.lt(start)]
        history = HistoricalRecommender.from_frames(past,players[players.gameid.isin(past.gameid)])
        if past[past.league.str.upper().eq('WLDS') & past.patch.eq(16.2)].gameid.nunique()<10:continue
        a = DraftAdvisor(historical=history,meta_policy=MetaPolicy(as_of=start.isoformat(),patch='16.20'),
                         explain_matchups=False)
        for s in targets:
            state=DraftState(first_side=s['actor_side'].lower(),used_champions=list(s['unavailable']))
            state.history=[{} for _ in range(6)]
            roster=a.context('WLDS')[0].roster(s['actor_team']) or {}
            base, trial=compare(a,'WLDS',state,roster.get('players',{}))
            names=[[r['champion'] for r in order] for order in (base,trial)]
            assert set(names[0])==set(names[1]) and set(names[0]).isdisjoint(state.unavailable)
            replay.append(dict(game=s['gameid'],target=s['target_champion'],base=names[0][:5],trial=names[1][:5]))
    metrics={m:{k:sum(r['target'] in r[m][:k] for r in replay) for k in (1,5)} for m in ('base','trial')}
    (OUT/'results.json').write_text(json.dumps(dict(scenarios=scenarios,queries=replay,metrics=metrics),
        indent=2,ensure_ascii=False),encoding='utf-8')
    print(len(replay),metrics)


if __name__=='__main__':
    main()
