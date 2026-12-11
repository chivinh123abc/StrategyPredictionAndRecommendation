import sys
import unittest
from itertools import permutations
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/07_recommender'))
from pick_continuation import assess_continuations


class ContinuationTests(unittest.TestCase):
    def test_every_role_and_side_uses_distinct_available_partners(self):
        roles=['top','jng','mid','bot','sup']
        for side in ['blue','red']:
            other='blue' if side=='red' else 'red'
            for role,partner_role in permutations(roles,2):
                with self.subTest(side=side,role=role,partner_role=partner_role):
                    rows=[dict(role=r,champion=c,score=v) for r,c,v in
                          [(role,'A',.7),(partner_role,'B',.6),(partner_role,'C',.4),
                           (partner_role,'A',.9),(partner_role,'D',.9)]]
                    pairs={(role,'A',partner_role,c):2 for c in ['B','C']}
                    snapshot=SimpleNamespace(policy=SimpleNamespace(prior_games=5),pair_counts=pairs,
                        pair_weights=pairs,pair_anchor_weights={},pair_candidate_weights={},pair_totals={})
                    state=SimpleNamespace(history=[],schedule=[(side,'pick'),(other,'pick'),(side,'pick')])
                    with patch('pick_continuation.snapshot_counts',return_value=({}, {}, 0)):
                        assess_continuations(rows,state,side,snapshot)
                    plan=rows[0]['continuation']
                    self.assertEqual((plan['champion'],plan['fallback'],plan['options']),('B','C',2))
                    self.assertEqual(plan['intervening'],1)
                    self.assertNotIn('continuation',rows[-1])

    def test_last_pick_has_no_future_teammate(self):
        rows=[dict(role='mid',champion='A',score=.7)]
        assess_continuations(rows,SimpleNamespace(history=[],schedule=[('red','pick')]),'red',None)
        self.assertNotIn('continuation',rows[0])

    def test_bot_duo_keeps_full_lift_while_cross_lane_is_attenuated(self):
        def run_pair(r1,r2):
            rows=[dict(role=r1,champion='A',score=.5),dict(role=r2,champion='B',score=.5)]
            pairs={(r1,'A',r2,'B'):20}
            snapshot=SimpleNamespace(policy=SimpleNamespace(prior_games=5),pair_counts=pairs,
                pair_weights=pairs,pair_anchor_weights={(r1,r2,'B'):20,(r2,r1,'A'):20},
                pair_candidate_weights={(r1,'A',r2):20},pair_totals={(r1,r2):100})
            state=SimpleNamespace(history=[],schedule=[('blue','pick'),('blue','pick')])
            with patch('pick_continuation.snapshot_counts',return_value=({}, {}, 0)):
                assess_continuations(rows,state,'blue',snapshot)
            return rows[0]['continuation']['score']
        self.assertGreater(run_pair('bot','sup'),run_pair('bot','top'))

    def test_shallow_partners_use_smooth_floor_instead_of_zero_cliff(self):
        rows=[dict(role='bot',champion='A',score=.5),dict(role='sup',champion='B',score=.5)]
        pairs={('bot','A','sup','B'):10}
        snapshot=SimpleNamespace(policy=SimpleNamespace(prior_games=5),pair_counts=pairs,
            pair_weights=pairs,pair_anchor_weights={('bot','sup','B'):10,('sup','bot','A'):10},
            pair_candidate_weights={('bot','A','sup'):10},pair_totals={('bot','sup'):100})
        state=SimpleNamespace(history=[],schedule=[('blue','pick'),('red','pick'),('red','pick'),('blue','pick')])
        with patch('pick_continuation.snapshot_counts',return_value=({}, {}, 0)):
            assess_continuations(rows,state,'blue',snapshot)
        plan=rows[0]['continuation']
        self.assertIsNone(plan['fallback'])
        self.assertGreater(plan['score'],0.0)
        self.assertLess(plan['score'],0.5)

    def test_historical_share_uses_candidate_row_anchor_weight(self):
        def run(row_w,partner_w):
            rows=[dict(role='bot',champion='A',score=.5),dict(role='sup',champion='B',score=.5)]
            pairs={('bot','A','sup','B'):1}
            snapshot=SimpleNamespace(policy=SimpleNamespace(prior_games=10),pair_counts=pairs,
                pair_weights=pairs,pair_anchor_weights={('bot','sup','B'):partner_w,('sup','bot','A'):row_w},
                pair_candidate_weights={('bot','A','sup'):1},pair_totals={('bot','sup'):100})
            state=SimpleNamespace(history=[],schedule=[('blue','pick'),('blue','pick')])
            season=({('bot','A'):100,('sup','B'):100},{('bot','A','sup','B'):60},1000)
            with patch('pick_continuation.snapshot_counts',return_value=season):
                assess_continuations(rows,state,'blue',snapshot)
            return rows[0]['continuation']['score']
        # A rare candidate row (row_w=1) leans more on strong season lift than a frequent row (row_w=40),
        # even when partner_w is large.
        self.assertGreater(run(row_w=1,partner_w=40),run(row_w=40,partner_w=40))
