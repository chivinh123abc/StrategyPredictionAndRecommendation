from pathlib import Path
import sys
import tempfile
import unittest
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/07_recommender'))
from season_pairs import ROLES, season_counts, seasonal_evidence


class SeasonPairsTests(unittest.TestCase):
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
