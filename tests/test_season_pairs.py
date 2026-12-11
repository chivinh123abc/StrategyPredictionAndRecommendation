from pathlib import Path
import sys
import tempfile
import unittest
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/07_recommender'))
from season_pairs import ROLES, season_counts, seasonal_evidence, weighted_archive


class SeasonPairsTests(unittest.TestCase):
    def test_old_years_share_one_budget_for_roles_and_pairs(self):
        with tempfile.TemporaryDirectory() as directory:
            files=[]
            for year in range(2022,2027):
                path=Path(directory)/f'{year}_test.csv'
                rows=[[f'{year}-01-01',game,'Blue',role,f'{role}{year}','1.1',1500,1]
                      for game in range(20 if year<2024 else 1) for role in ROLES]
                pd.DataFrame(rows,columns='date gameid side position champion patch gamelength result'.split()).to_csv(path,index=False)
                files.append((path,1))
            singles,pairs,total=weighted_archive(pd.Timestamp('2026-02-01',tz='UTC'),2026,.5,tuple(files))
        for counter,keys in [(singles,lambda y:('mid',f'mid{y}')),
                             (pairs,lambda y:('mid',f'mid{y}','bot',f'bot{y}'))]:
            rates=[counter[keys(y)]/total for y in range(2026,2021,-1)]
            for observed,expected in zip(rates,[8/15,4/15,2/15,1/30,1/30]):
                self.assertAlmostEqual(observed,expected)

    def test_window_boundary_patch_and_ambiguous_lineups(self):
        rows=[]
        for game,date,patch in [('ok','2026-01-01','16.1'),('late','2026-03-01','16.2'),
                                ('wrong','2026-01-01','15.1'),('ambiguous','2026-01-01','16.1')]:
            for role in ROLES:
                rows.append([date,game,'Blue',role,role,patch,1500,1])
        rows.append([rows[-1][0],'ambiguous','Blue','sup','second','16.1',1500,1])
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'2026_test.csv'
            pd.DataFrame(rows,columns='date gameid side position champion patch gamelength result'.split()).to_csv(path,index=False)
            singles,pairs,total=season_counts(path,pd.Timestamp('2026-03-01',tz='UTC'),1,'16')
        self.assertEqual(total,1)
        self.assertEqual(singles['mid','mid'],1)
        self.assertEqual(pairs['jng','jng','mid','mid'],1)

    def test_recent_anchor_evidence_reduces_archive_influence(self):
        counts=({('sup','A'):10,('bot','B'):20},{('sup','A','bot','B'):8},100)
        ev=dict(role='sup',champion='A',ally_role='bot',ally='B',effective_lift=1,weighted_anchor_games=1)
        small=seasonal_evidence(counts,10,ev)
        large=seasonal_evidence(counts,10,{**ev,'weighted_anchor_games':100})
        self.assertGreater(small['effective_lift'],large['effective_lift'])
        self.assertEqual(small['season_expected_games'],2)
        self.assertEqual(seasonal_evidence(({}, {}, 0),10,ev),ev)

    def test_common_pick_uses_year_weighted_archive_prior_for_bot_partner(self):
        from unittest.mock import patch
        from draft_advisor import DraftAdvisor, AdvisorPolicy
        from draft_meta import MetaPolicy
        advisor = DraftAdvisor(
            policy=AdvisorPolicy(candidate_min_games=1, season_pairs=True, lane_partner_weight=1.25,
                                 archive_decay=0.75, pick_meta='common_pick', light_personalization=True),
            meta_policy=MetaPolicy(as_of='2026-11-15'),
            explain_matchups=False,
        )
        snap = advisor.context('ALL')[0]
        # Synthetic weighted archive where ('bot', champ_a) pairs heavily with ('sup', sup_x)
        sup_x = next(c for (r, c), n in snap.role_counts.items() if r == 'sup' and n >= 10)
        bots = [c for (r, c), n in snap.role_counts.items() if r == 'bot' and n >= 5][:2]
        a, b = bots[0], bots[1]
        mock_archive = (
            {('sup', sup_x): 100.0, ('bot', a): 50.0, ('bot', b): 50.0},
            {('bot', a, 'sup', sup_x): 40.0, ('bot', b, 'sup', sup_x): 0.0},
            1000.0,
        )
        with patch('draft_advisor.multi_season_counts', return_value=mock_archive):
            rows_with = {r['champion']: r for r in advisor.recommend_picks('bot', {'sup': sup_x}, {}, region='ALL', top_k=100, prioritize_team=True)}
        with patch('draft_advisor.multi_season_counts', return_value=({}, {}, 0)):
            rows_without = {r['champion']: r for r in advisor.recommend_picks('bot', {'sup': sup_x}, {}, region='ALL', top_k=100, prioritize_team=True)}
        self.assertGreater(rows_with[a]['score_components']['pick_frequency']['value'],
                           rows_without[a]['score_components']['pick_frequency']['value'])
        self.assertLess(rows_with[b]['score_components']['pick_frequency']['value'],
                        rows_without[b]['score_components']['pick_frequency']['value'])
