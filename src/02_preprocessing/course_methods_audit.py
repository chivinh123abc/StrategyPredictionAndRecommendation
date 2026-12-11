"""Audit & apply remaining course methods from Chapters 1, 2, 5, and 5x on clean LoL data.

Covers:
  - Chapter 1 (Slides 29-42): Skewness, Normal PDF comparison, Central Limit Theorem (CLT).
  - Chapter 2 (Slides 16-23, 41-50):
      * Imputation benchmark (Mean, Median, kNN, Iterative/MICE) via masked validation.
      * Sampling comparison (SRSWOR vs Stratified sampling by league).
      * Feature Subset Selection (Forward Selection & Backward Elimination).
  - Chapter 5 (Slides 36-41): SQL Correlated Subquery, EXISTS / NOT EXISTS, EXCEPT, Scalar Subquery.
  - Chapter 5x (Slides 18-24, 63-70): MultiIndex, groupby().filter(), groupby().transform(), pivot_table().
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import SimpleImputer, KNNImputer, IterativeImputer
from sklearn.feature_selection import SequentialFeatureSelector
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from analysis_data import DB_PATH, load_clean_tables, complete_10min, open_clean_connection

OUT_DIR = ROOT / "reports" / "course_coverage"


def run_chapter1_distributions(matches_10m: pd.DataFrame) -> dict:
    """Chapter 1 (Slides 29-42): Descriptive skewness & Central Limit Theorem check."""
    cols = ["golddiffat10", "xpdiffat10", "csdiffat10", "gamelength"]
    summary = {}
    blue = matches_10m[matches_10m["side"] == "Blue"].copy()
    blue["gamelength_min"] = blue["gamelength"] / 60.0
    for col in ["golddiffat10", "xpdiffat10", "csdiffat10", "gamelength_min"]:
        s = blue[col].dropna().astype(float)
        q1, med, q3 = s.quantile([0.25, 0.50, 0.75])
        summary[col] = {
            "n": int(len(s)),
            "mean": round(float(s.mean()), 3),
            "median": round(float(med), 3),
            "std": round(float(s.std(ddof=1)), 3),
            "q1": round(float(q1), 3),
            "q3": round(float(q3), 3),
            "iqr": round(float(q3 - q1), 3),
            "skewness": round(float(s.skew()), 4),
            "skew_direction": "right_skewed" if s.skew() > 0.2 else ("left_skewed" if s.skew() < -0.2 else "approximately_symmetric"),
        }

    # Central Limit Theorem experiment on skewed gamelength_min (sample means n=30, 1000 resamples)
    pop = blue["gamelength_min"].dropna().to_numpy(dtype=float)
    rng = np.random.default_rng(42)
    clt_means = np.array([rng.choice(pop, size=30, replace=True).mean() for _ in range(1000)])
    pop_mean, pop_std = float(pop.mean()), float(pop.std(ddof=1))
    clt = {
        "variable": "gamelength_min",
        "population_n": int(len(pop)),
        "population_mean": round(pop_mean, 4),
        "population_std": round(pop_std, 4),
        "population_skewness": round(float(pd.Series(pop).skew()), 4),
        "sample_size_n": 30,
        "resamples": 1000,
        "sample_means_mean": round(float(clt_means.mean()), 4),
        "sample_means_std_empirical": round(float(clt_means.std(ddof=1)), 4),
        "theoretical_se_sigma_over_sqrt_n": round(pop_std / np.sqrt(30), 4),
        "sample_means_skewness": round(float(pd.Series(clt_means).skew()), 4),
    }
    return {"descriptive_and_skewness": summary, "central_limit_theorem": clt}


def run_chapter2_methods(matches: pd.DataFrame, matches_10m: pd.DataFrame) -> dict:
    """Chapter 2: Sampling (SRSWOR vs Stratified), Imputation comparison, Feature Subset Selection."""
    # 1. Sampling: SRSWOR vs Stratified by league (10% sample, 200 trials)
    blue_all = matches[matches["side"] == "Blue"][["gameid", "league", "result"]].drop_duplicates("gameid")
    true_props = blue_all["league"].value_counts(normalize=True).sort_index()
    rng = np.random.default_rng(42)
    sample_frac = 0.10
    n_sample = int(round(len(blue_all) * sample_frac))

    srswor_tvd = []
    strat_tvd = []
    for seed in range(200):
        # SRSWOR
        s_idx = rng.choice(len(blue_all), size=n_sample, replace=False)
        s_props = blue_all.iloc[s_idx]["league"].value_counts(normalize=True).reindex(true_props.index, fill_value=0.0)
        srswor_tvd.append(0.5 * float((s_props - true_props).abs().sum()))
        # Stratified by league
        parts = []
        for lg, grp in blue_all.groupby("league"):
            k = max(1, int(round(len(grp) * sample_frac)))
            k = min(k, len(grp))
            parts.append(grp.iloc[rng.choice(len(grp), size=k, replace=False)])
        st_df = pd.concat(parts, ignore_index=True)
        st_props = st_df["league"].value_counts(normalize=True).reindex(true_props.index, fill_value=0.0)
        strat_tvd.append(0.5 * float((st_props - true_props).abs().sum()))

    sampling_res = {
        "population_games": int(len(blue_all)),
        "sample_fraction": sample_frac,
        "trials": 200,
        "true_league_proportions": {k: round(float(v), 4) for k, v in true_props.items()},
        "srswor_mean_tvd": round(float(np.mean(srswor_tvd)), 5),
        "srswor_max_tvd": round(float(np.max(srswor_tvd)), 5),
        "stratified_mean_tvd": round(float(np.mean(strat_tvd)), 5),
        "stratified_max_tvd": round(float(np.max(strat_tvd)), 5),
    }

    # 2. Imputation benchmark (masked 15% of golddiffat10, xpdiffat10, csdiffat10 on complete 10min Pro games)
    feat_cols = ["golddiffat10", "xpdiffat10", "csdiffat10", "killsat10", "deathsat10"]
    blue_10 = matches_10m[matches_10m["side"] == "Blue"][feat_cols].dropna().reset_index(drop=True)
    X_true = blue_10.to_numpy(dtype=float)
    rng_imp = np.random.default_rng(42)
    mask = np.zeros_like(X_true, dtype=bool)
    # Mask 15% of values in first 3 continuous columns (keep kills/deaths observed as predictors)
    mask[:, :3] = rng_imp.random((len(X_true), 3)) < 0.15
    X_masked = X_true.copy()
    X_masked[mask] = np.nan

    # Evaluate on standardized scale so MAE/RMSE across gold/xp/cs are commensurable, plus raw golddiffat10 MAE
    scaler_ref = StandardScaler().fit(X_true)
    X_true_z = scaler_ref.transform(X_true)
    imputers = {
        "mean_imputation": SimpleImputer(strategy="mean"),
        "median_imputation": SimpleImputer(strategy="median"),
        "knn_imputation_k5": KNNImputer(n_neighbors=5),
        "iterative_mice_imputation": IterativeImputer(random_state=42, max_iter=15),
    }
    imp_results = {}
    for name, imp in imputers.items():
        if name == "knn_imputation_k5":
            # Scale before kNN distance calculation, then inverse-transform
            sc = StandardScaler()
            X_s = sc.fit_transform(X_masked)
            X_hat = sc.inverse_transform(imp.fit_transform(X_s))
        else:
            X_hat = imp.fit_transform(X_masked)
        X_hat_z = scaler_ref.transform(X_hat)
        diff_z = X_hat_z[mask] - X_true_z[mask]
        gold_mask = mask[:, 0]
        gold_mae = float(np.mean(np.abs(X_hat[gold_mask, 0] - X_true[gold_mask, 0])))
        gold_rmse = float(np.sqrt(np.mean((X_hat[gold_mask, 0] - X_true[gold_mask, 0]) ** 2)))
        imp_results[name] = {
            "masked_cells": int(mask.sum()),
            "std_mae": round(float(np.mean(np.abs(diff_z))), 4),
            "std_rmse": round(float(np.sqrt(np.mean(diff_z ** 2))), 4),
            "golddiffat10_mae": round(gold_mae, 2),
            "golddiffat10_rmse": round(gold_rmse, 2),
        }

    # 3. Feature Subset Selection (Forward Selection & Backward Elimination — Ch 2 Slides 45-48)
    df_fs = matches_10m[matches_10m["side"] == "Blue"][feat_cols + ["result"]].dropna().copy()
    df_fs["kill_diff"] = df_fs["killsat10"] - df_fs["deathsat10"]
    df_fs["kda_ratio"] = (df_fs["killsat10"] + 1.0) / (df_fs["deathsat10"] + 1.0)
    candidate_cols = ["golddiffat10", "xpdiffat10", "csdiffat10", "killsat10", "deathsat10", "kill_diff", "kda_ratio"]
    X_fs = StandardScaler().fit_transform(df_fs[candidate_cols].to_numpy(dtype=float))
    y_fs = df_fs["result"].to_numpy(dtype=int)
    base_clf = LogisticRegression(max_iter=500, random_state=42)
    sfs_fwd = SequentialFeatureSelector(base_clf, n_features_to_select=3, direction="forward", cv=5, scoring="roc_auc")
    sfs_fwd.fit(X_fs, y_fs)
    sfs_bwd = SequentialFeatureSelector(base_clf, n_features_to_select=3, direction="backward", cv=5, scoring="roc_auc")
    sfs_bwd.fit(X_fs, y_fs)

    fs_res = {
        "n_games": int(len(df_fs)),
        "candidate_features": candidate_cols,
        "n_selected": 3,
        "forward_selection_top3": [c for c, keep in zip(candidate_cols, sfs_fwd.get_support()) if keep],
        "backward_elimination_top3": [c for c, keep in zip(candidate_cols, sfs_bwd.get_support()) if keep],
        "note": "Evaluated with 5-fold CV ROC-AUC using LogisticRegression on clean Pro Blue-side minute-10 records.",
    }
    return {
        "sampling_srswor_vs_stratified": sampling_res,
        "imputation_masked_benchmark": imp_results,
        "feature_subset_selection": fs_res,
    }


def run_chapter5_extended_sql(db_path: Path = DB_PATH) -> dict:
    """Chapter 5 (Slides 36-41): Correlated Subquery, EXISTS / NOT EXISTS, EXCEPT, Scalar Subquery."""
    conn = open_clean_connection(db_path)
    queries = {
        "q6_exists_teams_in_both_domestic_and_worlds": """
            SELECT DISTINCT m1.teamname
            FROM tournament_matches m1
            WHERE m1.league IN ('LCK', 'LPL', 'LCP')
              AND EXISTS (
                  SELECT 1 FROM tournament_matches m2
                  WHERE m2.teamname = m1.teamname
                    AND UPPER(m2.league) = 'WLDS'
              )
            ORDER BY m1.teamname
        """,
        "q7_not_exists_picked_never_banned_champions": """
            SELECT p.champion, COUNT(*) AS pick_games
            FROM tournament_players p
            WHERE NOT EXISTS (
                SELECT 1 FROM tournament_matches m
                WHERE p.champion IN (m.ban1, m.ban2, m.ban3, m.ban4, m.ban5)
            )
            GROUP BY p.champion
            HAVING COUNT(*) >= 3
            ORDER BY pick_games DESC, p.champion
        """,
        "q8_except_worlds_champions_not_in_lck": """
            SELECT DISTINCT p.champion
            FROM tournament_players p
            JOIN tournament_matches m ON p.gameid = m.gameid AND p.side = m.side
            WHERE UPPER(m.league) = 'WLDS'
            EXCEPT
            SELECT DISTINCT p.champion
            FROM tournament_players p
            JOIN tournament_matches m ON p.gameid = m.gameid AND p.side = m.side
            WHERE UPPER(m.league) = 'LCK'
            ORDER BY champion
        """,
        "q9_scalar_and_correlated_subquery_above_league_avg": """
            SELECT m.league, m.teamname,
                   COUNT(*) AS games,
                   ROUND(AVG(m.result) * 100.0, 2) AS winrate_pct,
                   ROUND(AVG(m.gamelength) / 60.0, 2) AS avg_min,
                   ROUND((SELECT AVG(m_all.gamelength) / 60.0 FROM tournament_matches m_all), 2) AS global_avg_min
            FROM tournament_matches m
            GROUP BY m.league, m.teamname
            HAVING COUNT(*) >= 30
               AND AVG(m.result) > (
                   SELECT AVG(m2.result) FROM tournament_matches m2 WHERE m2.league = m.league
               )
            ORDER BY winrate_pct DESC, games DESC
            LIMIT 12
        """,
    }
    results = {}
    for name, sql in queries.items():
        df = pd.read_sql_query(sql, conn)
        results[name] = {
            "row_count": int(len(df)),
            "preview": df.head(10).to_dict(orient="records"),
        }
    conn.close()
    return results


def run_chapter5x_pandas(matches: pd.DataFrame, players: pd.DataFrame) -> dict:
    """Chapter 5x (Slides 18-24, 63-70): MultiIndex, groupby().filter(), groupby().transform(), pivot_table()."""
    m = matches.copy()
    m["year"] = pd.to_datetime(m["date"], utc=True, errors="coerce").dt.year
    # 1. pivot_table (league x side -> Blue vs Red winrate)
    piv_side = pd.pivot_table(m, values="result", index="league", columns="side", aggfunc="mean").round(4)

    # 2. MultiIndex (league, year) summary
    mi = m.groupby(["league", "year"]).agg(
        team_games=("result", "size"),
        avg_duration_min=("gamelength", lambda s: round(float(s.mean() / 60.0), 2)),
    )
    mi_rows = [{"league": lg, "year": int(yr), "team_games": int(r["team_games"]), "avg_duration_min": float(r["avg_duration_min"])}
               for (lg, yr), r in mi.iterrows()]

    # 3. groupby().filter() & groupby().transform() on Pro player stats (role-centered gold & damage)
    p = players[["position", "champion", "totalgold", "damagetochampions", "result"]].dropna().copy()
    p_filtered = p.groupby(["position", "champion"]).filter(lambda g: len(g) >= 20).copy()
    p_filtered["gold_vs_role_mean"] = p_filtered.groupby("position")["totalgold"].transform(lambda x: x - x.mean())
    p_filtered["dmg_vs_role_mean"] = p_filtered.groupby("position")["damagetochampions"].transform(lambda x: x - x.mean())
    top_role_rel = (
        p_filtered.groupby(["position", "champion"])
        .agg(games=("result", "size"), avg_gold_vs_role=("gold_vs_role_mean", "mean"), avg_dmg_vs_role=("dmg_vs_role_mean", "mean"))
        .reset_index()
        .sort_values(["position", "avg_dmg_vs_role"], ascending=[True, False])
        .groupby("position")
        .head(2)
    )
    return {
        "pivot_table_league_by_side_winrate": piv_side.to_dict(orient="index"),
        "multiindex_league_year": mi_rows,
        "groupby_filter_kept_rows": int(len(p_filtered)),
        "groupby_filter_total_rows": int(len(p)),
        "groupby_transform_top2_dmg_above_role_mean": [
            {
                "position": r["position"],
                "champion": r["champion"],
                "games": int(r["games"]),
                "avg_gold_vs_role": round(float(r["avg_gold_vs_role"]), 1),
                "avg_dmg_vs_role": round(float(r["avg_dmg_vs_role"]), 1),
            }
            for _, r in top_role_rel.iterrows()
        ],
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _, matches, players = load_clean_tables(DB_PATH)
    matches_10m = complete_10min(matches)
    payload = {
        "chapter_1_distributions_clt": run_chapter1_distributions(matches_10m),
        "chapter_2_prep_methods": run_chapter2_methods(matches, matches_10m),
        "chapter_5_extended_sql": run_chapter5_extended_sql(DB_PATH),
        "chapter_5x_advanced_pandas": run_chapter5x_pandas(matches, players),
    }
    out_json = OUT_DIR / "ch1_ch2_ch5_results.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out_json}")
    print("Ch1 CLT:", payload["chapter_1_distributions_clt"]["central_limit_theorem"])
    print("Ch2 Sampling:", {k: payload["chapter_2_prep_methods"]["sampling_srswor_vs_stratified"][k] for k in ["srswor_mean_tvd", "stratified_mean_tvd"]})
    print("Ch2 Imputation:", payload["chapter_2_prep_methods"]["imputation_masked_benchmark"])
    print("Ch2 Feature Selection:", payload["chapter_2_prep_methods"]["feature_subset_selection"])
    print("Ch5 SQL row counts:", {k: v["row_count"] for k, v in payload["chapter_5_extended_sql"].items()})


if __name__ == "__main__":
    main()
