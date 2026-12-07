"""Verify saved model manifests and SQL outputs without regenerating artifacts."""
from pathlib import Path
import importlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'src'), str(ROOT / 'src/06_machine_learning')]
from analysis_data import load_clean_tables, open_clean_connection
from draft_model import LolDraftPredictionSystem, load_pivoted_draft_data
from snowball_model import LolSnowballPredictionSystem, load_integrated_10min_dataset
from evaluate_models import verified_test

result = {}
rank, matches, players = load_clean_tables()
result['canonical_counts'] = dict(rank_games=len(rank), pro_games=int(matches.gameid.nunique()),
                                 pro_team_rows=len(matches), player_rows=len(players))
for name, cls, loader, target in [
    ('draft', LolDraftPredictionSystem, load_pivoted_draft_data, 'blue_win'),
    ('snowball', LolSnowballPredictionSystem, load_integrated_10min_dataset, 'result'),
]:
    system = cls.load_model()
    frame, _, _ = verified_test(system, loader(), target)
    result[name] = dict(manifest_and_metrics='PASS', test_rows=len(frame),
                        test_games=int(frame.gameid.nunique()), metrics=system.evaluation['test'])
runner = importlib.import_module('src.03_database_sql.execute_queries')
queries = runner.extract_queries_from_sql_file(str(ROOT / 'src/03_database_sql/queries.sql'))
conn = open_clean_connection()
result['sql_queries'] = {}
for number, query in queries.items():
    cur = conn.execute(query)
    rows = cur.fetchall()
    result['sql_queries'][str(number)] = dict(status='PASS', rows=len(rows))
    if number == 5:
        result['sql5_totals'] = {source: sum(r[2] for r in rows if r[0] == source)
                                  for source in sorted({r[0] for r in rows})}
result['player_timeline_missing'] = conn.execute(
    'SELECT COUNT(*),COUNT(golddiffat10) FROM tournament_players').fetchone()
result['q4_groups_below_15_measured'] = conn.execute('''
    SELECT COUNT(*) FROM (
      SELECT playername,position,teamname,league,COUNT(*) AS n,COUNT(golddiffat10) AS measured
      FROM tournament_players WHERE playername IS NOT NULL AND playername != 'Unknown'
      GROUP BY playername,position,teamname,league
      HAVING n>=15 AND measured<15
    )''').fetchone()[0]
conn.close()
Path(__file__).with_name('artifact_verification.json').write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
