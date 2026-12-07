from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/07_recommender'))
from ban_history import BanHistory,ban_history_for
from draft_quality import retrieval_metrics,quality_report


class BanHistoryTests(unittest.TestCase):
    def snapshot(self):
        return SimpleNamespace(target_patch='16.20',patch_games={'past'},patch_role_counts={('bot','Mage'):2,('mid','Mage'):3},
            matches=pd.DataFrame([{'gameid':'past','ban1':'BanOnly','ban2':'Mage','ban4':'Mage'},
                                  {'gameid':'past','ban1':'BanOnly','ban2':'noban','ban4':None},
                                  {'gameid':'future','ban1':'Future','ban2':'Future','ban4':'Future'}]))

    def test_count_once_per_game_patch_only_and_phase_separation(self):
        h=BanHistory(self.snapshot());e=h.evidence('Mage')
        self.assertEqual((e['games'],e['ban_games'],e['phase1_ban_games'],e['phase2_ban_games']),(1,1,1,1))
        self.assertEqual(h.evidence('Future')['ban_games'],0)
        self.assertEqual(h.evidence('Mage')['observed_role_games'],{'bot':2,'mid':3})

    def test_ban_only_pool_exclusions_and_unknown_role(self):
        h=BanHistory(self.snapshot())
        self.assertEqual({r['champion'] for r in h.pool(min_games=1)},{'BanOnly','Mage'})
        self.assertEqual([r['champion'] for r in h.pool(unavailable=['Mage'],protected=['BanOnly'],min_games=1)],[])
        self.assertEqual([r['champion'] for r in h.pool(min_games=1,target_role='bot')],['Mage'])
        self.assertEqual(h.evidence('BanOnly')['observed_role_games'],{})
        self.assertFalse(h.evidence('Mage')['affects_ranking'])

    def test_empty_history_and_cache_are_cutoff_local(self):
        a=self.snapshot();b=self.snapshot();b.patch_games=set()
        self.assertIs(ban_history_for(a),ban_history_for(a))
        self.assertIsNot(ban_history_for(a),ban_history_for(b))
        self.assertIsNone(ban_history_for(b).evidence('Mage')['ban_rate'])
        self.assertEqual(BanHistory(SimpleNamespace()).evidence('Mage')['status'],'no_patch_history')
        with self.assertRaises(ValueError):ban_history_for(a).pool(min_games=0)


class QualityTests(unittest.TestCase):
    def test_micro_can_improve_while_macro_regresses_and_uncovered_stays(self):
        a=[{'target':'Common','rank':1}]*9+[{'target':'Rare','rank':None}]
        m=retrieval_metrics(a)
        self.assertAlmostEqual(m['recall_at_5'],.9)
        self.assertAlmostEqual(m['macro_champion_recall5'],.5)
        self.assertAlmostEqual(m['candidate_coverage'],.9)
        self.assertEqual(quality_report(a)['target']['Rare']['queries'],1)

    def test_empty_and_invalid_rank(self):
        self.assertIsNone(retrieval_metrics([])['recall_at_5'])
        with self.assertRaises(ValueError):retrieval_metrics([{'target':'Any','rank':0}])


if __name__=='__main__':unittest.main()
