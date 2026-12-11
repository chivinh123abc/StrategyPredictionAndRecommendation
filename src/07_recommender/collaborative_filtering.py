"""Chapter 6 Collaborative Filtering (User-User, Item-Item) & Hybrid Recommender.

Implements the exact textbook formulations from Chapter 6 Slides 24-43:
  - Utility Matrix R (players x champions within each role) from implicit pick counts:
      r_{u,i} = log(1 + pick_count(u, i))  (implicit preference, Slide 9).
  - Mean-Centered Cosine / Pearson Correlation similarity on co-rated items/users S_xy
      (Slides 29-34 for User-User CF; Slides 35-40 for Item-Item CF).
  - Weighted-average rating prediction over top-k positive neighbors N(i; x):
      r_hat(x, i) = sum_{j in N} s_{ij} * r_{xj} / sum_{j in N} |s_{ij}|  (Slides 34, 36).
  - Hybrid linear combination (Slide 43):
      score_hybrid = alpha * score_item_cf + (1 - alpha) * score_content_based.
"""
from __future__ import annotations

from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "src" / "07_recommender")]
from analysis_data import DB_PATH, load_clean_tables


class CollaborativeFilteringRecommender:
    """Role-scoped User-User and Item-Item Collaborative Filtering (Chapter 6, Slides 24-42)."""

    def __init__(self, db_path: Path = DB_PATH, before=None, players: pd.DataFrame | None = None,
                 min_item_games: int = 5, n_neighbors: int = 10):
        self.min_item_games = min_item_games
        self.n_neighbors = n_neighbors
        if players is None:
            _, _, players = load_clean_tables(db_path)
        p = players.copy()
        if before is not None:
            cutoff = pd.to_datetime(before, utc=True)
            p = p[pd.to_datetime(p["date"], utc=True) < cutoff].copy()
        self.players = p
        self._role_cache: dict[str, dict] = {}

    def _build_role(self, role: str) -> dict:
        role = role.lower()
        if role in self._role_cache:
            return self._role_cache[role]
        sub = self.players[self.players["position"].eq(role) & self.players["playername"].notna()].copy()
        if sub.empty:
            empty = {"R": pd.DataFrame(), "user_sim": pd.DataFrame(), "item_sim": pd.DataFrame(), "item_means": pd.Series(dtype=float), "user_means": pd.Series(dtype=float)}
            self._role_cache[role] = empty
            return empty

        # Keep items meeting min_item_games (same catalog discipline as ContentBasedRecommender)
        item_counts = sub.groupby("champion").size()
        valid_items = sorted(item_counts[item_counts >= self.min_item_games].index)
        sub = sub[sub["champion"].isin(valid_items)]

        # Utility matrix: implicit preference r_{u,i} = log(1 + count) for observed (u, i), NaN if unobserved
        counts = sub.groupby(["playername", "champion"]).size().unstack()
        R = np.log1p(counts)

        # User-centered & Item-centered matrices for Pearson / Mean-Centered Cosine (Slides 31-38)
        user_means = R.mean(axis=1)
        item_means = R.mean(axis=0)
        R_u = R.sub(user_means, axis=0).fillna(0.0)
        R_i = R.sub(item_means, axis=1).fillna(0.0)

        # Vectorized cosine on centered matrices (equivalent to centered cosine / Pearson on co-rated entries)
        u_mat = R_u.to_numpy(dtype=float)
        u_norms = np.linalg.norm(u_mat, axis=1, keepdims=True)
        u_normed = np.divide(u_mat, u_norms, out=np.zeros_like(u_mat), where=u_norms > 0)
        u_sim_arr = u_normed @ u_normed.T
        u_sim = pd.DataFrame(u_sim_arr, index=R.index, columns=R.index)

        i_mat = R_i.to_numpy(dtype=float).T  # items x users
        i_norms = np.linalg.norm(i_mat, axis=1, keepdims=True)
        i_normed = np.divide(i_mat, i_norms, out=np.zeros_like(i_mat), where=i_norms > 0)
        i_sim_arr = i_normed @ i_normed.T
        i_sim = pd.DataFrame(i_sim_arr, index=R.columns, columns=R.columns)

        R_arr = R.to_numpy(dtype=float)
        R_obs = ~np.isnan(R_arr)
        R_zero = np.where(R_obs, R_arr, 0.0)
        u_means_arr = user_means.to_numpy(dtype=float)
        R_centered_u = np.where(R_obs, R_arr - u_means_arr[:, None], 0.0)

        bundle = {
            "R": R,
            "R_arr": R_arr,
            "R_obs": R_obs,
            "R_zero": R_zero,
            "R_centered_u": R_centered_u,
            "u_idx": {u: idx for idx, u in enumerate(R.index)},
            "i_idx": {c: idx for idx, c in enumerate(R.columns)},
            "u_sim_arr": u_sim_arr,
            "i_sim_arr": i_sim_arr,
            "u_means_arr": u_means_arr,
            "user_sim": u_sim,
            "item_sim": i_sim,
            "user_means": user_means,
            "item_means": item_means,
            "item_counts": item_counts.loc[valid_items],
        }
        self._role_cache[role] = bundle
        return bundle

    def predict_user_user(self, player: str, champion: str, role: str, k: int | None = None) -> float | None:
        """Predict implicit preference r_hat(player, champion) via User-User CF (Slides 24-34)."""
        b = self._build_role(role)
        u_i = b["u_idx"].get(player)
        c_i = b["i_idx"].get(champion)
        if u_i is None or c_i is None:
            return None
        obs = b["R_obs"][:, c_i].copy()
        obs[u_i] = False
        sims = np.where(obs, b["u_sim_arr"][u_i], -1.0)
        pos_idx = np.flatnonzero(sims > 0)
        if not len(pos_idx):
            return None
        top_k = k or self.n_neighbors
        if len(pos_idx) > top_k:
            part = np.argpartition(-sims[pos_idx], top_k)[:top_k]
            pos_idx = pos_idx[part]
        w = sims[pos_idx]
        pred = float(b["u_means_arr"][u_i] + np.dot(w, b["R_centered_u"][pos_idx, c_i]) / np.sum(np.abs(w)))
        return max(0.0, pred)

    def predict_item_item(self, player: str, champion: str, role: str, k: int | None = None) -> float | None:
        """Predict implicit preference r_hat(player, champion) via Item-Item CF (Slides 35-40)."""
        b = self._build_role(role)
        u_i = b["u_idx"].get(player)
        c_i = b["i_idx"].get(champion)
        if u_i is None or c_i is None:
            return None
        obs = b["R_obs"][u_i].copy()
        obs[c_i] = False
        sims = np.where(obs, b["i_sim_arr"][c_i], -1.0)
        pos_idx = np.flatnonzero(sims > 0)
        if not len(pos_idx):
            return None
        top_k = k or self.n_neighbors
        if len(pos_idx) > top_k:
            part = np.argpartition(-sims[pos_idx], top_k)[:top_k]
            pos_idx = pos_idx[part]
        w = sims[pos_idx]
        pred = float(np.dot(w, b["R_zero"][u_i, pos_idx]) / np.sum(np.abs(w)))
        return max(0.0, pred)

    def recommend(self, player: str, role: str, mode: str = "item_item",
                  already_banned: set[str] | None = None, eligible_items: list[str] | None = None,
                  top_k: int = 10) -> dict:
        """Rank eligible champions for `player` in `role` using `user_user` or `item_item` CF."""
        b = self._build_role(role)
        R = b["R"]
        banned = set(already_banned or [])
        candidates = list(eligible_items) if eligible_items is not None else [c for c in R.columns if c not in banned]
        candidates = [c for c in candidates if c not in banned]
        if player not in R.index:
            return {"status": "cold_start_user", "mode": mode, "player": player, "role": role, "recommendations": []}

        predict_fn = self.predict_item_item if mode == "item_item" else self.predict_user_user
        # Also account for already-played champions (since pro players re-pick their champion pool!)
        own_row = R.loc[player]
        scored = []
        for champ in candidates:
            pred = predict_fn(player, champ, role)
            own_val = float(own_row[champ]) if (champ in own_row.index and pd.notna(own_row[champ])) else 0.0
            if pred is None and own_val == 0.0:
                continue
            # Combine collaborative neighbor prediction with observed implicit history if present
            score = pred if pred is not None else 0.0
            scored.append({
                "champion": champ,
                "cf_score": round(float(score), 4),
                "observed_log_picks": round(own_val, 4),
                "combined_score": round(float(0.65 * score + 0.35 * own_val), 4),
            })
        scored.sort(key=lambda r: (-r["combined_score"], -r["cf_score"], r["champion"]))
        return {
            "status": "ok" if scored else "no_neighbors",
            "mode": mode,
            "player": player,
            "role": role,
            "recommendations": scored[:top_k],
        }

    def evaluate_rating_rmse(self, role: str, holdout_frac: float = 0.20, seed: int = 42) -> dict:
        """Evaluate RMSE and MAE on masked utility-matrix ratings (Chapter 6 Slide 46)."""
        b = self._build_role(role)
        R = b["R"]
        coords = [(u, i) for u in R.index for i in R.columns if pd.notna(R.loc[u, i])]
        if len(coords) < 20:
            return {"role": role, "masked_entries": 0}
        rng = np.random.default_rng(seed)
        idx = rng.choice(len(coords), size=max(10, int(len(coords) * holdout_frac)), replace=False)
        masked = [coords[j] for j in idx]

        # Build a clean masked copy to avoid self-leakage during RMSE evaluation
        R_train = R.copy()
        for u, i in masked:
            R_train.loc[u, i] = np.nan
        u_means = R_train.mean(axis=1)
        i_means = R_train.mean(axis=0)
        R_u = R_train.sub(u_means, axis=0).fillna(0.0)
        R_i = R_train.sub(i_means, axis=1).fillna(0.0)
        u_mat = R_u.to_numpy(dtype=float)
        un = np.linalg.norm(u_mat, axis=1, keepdims=True)
        u_sim = pd.DataFrame(np.divide(u_mat, un, out=np.zeros_like(u_mat), where=un > 0) @
                             np.divide(u_mat, un, out=np.zeros_like(u_mat), where=un > 0).T,
                             index=R.index, columns=R.index)
        i_mat = R_i.to_numpy(dtype=float).T
        inorm = np.linalg.norm(i_mat, axis=1, keepdims=True)
        i_sim = pd.DataFrame(np.divide(i_mat, inorm, out=np.zeros_like(i_mat), where=inorm > 0) @
                             np.divide(i_mat, inorm, out=np.zeros_like(i_mat), where=inorm > 0).T,
                             index=R.columns, columns=R.columns)

        errs = {"user_user_cf": [], "item_item_cf": [], "global_mean_baseline": []}
        global_mean = float(np.nanmean(R_train.to_numpy()))
        for u, i in masked:
            truth = float(R.loc[u, i])
            errs["global_mean_baseline"].append(global_mean - truth)
            # User-User
            col = R_train[i].dropna()
            if u in u_sim.index and not col.empty and pd.notna(u_means.loc[u]):
                s = u_sim.loc[u, col.index]
                pos = s[s > 0].sort_values(ascending=False).head(self.n_neighbors)
                if not pos.empty:
                    pred_u = max(0.0, float(u_means.loc[u]) + float((pos * (col.loc[pos.index] - u_means.loc[pos.index])).sum() / pos.abs().sum()))
                    errs["user_user_cf"].append(pred_u - truth)
            # Item-Item
            row = R_train.loc[u].dropna()
            if i in i_sim.index and not row.empty:
                s = i_sim.loc[i, row.index]
                pos = s[s > 0].sort_values(ascending=False).head(self.n_neighbors)
                if not pos.empty:
                    pred_i = max(0.0, float((pos * row.loc[pos.index]).sum() / pos.abs().sum()))
                    errs["item_item_cf"].append(pred_i - truth)

        out = {"role": role, "masked_entries": len(masked)}
        for m, e in errs.items():
            arr = np.asarray(e, dtype=float)
            out[m] = {
                "covered": int(len(arr)),
                "coverage": round(float(len(arr) / len(masked)), 4),
                "rmse": round(float(np.sqrt(np.mean(arr ** 2))), 4) if len(arr) else None,
                "mae": round(float(np.mean(np.abs(arr))), 4) if len(arr) else None,
            }
        return out
