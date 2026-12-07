"""Reproduce role/first-selection review without changing data, scores or models."""
import hashlib
import json
from pathlib import Path
import sys
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'src'),str(ROOT/'src/07_recommender'),str(ROOT/'src/01_data_pipeline')]
from analysis_data import load_clean_tables,DB_PATH
from draft_advisor import DraftAdvisor,AdvisorPolicy
from draft_meta import MetaPolicy
from historical_recommender import HistoricalRecommender
from draft_states import build_states
from evaluate_draft_policy import assign_observed
from simulate_draft_match import DraftState,pick_candidates


def collect():
    _,matches,players=load_clean_tables()
    groups=matches.groupby('gameid').teamname.agg(set)
    ids={g for g,names in groups.items() if {'Gen.G','LYON'}<=names}
    games=matches[matches.gameid.isin(ids)]
    cols=['gameid','date','side','teamname','firstPick']+[f'{a}{i}' for a in ['ban','pick'] for i in range(1,6)]
    report={'db_sha256':hashlib.sha256(DB_PATH.read_bytes()).hexdigest(),
        'observed_games':games[cols].to_dict('records'),
        'game_roles':players[players.gameid.isin(ids)][['gameid','side','position','champion']].to_dict('records'),
        'bot_examples':players[players.position.eq('bot')].groupby('champion').size().to_dict(),
        'damage_columns':[c for c in players if any(x in c.lower() for x in ['damage','magic','physical','dpm'])],
        'limits':['No measured physical/magic damage split in canonical Pro schema.',
            'Team pick1..5 are dataset order; no official VOD action-by-action verification in this review.',
            'Whole-game team outcome is not proof of lane control or causal advantage.'], 'baseline':[]}
    states,_=build_states(matches,'WLDS')
    for part in ['2026-10-25','2026-11-04']:
        selected=[s for s in states if s['gameid'] in ids and s['date'].startswith(part)]
        cutoff=pd.Timestamp(min(s['date'] for s in selected))-pd.Timedelta(nanoseconds=1)
        ends=pd.to_datetime(matches.date,utc=True)+pd.to_timedelta(matches.gamelength,unit='s')
        past=matches[ends.le(cutoff)]
        advisor=DraftAdvisor(historical=HistoricalRecommender.from_frames(past,players[players.gameid.isin(past.gameid)],min_games=1),
            policy=AdvisorPolicy(candidate_min_games=1),meta_policy=MetaPolicy(as_of=cutoff.isoformat()),explain_matchups=False)
        snapshot=advisor.context('WLDS')[0]
        for s in selected:
            if s['action']!='pick' or s['slot'] not in ['F_pick1','S_pick1','F_pick2','S_pick2','F_pick3']:
                continue
            first=s['first_pick_side'].lower();actor=s['actor_side'].lower();enemy='red' if actor=='blue' else 'blue'
            state=DraftState(first_side=first,used_champions=s['unavailable'])
            state.history=[{}]*(s['turn']-1)
            state.picks[actor]=assign_observed(s['own_picks'],snapshot)
            state.picks[enemy]=assign_observed(s['enemy_picks'],snapshot)
            roster=(snapshot.roster(s['actor_team']) or {}).get('players',{})
            rows=pick_candidates(advisor,state,actor,roster,'WLDS',pair_safety=True)
            report['baseline'].append(dict(gameid=s['gameid'],cutoff=cutoff.isoformat(),turn=s['turn'],
                actor=s['actor_team'],first_pick_side=first,slot=s['slot'],observed=s['target_champion'],
                rows=[{k:r.get(k) for k in ['champion','role','score','games','pair_reservation']} for r in rows]))
    return report


def main():
    report=collect()
    dest=Path(__file__).with_name('before.json')
    if dest.exists():raise ValueError('Preserve the original baseline; do not overwrite before.json')
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(json.dumps({'games':len({r['gameid'] for r in report['observed_games']}),'baseline_states':len(report['baseline']),
        'bot_examples':{c:report['bot_examples'].get(c,0) for c in ['Mel','Ziggs','Cassiopeia','Seraphine']}},ensure_ascii=False))


if __name__=='__main__':main()
