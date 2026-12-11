"""Fair chronological validation comparing Chapter 6 Recommender paradigms:
Popularity vs Content-Based vs User-User CF vs Item-Item CF vs Hybrid (CB + Item-Item CF).

Uses the exact same chronological validation split (299 games / 2,990 queries) as evaluate_content_based.py.
Reports both per-query (micro) and equal-weight champion (macro) Recall@5/10, Precision@10, MRR@10,
coverage, cold-start behavior, and utility-matrix RMSE/MAE across all 5 roles.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / "src"),
    str(ROOT / "src" / "06_machine_learning"),
    str(ROOT / "src" / "07_recommender"),
]
from analysis_data import load_clean_tables
from draft_model import load_pivoted_draft_data
from validation import split_groups, fingerprint
from content_based import ContentBasedRecommender
from collaborative_filtering import CollaborativeFilteringRecommender

OUT_DIR = ROOT / "reports" / "course_coverage"


def _summarize(rows: list[dict]) -> dict:
    if not rows:
        return {"queries": 0}
    df = pd.DataFrame(rows)
    out = {
        "queries": int(len(df)),
        "unique_champions": int(df["champion"].nunique()),
        "candidate_coverage": round(float(df["covered"].mean()), 4),
    }
    for k in [5, 10]:
        hit = (df["rank"] <= k).astype(float)
        out[f"recall_at_{k}"] = round(float(hit.mean()), 4)
        out[f"precision_at_{k}"] = round(float(hit.mean() / k), 4)
        out[f"mrr_at_{k}"] = round(float(np.where(df["rank"] <= k, 1.0 / df["rank"], 0.0).mean()), 4)
        out[f"macro_recall_at_{k}"] = round(float(df.assign(h=hit).groupby("champion")["h"].mean().mean()), 4)
    return out


def evaluate() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draft = load_pivoted_draft_data()
    parts, _ = split_groups(draft)
    heldout = parts["validation"]
    cutoff = pd.to_datetime(heldout.date, utc=True).min()

    cb = ContentBasedRecommender(before=cutoff)
    cf = CollaborativeFilteringRecommender(before=cutoff, min_item_games=cb.min_games, n_neighbors=10)

    all_players = load_clean_tables()[2]
    queries = all_players[all_players.gameid.isin(heldout.gameid)].sort_values(["gameid", "participantid"])
    exclusion = all_players.groupby("gameid").champion.agg(set).to_dict()

    methods = ["popularity", "content_based", "user_user_cf", "item_item_cf", "hybrid_cb_item_cf"]
    records = {m: [] for m in methods}

    for q in queries.itertuples(index=False):
        unavailable = exclusion[q.gameid] - {q.champion}
        catalog = cb.catalog(q.position)
        eligible = [c for c, v in catalog["vectors"].iterrows()
                    if c not in unavailable and np.linalg.norm(v.to_numpy()) > 0]
        covered = q.champion in eligible

        # 1. Popularity
        pop_rank = sorted(eligible, key=lambda c: (-int(catalog["games"].loc[c]), c))

        # 2. Content-Based (cosine)
        cb_resp = cb.recommend_for_player(q.playername, q.position, already_banned=unavailable, top_k=10000)
        cb_scores = {r["champion"]: float(r["cosine_similarity"]) for r in cb_resp["recommendations"]}
        cb_rank = [r["champion"] for r in cb_resp["recommendations"]]

        # 3. User-User CF
        uu_resp = cf.recommend(q.playername, q.position, mode="user_user", already_banned=unavailable, eligible_items=eligible, top_k=10000)
        uu_rank = [r["champion"] for r in uu_resp["recommendations"]]

        # 4. Item-Item CF
        ii_resp = cf.recommend(q.playername, q.position, mode="item_item", already_banned=unavailable, eligible_items=eligible, top_k=10000)
        ii_scores = {r["champion"]: float(r["combined_score"]) for r in ii_resp["recommendations"]}
        ii_rank = [r["champion"] for r in ii_resp["recommendations"]]

        # 5. Hybrid (Chapter 6 Slide 43: linear combination of normalized Item-Item CF + Content-Based, fallback to CB for cold-start)
        max_ii = max(ii_scores.values()) if ii_scores else 0.0
        hybrid_scored = []
        for c in eligible:
            s_cb = cb_scores.get(c, 0.0)
            s_ii = (ii_scores.get(c, 0.0) / max_ii) if max_ii > 0 else 0.0
            # Blend 60% Item-Item CF + 40% Content-Based when CF signal exists; fall back smoothly to CB otherwise
            h = (0.60 * s_ii + 0.40 * s_cb) if max_ii > 0 else s_cb
            if h > 0:
                hybrid_scored.append((h, c))
        hybrid_scored.sort(key=lambda t: (-t[0], t[1]))
        hyb_rank = [c for _, c in hybrid_scored]

        warm = cb_resp["status"] == "ok"
        for name, ranked in [
            ("popularity", pop_rank),
            ("content_based", cb_rank),
            ("user_user_cf", uu_rank),
            ("item_item_cf", ii_rank),
            ("hybrid_cb_item_cf", hyb_rank),
        ]:
            records[name].append({
                "gameid": q.gameid,
                "role": q.position,
                "champion": q.champion,
                "covered": covered,
                "warm": warm,
                "rank": ranked.index(q.champion) + 1 if q.champion in ranked else float("inf"),
            })

    overall = {m: _summarize(records[m]) for m in methods}
    warm_cohort = {m: _summarize([r for r in records[m] if r["warm"]]) for m in methods}
    cold_cohort = {m: _summarize([r for r in records[m] if not r["warm"]]) for m in methods}
    rmse_by_role = [cf.evaluate_rating_rmse(r) for r in ["top", "jng", "mid", "bot", "sup"]]

    # Save tidy comparison CSV
    csv_rows = [{"method": m, **overall[m]} for m in methods]
    comp_df = pd.DataFrame(csv_rows)
    comp_df.to_csv(OUT_DIR / "ch6_cf_comparison.csv", index=False)

    report = {
        "protocol": "chronological_validation_holdout_same_as_evaluate_content_based",
        "data_fingerprint": fingerprint(draft),
        "historical_cutoff_exclusive": cutoff.isoformat(),
        "heldout_games": int(heldout.gameid.nunique()),
        "total_queries": int(len(queries)),
        "warm_user_rate": round(float(np.mean([r["warm"] for r in records["content_based"]])), 4),
        "overall": overall,
        "warm_user_cohort": warm_cohort,
        "cold_start_user_cohort": cold_cohort,
        "utility_matrix_rmse_by_role": rmse_by_role,
        "limitations": [
            "Implicit pick count log(1+picks) is used as utility matrix entry rather than explicit user ratings.",
            "Validation holdout matches evaluate_content_based.py (299 games / 2,990 queries), not a live draft order replay.",
            "Cold-start players without historical games receive empty CF predictions; Hybrid falls back to Content-Based/popularity.",
        ],
    }
    (OUT_DIR / "ch6_cf_evaluation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== CHAPTER 6 RECOMMENDER COMPARISON (2,990 CHRONOLOGICAL VALIDATION QUERIES) ===")
    print(comp_df[["method", "recall_at_5", "recall_at_10", "precision_at_10", "mrr_at_10", "macro_recall_at_10"]].to_string(index=False))
    print("\n=== UTILITY MATRIX MASKED RMSE (log1p picks) BY ROLE ===")
    for row in rmse_by_role:
        print(f"  {row['role']:3s} | masked={row['masked_entries']:3d} | Base RMSE={row['global_mean_baseline']['rmse']} | UU-CF RMSE={row['user_user_cf']['rmse']} (cov={row['user_user_cf']['coverage']}) | II-CF RMSE={row['item_item_cf']['rmse']} (cov={row['item_item_cf']['coverage']})")
    return report


if __name__ == "__main__":
    evaluate()
