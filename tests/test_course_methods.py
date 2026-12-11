import sys
import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [
    str(ROOT / "src"),
    str(ROOT / "src" / "02_preprocessing"),
    str(ROOT / "src" / "05_visualization"),
    str(ROOT / "src" / "07_recommender"),
]

from analysis_data import DB_PATH, load_clean_tables, complete_10min
from course_methods_audit import (
    run_chapter1_distributions,
    run_chapter2_methods,
    run_chapter5_extended_sql,
    run_chapter5x_pandas,
)
from collaborative_filtering import CollaborativeFilteringRecommender


class CourseMethodsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rank, cls.matches, cls.players = load_clean_tables(DB_PATH)
        cls.matches_10m = complete_10min(cls.matches)

    def test_chapter1_clt_reduces_skewness_and_matches_theoretical_se(self):
        res = run_chapter1_distributions(self.matches_10m)
        clt = res["central_limit_theorem"]
        self.assertLess(abs(clt["sample_means_skewness"]), abs(clt["population_skewness"]))
        self.assertAlmostEqual(clt["sample_means_std_empirical"], clt["theoretical_se_sigma_over_sqrt_n"], delta=0.10)

    def test_chapter2_stratified_beats_srswor_and_mice_beats_mean_imputation(self):
        res = run_chapter2_methods(self.matches, self.matches_10m)
        samp = res["sampling_srswor_vs_stratified"]
        self.assertLess(samp["stratified_mean_tvd"], samp["srswor_mean_tvd"])
        imp = res["imputation_masked_benchmark"]
        self.assertLess(imp["iterative_mice_imputation"]["std_mae"], imp["mean_imputation"]["std_mae"])
        self.assertLess(imp["knn_imputation_k5"]["std_mae"], imp["mean_imputation"]["std_mae"])
        self.assertEqual(len(res["feature_subset_selection"]["forward_selection_top3"]), 3)

    def test_chapter5_and_5x_extended_sql_and_pandas_outputs(self):
        sql_res = run_chapter5_extended_sql(DB_PATH)
        for key in [
            "q6_exists_teams_in_both_domestic_and_worlds",
            "q7_not_exists_picked_never_banned_champions",
            "q8_except_worlds_champions_not_in_lck",
            "q9_scalar_and_correlated_subquery_above_league_avg",
        ]:
            self.assertGreater(sql_res[key]["row_count"], 0)
        pd_res = run_chapter5x_pandas(self.matches, self.players)
        self.assertGreater(len(pd_res["pivot_table_league_by_side_winrate"]), 0)
        self.assertGreater(len(pd_res["multiindex_league_year"]), 0)
        self.assertGreater(pd_res["groupby_filter_kept_rows"], 0)

    def test_chapter6_cf_respects_cutoff_and_improves_over_mean_rmse(self):
        cutoff = pd.Timestamp("2026-08-01T00:00:00Z")
        cf = CollaborativeFilteringRecommender(players=self.players, before=cutoff, min_item_games=5, n_neighbors=10)
        self.assertTrue((pd.to_datetime(cf.players["date"], utc=True) < cutoff).all())
        res_uu = cf.recommend("Faker", "mid", mode="user_user", top_k=5)
        res_ii = cf.recommend("Faker", "mid", mode="item_item", top_k=5)
        self.assertEqual(res_uu["status"], "ok")
        self.assertEqual(res_ii["status"], "ok")
        self.assertEqual(len(res_uu["recommendations"]), 5)
        self.assertEqual(len(res_ii["recommendations"]), 5)
        # Cold-start user handled cleanly without fabricating scores
        cold = cf.recommend("__nonexistent_player__", "mid", mode="item_item", top_k=5)
        self.assertEqual(cold["status"], "cold_start_user")
        self.assertEqual(cold["recommendations"], [])
        rmse = cf.evaluate_rating_rmse("mid")
        self.assertLess(rmse["user_user_cf"]["rmse"], rmse["global_mean_baseline"]["rmse"])
        self.assertLess(rmse["item_item_cf"]["rmse"], rmse["global_mean_baseline"]["rmse"])

    def test_draft_advisor_uses_hybrid_cb_item_cf_and_falls_back_on_cold_start(self):
        from draft_advisor import DraftAdvisor, AdvisorPolicy
        from draft_meta import MetaPolicy
        adv = DraftAdvisor(
            policy=AdvisorPolicy(candidate_min_games=1, pick_meta="common_pick", light_personalization=True),
            meta_policy=MetaPolicy(as_of="2026-11-14"),
            explain_matchups=False,
        )
        scores, source = adv.content_scores("Faker", "mid", "ALL", None)
        self.assertIn("Hybrid Content-Based + Item-Item CF", source)
        self.assertGreater(len(scores), 0)
        # Cold-start / anonymous player falls back cleanly without crashing
        cold_scores, cold_source = adv.content_scores(None, "mid", "ALL", None)
        self.assertEqual(cold_scores, {})
        self.assertNotIn("Hybrid", cold_source)

    def test_generated_course_coverage_artifacts_exist(self):
        expected = [
            ROOT / "reports/course_coverage/REPORT.md",
            ROOT / "reports/course_coverage/ch1_ch2_ch5_results.json",
            ROOT / "reports/course_coverage/ch4_ml_benchmark.json",
            ROOT / "reports/course_coverage/ch4_ml_classification.csv",
            ROOT / "reports/course_coverage/ch4_ml_regression.csv",
            ROOT / "reports/course_coverage/ch6_cf_evaluation.json",
            ROOT / "reports/course_coverage/ch6_cf_comparison.csv",
            ROOT / "reports/figures/fig_ch3_errorbars_clt.png",
            ROOT / "reports/figures/fig_ch3_2d_kde_contour.png",
            ROOT / "reports/figures/fig_ch3_3d_scatter.png",
            ROOT / "reports/figures/fig_ch4_bias_variance.png",
        ]
        for p in expected:
            self.assertTrue(p.is_file() and p.stat().st_size > 0, f"Missing or empty artifact: {p}")


if __name__ == "__main__":
    unittest.main()
