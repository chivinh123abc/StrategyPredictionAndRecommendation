"""Read-only review probes; writes only its own review results, never fits models."""
from pathlib import Path
import hashlib
import importlib
import json
import sqlite3
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'src'), str(ROOT / 'src/07_recommender'),
                str(ROOT / 'src/06_machine_learning')]
import pandas as pd
from fastapi.testclient import TestClient
from pair_reservation import reserve_pairs
from simulate_draft_match import DraftState, needs_tactical_review


def main():
    result = {}
    api = importlib.import_module('src.api.app')
    with TestClient(api.app) as client:
        names = [c['name'] for c in api.registry()['champions']]
        session = api.Session().model_dump()
        session['settings'].update(region='WLDS', as_of='2026-11-24')
        session['current']['history'] = [dict(side=s, action=a, champion=names[i], role=None)
                                       for i, (s, a) in enumerate(api.draft_schedule()[:6])]
        session['snapshot_id'] = '0' * 64
        # A ban explanation requires no unknown player/role assumptions.
        bad_view = client.post('/api/draft/view', json={'session': session})
        bad_explain = client.post('/api/draft/explain', json={
            'session': session, 'game_index': 0, 'turn': 1})
        with patch.object(api, 'source_fingerprint', return_value='0' * 64):
            changed_source = client.post('/api/draft/explain', json={
                'session': session, 'game_index': 0, 'turn': 1})
        result['snapshot_guard'] = dict(view_status=bad_view.status_code,
            explain_status=bad_explain.status_code,
            explain_with_changed_source_status=changed_source.status_code)
        neutral = api.Session().model_dump()
        neutral['settings'].update(blue_team=api.CUSTOM_TEAM, red_team=api.CUSTOM_TEAM)
        response = client.post('/api/draft/view', json={'session': neutral})
        result['two_neutral_teams'] = dict(status=response.status_code, detail=response.json())

    snowball = importlib.import_module('src.04_hypothesis_testing.test_snowball_effect')
    tester = snowball.SnowballHypothesisTester()
    # Deliberately reversed means/variances to check whether text follows the data.
    pro = pd.DataFrame({'duration_min': [9., 20., 30., 40., 51.], 'result': [0, 1, 0, 1, 1]})
    rank = pd.DataFrame({'duration_min': [99.9, 100., 100.1, 100., 100.], 'result': [1, 0, 1, 0, 1]})
    result['reversed_duration'] = tester.test_duration_difference(pro, rank)
    result['reversed_variance'] = tester.test_variance_stability(pro, rank)
    try:
        tester.test_winrate_difference(pro.iloc[:0], rank)
    except Exception as exc:
        result['empty_cohort'] = dict(exception=type(exc).__name__, message=str(exc))

    class Snapshot:
        role_counts = {('bot', 'Dependent'): 20, ('sup', 'Unavailable'): 20, ('sup', 'Open'): 20}
        def pair_evidence(self, role, champion, ally_role, ally, minimum):
            supported = {champion, ally} == {'Dependent', 'Unavailable'}
            return dict(games=18 if supported else 0, winrate=.5,
                        ci95_wilson=[.2, .8], effective_lift=2. if supported else 1.)
    advisor = SimpleNamespace(policy=SimpleNamespace(min_games=5),
                              context=lambda region: (Snapshot(), None, None))
    state = DraftState()
    state.history = [{} for _ in range(7)]
    state.bans['blue'] = ['Unavailable']
    rows = [dict(champion='Dependent', role='bot', score=.9, reasons=[]),
            dict(champion='Open', role='sup', score=.8, reasons=[])]
    chosen = reserve_pairs(rows, advisor, state, 'red', 'WLDS')[0]
    result['wiped_pair_review_gate'] = dict(info=chosen['pair_reservation'],
        auto_blocked=needs_tactical_review(chosen, {}))

    summary = json.loads((ROOT / 'reports/rank_matchups_live/summary.json').read_text(encoding='utf-8'))
    with sqlite3.connect((ROOT / 'data/database/ranked_evidence.db').as_uri() + '?mode=ro', uri=True) as conn:
        result['rank_current'] = dict(report_games=summary['games_with_observations'],
            db_games=conn.execute('SELECT COUNT(DISTINCT match_id) FROM observations').fetchone()[0],
            db_observations=conn.execute('SELECT COUNT(*) FROM observations').fetchone()[0],
            report_fingerprint=summary['dataset_sha256'])
    db_path = ROOT / 'data/database/lol_live_data.db'
    result['pro_db_sha256'] = hashlib.sha256(db_path.read_bytes()).hexdigest()
    destination = Path(__file__).with_name('probe_results.json')
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))


if __name__ == '__main__':
    main()
