"""Regression checks for review findings: direction, unavailable data, SQL units."""
import importlib
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
Snowball = importlib.import_module('src.04_hypothesis_testing.test_snowball_effect').SnowballHypothesisTester
queries = importlib.import_module('src.03_database_sql.execute_queries').extract_queries_from_sql_file(
    str(ROOT/'src/03_database_sql/queries.sql'))


class ReportReadinessTests(unittest.TestCase):
    def setUp(self):
        self.tester = Snowball()
        self.pro = pd.DataFrame({'duration_min':[9.,20.,30.,40.,51.], 'result':[0,1,0,1,1]})
        self.rank = pd.DataFrame({'duration_min':[99.9,100.,100.1,100.,100.], 'result':[1,0,1,0,1]})

    def test_duration_conclusion_reverses_with_data_without_inventing_causes(self):
        a = self.tester.test_duration_difference(self.pro, self.rank)
        b = self.tester.test_duration_difference(self.rank, self.pro)
        self.assertIn('ngắn hơn', a['conclusion'])
        self.assertIn('dài hơn', b['conclusion'])
        self.assertAlmostEqual(a['p_value'], b['p_value'])
        self.assertNotIn('FF15', a['conclusion'])

    def test_variance_conclusion_tracks_observed_standard_deviation(self):
        self.assertIn('cao hơn', self.tester.test_variance_stability(self.pro, self.rank)['conclusion'])
        self.assertIn('thấp hơn', self.tester.test_variance_stability(self.rank, self.pro)['conclusion'])

    def test_empty_singleton_and_degenerate_samples_abstain(self):
        for method in [self.tester.test_winrate_difference, self.tester.test_duration_difference,
                       self.tester.test_variance_stability]:
            for frame in [self.pro.iloc[:0], self.pro.iloc[:1]]:
                result = method(frame, self.rank)
                self.assertEqual(result['status'], 'insufficient_samples')
                self.assertIsNone(result['p_value'])
                self.assertIsNone(result['reject_h0'])
        constant = pd.DataFrame({'duration_min':[20.]*20, 'result':[1]*20})
        self.assertEqual(self.tester.test_duration_difference(constant, constant)['status'], 'degenerate_data')
        self.assertEqual(self.tester.test_variance_stability(constant, constant)['status'], 'degenerate_data')
        self.assertEqual(self.tester.test_winrate_difference(constant, constant)['status'], 'insufficient_normal_approximation')

    def test_non_significance_does_not_claim_equivalence_or_random_cause(self):
        frame = pd.DataFrame({'duration_min':list(range(20)), 'result':[0,1]*10})
        row = self.tester.test_winrate_difference(frame, frame)
        self.assertEqual(row['status'], 'ok')
        self.assertFalse(row['reject_h0'])
        self.assertIn('không chứng minh', row['conclusion'])

    def test_sql4_excludes_groups_with_missing_gold_and_weights_benchmark_by_appearance(self):
        rows = []
        for name, values in [('Sparse',[100.]*14+[None]*6), ('Measured',[10.]*16), ('Small',[-10.]*2)]:
            rows.extend(dict(playername=name, position='mid', teamname='Team', league='LCK',
                             golddiffat10=v, csdiffat10=None, result=1) for v in values)
        with closing(sqlite3.connect(':memory:')) as conn:
            pd.DataFrame(rows).to_sql('tournament_players', conn, index=False)
            result = pd.read_sql_query(queries[4], conn)
        self.assertEqual(list(result.playername), ['Measured'])
        self.assertEqual(result.gold_n.iloc[0], 16)
        self.assertEqual(result.cs_n.iloc[0], 0)
        self.assertEqual(result.position_benchmark_gold_diff.iloc[0], round((1400+160-20)/32))

    def test_sql5_has_one_fixed_side_per_game_in_both_sources(self):
        pro = pd.DataFrame([dict(gameid='g', side=side, golddiffat10=sign*2000,
                                result=int(sign>0), gamelength=1200, datacompleteness='complete')
                            for side,sign in [('Blue',1),('Red',-1)]])
        rank = pd.DataFrame([dict(blueGoldDiff=2000,blueWins=1,gameDuration=1200)])
        with closing(sqlite3.connect(':memory:')) as conn:
            pro.to_sql('tournament_matches_10min', conn, index=False)
            rank.to_sql('matches_10min', conn, index=False)
            result = pd.read_sql_query(queries[5], conn)
        self.assertEqual(result.total_matches.tolist(), [1,1])
        self.assertEqual(set(result.observation_unit), {'match'})
        self.assertEqual(set(result.observation_side), {'Blue'})


if __name__ == '__main__':
    unittest.main()
