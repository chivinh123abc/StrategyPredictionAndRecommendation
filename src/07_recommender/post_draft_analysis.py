"""Post-draft analysis after all 20 Ban/Pick turns are locked.

Combines three strictly transparent, data-driven layers without altering Ban/Pick ranking:
1. Reference win probability from the saved minute-0 model (models/draft_model.pkl),
   explicitly labelled with its held-out test accuracy (55.17%) and ROC-AUC (0.5628).
2. Team tempo & gameplan (early snowball vs late scaling vs balanced) computed strictly
   from historical Pro games before snapshot.cutoff (GD15, <30m WR vs >=35m WR).
3. Unsupervised K-Means team composition cluster (Data Dragon base stats) and 5-lane summary.
"""

from __future__ import annotations

import json
import pickle
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[2]
ML_DIR = ROOT / "src" / "06_machine_learning"
SRC_DIR = ROOT / "src"
for _p in (str(ML_DIR), str(SRC_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from champion_profiles import BASE_STATS, team_profile  # noqa: E402

POST_DRAFT_VERSION = "post_draft_analysis_v1"
ROLES = ("top", "jng", "mid", "bot", "sup")
ROLE_LABELS = {
    "top": "Đường trên",
    "jng": "Đi rừng",
    "mid": "Đường giữa",
    "bot": "Đường dưới",
    "sup": "Hỗ trợ",
}

EARLY_MAX_SECONDS = 30 * 60   # < 30 phút
LATE_MIN_SECONDS = 35 * 60    # >= 35 phút
TEMPO_PRIOR_GAMES = 10.0

CLUSTER_LABELS = {
    0: "Đội hình cận chiến dày máu · Chống chịu & Mở giao tranh",
    1: "Đội hình cân bằng tầm đánh & Cơ động",
    2: "Đội hình tầm đánh xa · Cấu rỉa & Xả sát thương từ xa",
    3: "Đội hình đấu sĩ tầm trung · Giao tranh tuyến trước",
}

MODEL_PATH = ROOT / "models" / "draft_model.pkl"
CLUSTERS_PATH = ROOT / "reports" / "champion_scope" / "clusters.json"


@lru_cache(maxsize=1)
def _load_draft_model_bundle() -> dict[str, Any] | None:
    if not MODEL_PATH.exists():
        return None
    try:
        with MODEL_PATH.open("rb") as fh:
            bundle = pickle.load(fh)
        if not (isinstance(bundle, dict) and "model" in bundle and "feature_engineering" in bundle):
            return None
        # Force CPU inference for thread-safe FastAPI/web execution (avoids CUDA context issues across threads)
        model = bundle["model"]
        if hasattr(model, "set_params"):
            try:
                model.set_params(device="cpu")
            except Exception:
                pass
        if hasattr(model, "get_booster"):
            try:
                model.get_booster().set_param({"device": "cpu"})
            except Exception:
                pass
        return bundle
    except Exception:
        return None


@lru_cache(maxsize=1)
def _load_clusters_config() -> dict[str, Any] | None:
    if not CLUSTERS_PATH.exists():
        return None
    try:
        return json.loads(CLUSTERS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def predict_reference_win_probability(
    blue_picks: dict[str, str],
    red_picks: dict[str, str],
    region: str = "ALL",
) -> dict[str, Any] | None:
    """Run calibrated inference from models/draft_model.pkl for a complete 5v5 draft."""
    bundle = _load_draft_model_bundle()
    if bundle is None:
        return None
    if not all(blue_picks.get(r) and red_picks.get(r) for r in ROLES):
        return None

    row = {"league": region or "ALL"}
    for role in ROLES:
        row[f"blue_{role}"] = blue_picks[role]
        row[f"red_{role}"] = red_picks[role]
    df = pd.DataFrame([row])

    fe = bundle["feature_engineering"]
    model = bundle["model"]
    X = fe.transform(df)
    raw_blue = float(model.predict_proba(X)[0, 1])

    cal = bundle.get("calibration") or {}
    alpha = float(cal.get("alpha", 1.0))
    prior = float(cal.get("prior", 0.5))
    blue_prob = float(alpha * raw_blue + (1.0 - alpha) * prior)

    eval_meta = bundle.get("evaluation") or {}
    test_meta = eval_meta.get("test") or {}
    test_acc = float(test_meta.get("accuracy", 0.5517))
    test_auc = float(test_meta.get("roc_auc", 0.5628))

    return {
        "blue": round(blue_prob, 4),
        "red": round(1.0 - blue_prob, 4),
        "raw_blue": round(raw_blue, 4),
        "model_name": str(bundle.get("model_name", "Draft Model (Phút 0)")),
        "test_accuracy": round(test_acc, 4),
        "test_roc_auc": round(test_auc, 4),
        "notice": (
            f"Ước lượng tham khảo từ mô hình Học máy phút 0 "
            f"(độ chính xác kiểm thử {test_acc:.2%}, ROC-AUC {test_auc:.4f}). "
            f"Diễn biến kinh tế và giao tranh trong trận mới quyết định phần lớn kết quả."
        ),
    }


def classify_team_cluster(picks: dict[str, str]) -> dict[str, Any] | None:
    """Assign a 5-champion team to the nearest K-Means centroid on Data Dragon base stats."""
    cfg = _load_clusters_config()
    if cfg is None or not all(picks.get(r) for r in ROLES):
        return None
    profile = team_profile([picks[r] for r in ROLES])
    if profile.get("error"):
        return None

    centers = np.array(cfg.get("centers") or [], dtype=float)
    if centers.size == 0:
        return None
    vec = np.array([float(profile["mean_base_stats"][k]) for k in BASE_STATS], dtype=float)
    # Standardize across centroid spread so attackrange (~300-400) does not dominate armor (~27-32)
    scale = np.std(centers, axis=0)
    scale = np.where(scale > 1e-6, scale, 1.0)
    dists = np.linalg.norm((centers - vec) / scale, axis=1)
    cid = int(np.argmin(dists))
    return {
        "id": cid,
        "label": CLUSTER_LABELS.get(cid, f"Cụm cấu trúc #{cid + 1}"),
        "catalog_version": profile.get("catalog_version"),
        "mean_base_stats": {k: round(float(v), 1) for k, v in profile["mean_base_stats"].items()},
    }


def _champion_tempo_table(players_df: pd.DataFrame, cutoff: Any) -> dict[tuple[str, str], dict[str, Any]]:
    """Aggregate per-(role, champion) early/late WR and GD15 strictly before cutoff."""
    df = players_df
    if "date" in df.columns and cutoff is not None:
        df = df[pd.to_datetime(df["date"], utc=True) < pd.Timestamp(cutoff)]
    if df.empty:
        return {}

    cols = [c for c in ("position", "champion", "result", "gamelength", "golddiffat15") if c in df.columns]
    work = df[cols].copy()
    work = work[work["position"].isin(ROLES) & work["champion"].notna()]
    if work.empty:
        return {}

    work["result_num"] = pd.to_numeric(work.get("result"), errors="coerce")
    work["gl_sec"] = pd.to_numeric(work.get("gamelength"), errors="coerce")
    work["gd15"] = pd.to_numeric(work.get("golddiffat15"), errors="coerce") if "golddiffat15" in work.columns else np.nan

    stats: dict[tuple[str, str], dict[str, Any]] = {}
    for (role, champ), grp in work.groupby(["position", "champion"], sort=False):
        valid_res = grp[grp["result_num"].notna()]
        games = int(len(valid_res))
        early_grp = valid_res[valid_res["gl_sec"].notna() & (valid_res["gl_sec"] < EARLY_MAX_SECONDS)]
        late_grp = valid_res[valid_res["gl_sec"].notna() & (valid_res["gl_sec"] >= LATE_MIN_SECONDS)]
        gd_valid = grp["gd15"].dropna()
        gl_valid = grp["gl_sec"].dropna()

        early_n = int(len(early_grp))
        early_w = int(early_grp["result_num"].sum()) if early_n else 0
        late_n = int(len(late_grp))
        late_w = int(late_grp["result_num"].sum()) if late_n else 0

        stats[(str(role), str(champ))] = {
            "games": games,
            "wins": int(valid_res["result_num"].sum()) if games else 0,
            "early_games": early_n,
            "early_wins": early_w,
            "early_wr_smooth": float((early_w + TEMPO_PRIOR_GAMES * 0.5) / (early_n + TEMPO_PRIOR_GAMES)),
            "late_games": late_n,
            "late_wins": late_w,
            "late_wr_smooth": float((late_w + TEMPO_PRIOR_GAMES * 0.5) / (late_n + TEMPO_PRIOR_GAMES)),
            "gd15_games": int(len(gd_valid)),
            "gd15_mean": float(gd_valid.mean()) if len(gd_valid) else None,
            "avg_duration_min": float(gl_valid.mean() / 60.0) if len(gl_valid) else None,
        }
    return stats


def _summarize_side_tempo(
    side: str,
    team_name: str,
    picks: dict[str, str],
    tempo_table: dict[tuple[str, str], dict[str, Any]],
) -> dict[str, Any]:
    champ_rows = []
    gd15_vals = []
    gd15_n_total = 0
    early_wrs = []
    late_wrs = []
    early_n_total = 0
    late_n_total = 0
    dur_vals = []

    for role in ROLES:
        champ = picks[role]
        st = tempo_table.get((role, champ)) or {}
        g = int(st.get("games", 0))
        e_n = int(st.get("early_games", 0))
        l_n = int(st.get("late_games", 0))
        e_wr = float(st.get("early_wr_smooth", 0.5))
        l_wr = float(st.get("late_wr_smooth", 0.5))
        gd_mean = st.get("gd15_mean")
        gd_n = int(st.get("gd15_games", 0))
        dur = st.get("avg_duration_min")

        early_wrs.append(e_wr)
        late_wrs.append(l_wr)
        early_n_total += e_n
        late_n_total += l_n
        if gd_mean is not None and gd_n > 0:
            gd15_vals.append(float(gd_mean))
            gd15_n_total += gd_n
        if dur is not None:
            dur_vals.append(float(dur))

        champ_rows.append({
            "role": role,
            "role_label": ROLE_LABELS[role],
            "champion": champ,
            "games": g,
            "early_games": e_n,
            "early_wr": round(e_wr, 4),
            "late_games": l_n,
            "late_wr": round(l_wr, 4),
            "gd15_mean": round(float(gd_mean), 0) if gd_mean is not None else None,
            "gd15_games": gd_n,
        })

    team_gd15 = float(sum(gd15_vals)) if gd15_vals else None
    early_wr = float(np.mean(early_wrs)) if early_wrs else 0.5
    late_wr = float(np.mean(late_wrs)) if late_wrs else 0.5
    tempo_delta = early_wr - late_wr
    avg_dur = float(np.mean(dur_vals)) if dur_vals else None

    if (team_gd15 is not None and team_gd15 >= 150.0 and early_wr >= late_wr) or (
        tempo_delta >= 0.025 and early_wr >= 0.50
    ):
        profile = "early_snowball"
        label = "Thiên hướng Đánh sớm / Snowball"
        recommendation = (
            "Ưu tiên tạo áp lực trong 15 phút đầu, chủ động tranh chấp Sâu Hư Không / Rồng sớm "
            "và tận dụng lợi thế đi đường để lăn cầu tuyết kết thúc ván sớm."
        )
    elif late_wr > early_wr and (
        (team_gd15 is not None and team_gd15 <= -100.0) or (late_wr - early_wr >= 0.025)
    ):
        profile = "late_scaling"
        label = "Thiên hướng Kéo dài / Câu Late"
        recommendation = (
            "Ưu tiên đi đường an toàn, hạn chế giao tranh mạo hiểm trước phút 15, giữ tài nguyên cho chủ lực "
            "và hướng tới các pha giao tranh tổng về cuối trận (từ phút 35 trở đi)."
        )
    elif team_gd15 is not None and team_gd15 <= -150.0:
        profile = "midgame_cautious"
        label = "Thận trọng đầu trận · Đánh giữa trận"
        recommendation = (
            "Chỉ số đi đường 15 phút đầu bất lợi trong khi tỷ lệ thắng cuối trận không vượt trội; "
            "cần giữ ổn định giai đoạn đầu và tìm giao tranh mục tiêu giữa trận quanh các cánh có lợi thế."
        )
    else:
        profile = "balanced"
        label = "Thiên hướng Cân bằng / Linh hoạt"
        recommendation = (
            "Đội hình cân bằng giữa đầu và cuối trận; nên đánh xoay quanh cánh đang có kèo đối đầu thuận lợi "
            "và kiểm soát mục tiêu lớn theo từng nhịp trận đấu."
        )

    return {
        "side": side,
        "team_name": team_name,
        "profile": profile,
        "label": label,
        "team_gd15_mean": round(team_gd15, 0) if team_gd15 is not None else None,
        "gd15_champions_covered": len(gd15_vals),
        "gd15_sample_total": gd15_n_total,
        "early_wr": round(early_wr, 4),
        "early_games": early_n_total,
        "late_wr": round(late_wr, 4),
        "late_games": late_n_total,
        "tempo_delta": round(tempo_delta, 4),
        "avg_duration_min": round(avg_dur, 1) if avg_dur is not None else None,
        "recommendation": recommendation,
        "champions": champ_rows,
    }


def _full_pro_h2h_stats(players_df: pd.DataFrame, cutoff: Any, role: str, blue_ch: str, red_ch: str) -> dict[str, Any]:
    """Query full historical Pro SQLite matchups strictly before cutoff for a 1v1 lane pair."""
    df = players_df
    if "date" in df.columns and cutoff is not None:
        df = df[pd.to_datetime(df["date"], utc=True) < pd.Timestamp(cutoff)]
    sub = df[(df["position"] == role) & (df["champion"].isin([blue_ch, red_ch]))]
    if sub.empty:
        return {"games": 0, "wins": 0, "wr": None, "gd15": None}
    b = sub[sub["champion"] == blue_ch][["gameid", "side", "result", "golddiffat15"]]
    r = sub[sub["champion"] == red_ch][["gameid", "side"]]
    m = b.merge(r, on="gameid", suffixes=("_b", "_r"))
    m = m[m["side_b"] != m["side_r"]].drop_duplicates("gameid")
    if m.empty:
        return {"games": 0, "wins": 0, "wr": None, "gd15": None}
    res = pd.to_numeric(m["result"], errors="coerce").dropna()
    gd = pd.to_numeric(m["golddiffat15"], errors="coerce").dropna()
    games = int(len(res))
    wins = int(res.sum()) if games else 0
    return {
        "games": games,
        "wins": wins,
        "wr": round(wins / games, 4) if games else None,
        "gd15": round(float(gd.mean()), 0) if len(gd) else None,
    }


def _summarize_lanes(
    blue_picks: dict[str, str],
    red_picks: dict[str, str],
    snapshot: Any,
    matchup_explanations: Any,
    min_games: int,
    tempo_table: dict[tuple[str, str], dict[str, Any]],
    players_df: pd.DataFrame,
) -> list[dict[str, Any]]:
    lanes = []
    for role in ROLES:
        b_ch = blue_picks[role]
        r_ch = red_picks[role]
        pro_ev = snapshot.enemy_evidence(role, b_ch, role, r_ch)
        pro_games = int(pro_ev.get("games", 0))
        pro_wins = int(pro_ev.get("wins", 0))
        pro_wr = pro_ev.get("winrate")
        pro_gd15 = None
        rank_games = 0
        rank_wins = 0
        rank_wr = None
        rank_gd15 = None

        if matchup_explanations is not None:
            try:
                comp = matchup_explanations.explain(role, b_ch, {role: {r_ch: 1.0}}, snapshot, min_games)
                if comp:
                    c0 = comp[0]
                    pro_s = c0.get("pro") or {}
                    rank_s = c0.get("rank") or {}
                    if pro_s.get("gold_diff_15_mean") is not None:
                        pro_gd15 = round(float(pro_s["gold_diff_15_mean"]), 0)
                    rank_games = int(rank_s.get("games") or 0)
                    rank_wins = int(rank_s.get("wins") or 0)
                    rank_wr = rank_s.get("winrate")
                    if rank_s.get("gold_diff_15_mean") is not None:
                        rank_gd15 = round(float(rank_s["gold_diff_15_mean"]), 0)
            except Exception:
                pass

        pro_all = _full_pro_h2h_stats(players_df, getattr(snapshot, "cutoff", None), role, b_ch, r_ch)

        advantage = "even"
        if pro_games >= min_games and pro_wr is not None:
            if pro_wr >= 0.55:
                advantage = "blue"
            elif pro_wr <= 0.45:
                advantage = "red"
        elif pro_all["games"] >= min_games and pro_all["wr"] is not None:
            if pro_all["wr"] >= 0.55:
                advantage = "blue"
            elif pro_all["wr"] <= 0.45:
                advantage = "red"
        elif rank_games >= min_games and rank_wr is not None:
            if rank_wr >= 0.54:
                advantage = "blue"
            elif rank_wr <= 0.46:
                advantage = "red"

        # Per-lane individual early (GD15 / <30m WR) vs late (>=35m WR) comparison
        b_st = tempo_table.get((role, b_ch)) or {}
        r_st = tempo_table.get((role, r_ch)) or {}
        b_gd = b_st.get("gd15_mean")
        r_gd = r_st.get("gd15_mean")
        b_early = float(b_st.get("early_wr_smooth", 0.5))
        r_early = float(r_st.get("early_wr_smooth", 0.5))
        b_late = float(b_st.get("late_wr_smooth", 0.5))
        r_late = float(r_st.get("late_wr_smooth", 0.5))
        b_g = int(b_st.get("games", 0))
        r_g = int(r_st.get("games", 0))

        early_edge = "even"
        early_note = "Cân bằng đầu trận"
        if b_gd is not None and r_gd is not None and b_g >= min_games and r_g >= min_games:
            gd_gap = float(b_gd) - float(r_gd)
            if gd_gap >= 120:
                early_edge = "blue"
                early_note = f"{b_ch} nhỉnh đầu trận ({b_gd:+.0f}g vs {r_gd:+.0f}g)"
            elif gd_gap <= -120:
                early_edge = "red"
                early_note = f"{r_ch} nhỉnh đầu trận ({r_gd:+.0f}g vs {b_gd:+.0f}g)"
            else:
                early_note = f"Cân bằng 15p ({b_gd:+.0f}g vs {r_gd:+.0f}g)"
        elif b_g < min_games or r_g < min_games:
            early_note = "Chưa đủ mẫu 15p"

        late_edge = "even"
        late_note = "Cuối trận ngang nhau"
        if b_g >= min_games and r_g >= min_games:
            late_gap = b_late - r_late
            if late_gap >= 0.03:
                late_edge = "blue"
                late_note = f"{b_ch} mạnh cuối trận hơn ({b_late:.1%} vs {r_late:.1%})"
            elif late_gap <= -0.03:
                late_edge = "red"
                late_note = f"{r_ch} mạnh cuối trận hơn ({r_late:.1%} vs {b_late:.1%})"
            else:
                late_note = f"Cuối trận cân bằng ({b_late:.1%} vs {r_late:.1%})"
        else:
            late_note = "Chưa đủ mẫu cuối trận"

        lanes.append({
            "role": role,
            "role_label": ROLE_LABELS[role],
            "blue_champion": b_ch,
            "red_champion": r_ch,
            "pro_games": pro_games,
            "pro_blue_wins": pro_wins,
            "pro_blue_wr": round(float(pro_wr), 4) if pro_wr is not None else None,
            "pro_gd15_blue": pro_gd15,
            "pro_all_games": pro_all["games"],
            "pro_all_blue_wins": pro_all["wins"],
            "pro_all_blue_wr": pro_all["wr"],
            "pro_all_gd15_blue": pro_all["gd15"],
            "rank_games": rank_games,
            "rank_blue_wins": rank_wins,
            "rank_blue_wr": round(float(rank_wr), 4) if rank_wr is not None else None,
            "rank_gd15_blue": rank_gd15,
            "advantage_side": advantage,
            "sample_status": (
                "sufficient_pro" if pro_games >= min_games
                else "historical_pro" if pro_all["games"] >= min_games
                else "rank_reference" if rank_games >= min_games
                else "insufficient"
            ),
            "lane_tempo": {
                "blue_games": b_g,
                "red_games": r_g,
                "blue_gd15": round(float(b_gd), 0) if b_gd is not None else None,
                "red_gd15": round(float(r_gd), 0) if r_gd is not None else None,
                "blue_early_wr": round(b_early, 4),
                "red_early_wr": round(r_early, 4),
                "blue_late_wr": round(b_late, 4),
                "red_late_wr": round(r_late, 4),
                "early_edge": early_edge,
                "early_note": early_note,
                "late_edge": late_edge,
                "late_note": late_note,
            },
        })
    return lanes


_FIT_LR_CACHE: dict[tuple[str, int], dict[str, Any]] = {}
WARMUP_GAMES = 200


def _fit_expanding_logistic(players_df: pd.DataFrame, cutoff: Any, min_games: int = 5) -> dict[str, Any] | None:
    """Fit an L2 LogisticRegression on strictly chronological expanding features (< cutoff).

    All weights (Blue-side intercept, 5-lane matchup, 10-champion WR, duo synergy) are
    learned directly from historical Pro match outcomes without hand-tuned weights or clamps.
    """
    cache_key = (str(cutoff), int(len(players_df)))
    if cache_key in _FIT_LR_CACHE:
        return _FIT_LR_CACHE[cache_key]

    df = players_df
    if "date" in df.columns and cutoff is not None:
        df = df[pd.to_datetime(df["date"], utc=True) < pd.Timestamp(cutoff)]
    sub = df[df["position"].isin(ROLES) & df["champion"].notna() & df["result"].notna()][
        ["gameid", "date", "side", "position", "champion", "result"]
    ].copy()
    if sub.empty:
        return None
    sub["dt"] = pd.to_datetime(sub["date"], utc=True)
    sub["side_l"] = sub["side"].astype(str).str.lower()
    sub["res"] = pd.to_numeric(sub["result"], errors="coerce")
    sub = sub[sub["side_l"].isin(("blue", "red")) & sub["res"].notna()]

    # Fast vectorized pivot into one row per complete 10-champion game
    sub["slot"] = sub["side_l"] + "_" + sub["position"]
    piv = sub.pivot_table(index="gameid", columns="slot", values="champion", aggfunc="first")
    req_cols = [f"{s}_{r}" for s in ("blue", "red") for r in ROLES]
    if not set(req_cols).issubset(piv.columns):
        return None
    piv = piv[req_cols].dropna()
    meta = (
        sub[sub["side_l"] == "blue"]
        .drop_duplicates("gameid")
        .set_index("gameid")[["dt", "res"]]
    )
    games_df = piv.join(meta, how="inner").sort_values("dt")
    if len(games_df) <= WARMUP_GAMES + 20:
        return None

    prior_g = TEMPO_PRIOR_GAMES
    champ_stats: dict[tuple[str, str], list[int]] = {}
    lane_stats: dict[tuple[str, str, str], list[int]] = {}
    pair_stats: dict[tuple[str, str, str, str], list[int]] = {}

    X_rows: list[list[float]] = []
    y_rows: list[int] = []
    fit_dates: list[pd.Timestamp] = []

    for idx, row in enumerate(games_df.itertuples(index=False)):
        bp = {r: getattr(row, f"blue_{r}") for r in ROLES}
        rp = {r: getattr(row, f"red_{r}") for r in ROLES}
        blue_win = int(row.res)

        if idx >= WARMUP_GAMES:
            b_wrs, r_wrs, l_diffs = [], [], []
            for role in ROLES:
                bw, bn = champ_stats.get((role, bp[role]), (0, 0))
                rw, rn = champ_stats.get((role, rp[role]), (0, 0))
                b_wrs.append((bw + prior_g * 0.5) / (bn + prior_g))
                r_wrs.append((rw + prior_g * 0.5) / (rn + prior_g))
                lw, ln = lane_stats.get((role, bp[role], rp[role]), (0, 0))
                l_diffs.append(((lw / ln) - 0.5) * (ln / (ln + prior_g)) if ln >= min_games else 0.0)
            syn_diffs = []
            for r1, r2 in (("mid", "jng"), ("bot", "sup")):
                bw, bn = pair_stats.get((r1, bp[r1], r2, bp[r2]), (0, 0))
                rw, rn = pair_stats.get((r1, rp[r1], r2, rp[r2]), (0, 0))
                bs = ((bw / bn) - 0.5) * (bn / (bn + prior_g)) if bn >= min_games else 0.0
                rs = ((rw / rn) - 0.5) * (rn / (rn + prior_g)) if rn >= min_games else 0.0
                syn_diffs.append(bs - rs)
            X_rows.append([float(np.mean(l_diffs)), float(np.mean(b_wrs) - np.mean(r_wrs)), float(np.mean(syn_diffs))])
            y_rows.append(blue_win)
            fit_dates.append(row.dt)

        # Update expanding counters strictly AFTER extracting features
        for role in ROLES:
            for side_win, ch in ((blue_win, bp[role]), (1 - blue_win, rp[role])):
                st = champ_stats.get((role, ch))
                if st is None:
                    champ_stats[(role, ch)] = [side_win, 1]
                else:
                    st[0] += side_win
                    st[1] += 1
            for side_win, c1, c2 in ((blue_win, bp[role], rp[role]), (1 - blue_win, rp[role], bp[role])):
                st = lane_stats.get((role, c1, c2))
                if st is None:
                    lane_stats[(role, c1, c2)] = [side_win, 1]
                else:
                    st[0] += side_win
                    st[1] += 1
        for r1, r2 in (("mid", "jng"), ("bot", "sup")):
            for side_win, p in ((blue_win, bp), (1 - blue_win, rp)):
                k = (r1, p[r1], r2, p[r2])
                st = pair_stats.get(k)
                if st is None:
                    pair_stats[k] = [side_win, 1]
                else:
                    st[0] += side_win
                    st[1] += 1

    X = np.array(X_rows, dtype=float)
    y = np.array(y_rows, dtype=int)
    if len(np.unique(y)) < 2:
        return None
    cutoff_ts = pd.Timestamp(cutoff) if cutoff is not None else fit_dates[-1]
    ages_days = np.array([(cutoff_ts - d).total_seconds() / 86400.0 for d in fit_dates], dtype=float)
    sample_weights = np.power(0.5, np.maximum(ages_days, 0.0) / 180.0)

    clf = LogisticRegression(C=1.0, solver="lbfgs")
    clf.fit(X, y, sample_weight=sample_weights)
    fitted = {
        "model": clf,
        "trained_games": int(len(y)),
        "intercept": round(float(clf.intercept_[0]), 4),
        "coef": {
            "lane_matchup": round(float(clf.coef_[0][0]), 4),
            "champion_wr": round(float(clf.coef_[0][1]), 4),
            "duo_synergy": round(float(clf.coef_[0][2]), 4),
        },
        "lane_stats": lane_stats,
    }
    if len(_FIT_LR_CACHE) >= 8:
        _FIT_LR_CACHE.clear()
    _FIT_LR_CACHE[cache_key] = fitted
    return fitted


def _current_snapshot_win_estimate(
    blue_picks: dict[str, str],
    red_picks: dict[str, str],
    snapshot: Any,
    lanes: list[dict[str, Any]],
    min_games: int,
    players_df: pd.DataFrame,
) -> dict[str, Any]:
    """Predict calibrated Blue/Red win probability using data-fitted Logistic Regression.

    Features are extracted on the active Ban/Pick window (60/120/180 days, date < cutoff),
    and scored by an L2 LogisticRegression fitted on chronological historical Pro games
    before cutoff without hand-picked weights or manual probability clamping.
    """
    prior_g = TEMPO_PRIOR_GAMES
    window_games = int(snapshot.metadata().get("history_games", 0))
    lookback = int(snapshot.metadata().get("lookback_days", 60))

    fitted = _fit_expanding_logistic(players_df, getattr(snapshot, "cutoff", None), min_games=min_games)

    # 1. Active-window 5-champion recent WR differential
    p_df = getattr(snapshot, "players", None)
    champ_wr_map: dict[tuple[str, str], tuple[int, int]] = {}
    if p_df is not None and not p_df.empty:
        sub = p_df[["position", "champion", "result"]].copy()
        sub["res"] = pd.to_numeric(sub["result"], errors="coerce")
        sub = sub[sub["position"].isin(ROLES) & sub["res"].notna()]
        for (r, c), grp in sub.groupby(["position", "champion"], sort=False):
            champ_wr_map[(str(r), str(c))] = (int(grp["res"].sum()), int(len(grp)))

    b_wrs, r_wrs = [], []
    for role in ROLES:
        bw, bn = champ_wr_map.get((role, blue_picks[role]), (0, 0))
        rw, rn = champ_wr_map.get((role, red_picks[role]), (0, 0))
        b_wrs.append((bw + prior_g * 0.5) / (bn + prior_g))
        r_wrs.append((rw + prior_g * 0.5) / (rn + prior_g))
    champ_wr_diff = float(np.mean(b_wrs) - np.mean(r_wrs))

    # 2. 5-lane 1v1 matchup differential (active window primary; full historical Pro if < min_games)
    lane_diffs = []
    for lane in lanes:
        g_win = int(lane.get("pro_games") or 0)
        wr_win = lane.get("pro_blue_wr")
        g_all = int(lane.get("pro_all_games") or 0)
        wr_all = lane.get("pro_all_blue_wr")
        if g_win >= min_games and wr_win is not None:
            lane_diffs.append((float(wr_win) - 0.5) * (g_win / (g_win + prior_g)))
        elif g_all >= min_games and wr_all is not None:
            lane_diffs.append((float(wr_all) - 0.5) * (g_all / (g_all + prior_g)))
        else:
            lane_diffs.append(0.0)
    lane_adv = float(np.mean(lane_diffs))

    # 3. Key duo synergy WR differential (mid-jng & bot-sup, n >= min_games)
    syn_diffs = []
    for r1, r2 in (("mid", "jng"), ("bot", "sup")):
        b_ev = snapshot.pair_evidence(r1, blue_picks[r1], r2, blue_picks[r2], min_games)
        r_ev = snapshot.pair_evidence(r1, red_picks[r1], r2, red_picks[r2], min_games)
        b_s = (
            ((float(b_ev["winrate"]) - 0.5) * (b_ev["games"] / (b_ev["games"] + prior_g)))
            if b_ev.get("games", 0) >= min_games and b_ev.get("winrate") is not None
            else 0.0
        )
        r_s = (
            ((float(r_ev["winrate"]) - 0.5) * (r_ev["games"] / (r_ev["games"] + prior_g)))
            if r_ev.get("games", 0) >= min_games and r_ev.get("winrate") is not None
            else 0.0
        )
        syn_diffs.append(b_s - r_s)
    synergy_diff = float(np.mean(syn_diffs))

    if fitted is not None:
        feat = np.array([[lane_adv, champ_wr_diff, synergy_diff]], dtype=float)
        blue_prob = float(fitted["model"].predict_proba(feat)[0, 1])
        trained_n = fitted["trained_games"]
        coef_info = fitted["coef"]
        source_text = f"Logistic Regression ({trained_n:,} ván Pro) · cửa sổ {lookback} ngày ({window_games} ván)".replace(",", ".")
    else:
        blue_prob = 0.5
        trained_n = 0
        coef_info = {}
        source_text = f"Chưa đủ lịch sử huấn luyện · cửa sổ {lookback} ngày"

    return {
        "blue": round(blue_prob, 4),
        "red": round(1.0 - blue_prob, 4),
        "source": source_text,
        "trained_games": trained_n,
        "learned_coefficients": coef_info,
        "components": {
            "lane_matchup_diff": round(lane_adv, 4),
            "champion_wr_diff": round(champ_wr_diff, 4),
            "synergy_diff": round(synergy_diff, 4),
        },
        "notice": (
            f"Dự báo bằng Hồi quy Logistic học trực tiếp trên {trained_n:,} ván Pro trước mốc phiên "
            f"(trích đặc trưng từ cửa sổ {lookback} ngày gần nhất, trọng số học từ dữ liệu). "
            f"Chỉ dùng tham khảo trước trận."
        ).replace(",", "."),
    }


_POST_DRAFT_CACHE: dict[tuple[Any, ...], dict[str, Any]] = {}


def analyze_completed_draft(
    state: Any,
    advisor: Any,
    snapshot: Any,
    names: dict[str, str],
    region: str = "ALL",
) -> dict[str, Any] | None:
    """Build complete post-draft analysis once all 10 picks are locked."""
    if not getattr(state, "complete", False):
        return None
    blue_picks = dict(state.picks.get("blue") or {})
    red_picks = dict(state.picks.get("red") or {})
    if not all(blue_picks.get(r) and red_picks.get(r) for r in ROLES):
        return None

    cache_key = (
        id(advisor),
        id(snapshot),
        str(getattr(snapshot, "cutoff", "")),
        int(getattr(snapshot, "lookback_days", 60) or 60),
        str(region),
        str(names.get("blue", "Blue")),
        str(names.get("red", "Red")),
        tuple((r, blue_picks[r]) for r in ROLES),
        tuple((r, red_picks[r]) for r in ROLES),
    )
    cached = _POST_DRAFT_CACHE.get(cache_key)
    if cached is not None:
        return json.loads(json.dumps(cached))

    ml_ref = predict_reference_win_probability(blue_picks, red_picks, region=region)
    tempo_table = _champion_tempo_table(advisor.history.players, getattr(snapshot, "cutoff", None))

    blue_tempo = _summarize_side_tempo("blue", names.get("blue", "Blue"), blue_picks, tempo_table)
    red_tempo = _summarize_side_tempo("red", names.get("red", "Red"), red_picks, tempo_table)

    # Normalize head-to-head early/late shares so Blue + Red ALWAYS sum to 100.0%
    early_sum = max(blue_tempo["early_wr"] + red_tempo["early_wr"], 1e-6)
    late_sum = max(blue_tempo["late_wr"] + red_tempo["late_wr"], 1e-6)
    blue_early_share = round(blue_tempo["early_wr"] / early_sum, 4)
    red_early_share = round(1.0 - blue_early_share, 4)
    blue_late_share = round(blue_tempo["late_wr"] / late_sum, 4)
    red_late_share = round(1.0 - blue_late_share, 4)
    blue_tempo["early_share"] = blue_early_share
    red_tempo["early_share"] = red_early_share
    blue_tempo["late_share"] = blue_late_share
    red_tempo["late_share"] = red_late_share

    blue_cluster = classify_team_cluster(blue_picks)
    red_cluster = classify_team_cluster(red_picks)

    min_games = int(getattr(getattr(advisor, "policy", None), "min_games", 5))
    lanes = _summarize_lanes(
        blue_picks,
        red_picks,
        snapshot,
        getattr(advisor, "matchup_explanations", None),
        min_games,
        tempo_table,
        advisor.history.players,
    )

    win_prob = _current_snapshot_win_estimate(blue_picks, red_picks, snapshot, lanes, min_games, advisor.history.players)
    win_prob["ml_reference"] = ml_ref

    # Head-to-head tempo narrative comparing Blue vs Red directly from observed stats
    b_name = names.get("blue", "Đội Xanh")
    r_name = names.get("red", "Đội Đỏ")
    b_gd = blue_tempo["team_gd15_mean"]
    r_gd = red_tempo["team_gd15_mean"]
    b_late = blue_tempo["late_wr"]
    r_late = red_tempo["late_wr"]

    notes = []
    if b_gd is not None and r_gd is not None:
        diff_gd = b_gd - r_gd
        if diff_gd >= 150:
            notes.append(
                f"{b_name} đi đường 15 phút đầu tốt hơn ({b_gd:+.0f}g so với {r_gd:+.0f}g), "
                f"nên chủ động ép nhịp sớm để lăn cầu tuyết."
            )
        elif diff_gd <= -150:
            notes.append(
                f"{r_name} đi đường 15 phút đầu tốt hơn ({r_gd:+.0f}g so với {b_gd:+.0f}g), "
                f"nên chủ động ép nhịp sớm để lăn cầu tuyết."
            )
        else:
            notes.append(
                f"Chỉ số đi đường 15 phút đầu của hai đội khá cân bằng ({b_name} {b_gd:+.0f}g vs {r_name} {r_gd:+.0f}g)."
            )

    if blue_late_share - red_late_share >= 0.018:
        notes.append(
            f"Ở mốc trận dài (≥35 phút), đội hình {b_name} chiếm ưu thế hơn "
            f"({blue_late_share:.1%} so với {red_late_share:.1%}), thuận lợi nếu kéo dài ván đấu."
        )
    elif red_late_share - blue_late_share >= 0.018:
        notes.append(
            f"Ở mốc trận dài (≥35 phút), đội hình {r_name} chiếm ưu thế hơn "
            f"({red_late_share:.1%} so với {blue_late_share:.1%}), thuận lợi nếu kéo dài ván đấu."
        )
    else:
        notes.append(
            f"Thế trận cuối trận (≥35 phút) khá cân bằng ({b_name} {blue_late_share:.1%} vs {r_name} {red_late_share:.1%})."
        )

    blue_key = [l["role_label"] for l in lanes if l["advantage_side"] == "blue"]
    red_key = [l["role_label"] for l in lanes if l["advantage_side"] == "red"]
    if blue_key or red_key:
        parts = []
        if blue_key:
            parts.append(f"{b_name} có điểm tựa kèo 1v1 ở {', '.join(blue_key)}")
        if red_key:
            parts.append(f"{r_name} có điểm tựa kèo 1v1 ở {', '.join(red_key)}")
        notes.append("; ".join(parts) + ".")

    early_b = [f"{l['role_label']} ({l['blue_champion']})" for l in lanes if l["lane_tempo"]["early_edge"] == "blue"]
    early_r = [f"{l['role_label']} ({l['red_champion']})" for l in lanes if l["lane_tempo"]["early_edge"] == "red"]
    late_b = [f"{l['role_label']} ({l['blue_champion']})" for l in lanes if l["lane_tempo"]["late_edge"] == "blue"]
    late_r = [f"{l['role_label']} ({l['red_champion']})" for l in lanes if l["lane_tempo"]["late_edge"] == "red"]
    lane_highlights = []
    if early_b:
        lane_highlights.append(f"Đầu trận (15p) {b_name} nhỉnh ở {', '.join(early_b)}")
    if early_r:
        lane_highlights.append(f"Đầu trận (15p) {r_name} nhỉnh ở {', '.join(early_r)}")
    if late_b:
        lane_highlights.append(f"Cuối trận (≥35p) {b_name} mạnh hơn ở {', '.join(late_b)}")
    if late_r:
        lane_highlights.append(f"Cuối trận (≥35p) {r_name} mạnh hơn ở {', '.join(late_r)}")
    if lane_highlights:
        notes.append("Nhịp độ cá nhân từng đường: " + "; ".join(lane_highlights) + ".")

    result = {
        "version": POST_DRAFT_VERSION,
        "win_probability": win_prob,
        "sides": {
            "blue": {**blue_tempo, "cluster": blue_cluster},
            "red": {**red_tempo, "cluster": red_cluster},
        },
        "tempo_comparison": " ".join(notes),
        "lanes": lanes,
        "disclaimer": (
            "Phân tích tổng hợp từ lịch sử các ván trước mốc phiên và mô hình phút 0; "
            "chỉ mang tính tham khảo chiến thuật và không làm thay đổi thứ tự gợi ý Ban/Pick."
        ),
    }
    if len(_POST_DRAFT_CACHE) >= 128:
        _POST_DRAFT_CACHE.clear()
    _POST_DRAFT_CACHE[cache_key] = result
    return json.loads(json.dumps(result))
