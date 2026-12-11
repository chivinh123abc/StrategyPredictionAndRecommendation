import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "07_recommender"))

from draft_advisor import DraftAdvisor  # noqa: E402
from post_draft_analysis import analyze_completed_draft, classify_team_cluster, predict_reference_win_probability  # noqa: E402


class PostDraftAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.advisor = DraftAdvisor()
        cls.snapshot, _, _ = cls.advisor.context("ALL")
        cls.blue_picks = {
            "top": "Rumble",
            "jng": "Vi",
            "mid": "Orianna",
            "bot": "Varus",
            "sup": "Poppy",
        }
        cls.red_picks = {
            "top": "K'Sante",
            "jng": "Sejuani",
            "mid": "Azir",
            "bot": "Zeri",
            "sup": "Rakan",
        }

    def test_win_probability_calibrated_and_sums_to_one(self):
        wp = predict_reference_win_probability(self.blue_picks, self.red_picks, region="ALL")
        self.assertIsNotNone(wp)
        self.assertAlmostEqual(wp["blue"] + wp["red"], 1.0, places=4)
        self.assertGreater(wp["blue"], 0.01)
        self.assertLess(wp["blue"], 0.99)
        self.assertIn("55", wp["notice"])

    def test_cluster_assignment_returns_valid_cluster(self):
        cl = classify_team_cluster(self.blue_picks)
        self.assertIsNotNone(cl)
        self.assertIn(cl["id"], (0, 1, 2, 3))
        self.assertEqual(len(cl["mean_base_stats"]), 5)

    def test_incomplete_state_returns_none(self):
        state = SimpleNamespace(complete=False, picks={"blue": self.blue_picks, "red": self.red_picks})
        self.assertIsNone(analyze_completed_draft(state, self.advisor, self.snapshot, {"blue": "T1", "red": "Gen.G"}))

    def test_complete_state_returns_full_structured_summary(self):
        state = SimpleNamespace(complete=True, picks={"blue": self.blue_picks, "red": self.red_picks})
        result = analyze_completed_draft(state, self.advisor, self.snapshot, {"blue": "T1", "red": "Gen.G"}, region="ALL")
        self.assertIsNotNone(result)
        self.assertEqual(result["version"], "post_draft_analysis_v1")
        self.assertIsNotNone(result["win_probability"])
        self.assertGreater(result["win_probability"]["trained_games"], 1000)
        self.assertEqual(
            set(result["win_probability"]["learned_coefficients"].keys()),
            {"lane_matchup", "champion_wr", "duo_synergy"},
        )
        for side in ("blue", "red"):
            s = result["sides"][side]
            self.assertIn(s["profile"], ("early_snowball", "late_scaling", "midgame_cautious", "balanced"))
            self.assertEqual(len(s["champions"]), 5)
            self.assertIsNotNone(s["cluster"])
            self.assertTrue(s["recommendation"])
        self.assertAlmostEqual(
            result["sides"]["blue"]["early_share"] + result["sides"]["red"]["early_share"], 1.0, places=4
        )
        self.assertAlmostEqual(
            result["sides"]["blue"]["late_share"] + result["sides"]["red"]["late_share"], 1.0, places=4
        )
        self.assertEqual(len(result["lanes"]), 5)
        for lane in result["lanes"]:
            lt = lane["lane_tempo"]
            self.assertIn(lt["early_edge"], ("blue", "red", "even"))
            self.assertIn(lt["late_edge"], ("blue", "red", "even"))
            self.assertTrue(lt["early_note"])
            self.assertTrue(lt["late_note"])
            self.assertGreaterEqual(lane["pro_all_games"], lane["pro_games"])
        self.assertTrue(result["tempo_comparison"])

    def test_lookback_120_and_180_expand_window_games(self):
        from draft_meta import MetaPolicy
        s60 = DraftAdvisor(meta_policy=MetaPolicy(lookback_days=60)).context("ALL")[0].metadata()["history_games"]
        s120 = DraftAdvisor(meta_policy=MetaPolicy(lookback_days=120)).context("ALL")[0].metadata()["history_games"]
        s180 = DraftAdvisor(meta_policy=MetaPolicy(lookback_days=180)).context("ALL")[0].metadata()["history_games"]
        self.assertGreater(s120, s60)
        self.assertGreaterEqual(s180, s120)


if __name__ == "__main__":
    unittest.main()
