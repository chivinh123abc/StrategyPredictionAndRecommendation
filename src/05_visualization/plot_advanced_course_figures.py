"""Chapter 3 & Chapter 1 supplementary visualizations (300 DPI).

Covers remaining Chapter 3 chart types not yet in fig1-fig5:
  1. fig_ch3_errorbars_clt.png:
       - Left panel: Error Bars (plt.errorbar) & Continuous Uncertainty Band (plt.fill_between)
         for Winrate vs Minute-10 Gold Lead Bins (Pro vs Rank, 95% Wilson CI).
       - Right panel: Central Limit Theorem (Chapter 1 Slides 29-36) — empirical distribution of
         sample means (n=30, 1000 resamples) of match duration overlaid with theoretical Normal PDF.
  2. fig_ch3_2d_kde_contour.png:
       - 2D Density (sns.kdeplot fill=True) + Contour lines for (golddiffat10, xpdiffat10)
         split by Win vs Loss, with Text & Arrow Annotations (plt.annotate, Slides 48-51).
  3. fig_ch3_3d_scatter.png:
       - 3D Scatter Plot (projection='3d', ax.scatter3D, Slides 52-55) of
         (golddiffat10, xpdiffat10, csdiffat10) colored by match outcome.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "07_recommender"))
from analysis_data import DB_PATH, load_clean_tables, complete_10min
from historical_recommender import wilson

FIG_DIR = ROOT / "reports" / "figures"


def _bin_winrates(df: pd.DataFrame, gold_col: str, win_col: str, edges: np.ndarray) -> pd.DataFrame:
    sub = df[[gold_col, win_col]].dropna().copy()
    sub["bin"] = pd.cut(sub[gold_col], bins=edges)
    rows = []
    for interval, grp in sub.groupby("bin", observed=False):
        n = len(grp)
        if n < 10:
            continue
        w = int(grp[win_col].sum())
        lo, hi = wilson(w, n)
        mid = 0.5 * (interval.left + interval.right)
        rows.append({"mid": mid, "n": n, "wr": w / n, "lo": lo, "hi": hi})
    return pd.DataFrame(rows)


def generate_all(db_path: Path = DB_PATH, out_dir: Path = FIG_DIR, dpi: int = 300) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
    plt.rcParams["axes.unicode_minus"] = False
    sns.set_theme(style="whitegrid")

    rank, matches, _ = load_clean_tables(db_path)
    pro_10 = complete_10min(matches)
    pro_blue = pro_10[pro_10["side"] == "Blue"].copy()
    pro_blue["duration_min"] = pro_blue["gamelength"] / 60.0

    # --- Figure 1: Error Bars + Continuous Error Band + CLT ---
    edges = np.array([-4000, -2500, -1500, -750, -250, 250, 750, 1500, 2500, 4000])
    b_pro = _bin_winrates(pro_blue, "golddiffat10", "result", edges)
    b_rank = _bin_winrates(rank, "blueGoldDiff", "blueWins", edges)

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=dpi)
    ax0 = axes[0]
    ax0.errorbar(
        b_pro["mid"], b_pro["wr"] * 100,
        yerr=[(b_pro["wr"] - b_pro["lo"]) * 100, (b_pro["hi"] - b_pro["wr"]) * 100],
        fmt="-o", capsize=4, linewidth=2, color="#1f77b4", label=f"Pro (n={len(pro_blue):,})",
    )
    ax0.fill_between(b_pro["mid"], b_pro["lo"] * 100, b_pro["hi"] * 100, color="#1f77b4", alpha=0.14)
    ax0.errorbar(
        b_rank["mid"], b_rank["wr"] * 100,
        yerr=[(b_rank["wr"] - b_rank["lo"]) * 100, (b_rank["hi"] - b_rank["wr"]) * 100],
        fmt="--s", capsize=4, linewidth=2, color="#d62728", label=f"Rank (n={len(rank):,})",
    )
    ax0.fill_between(b_rank["mid"], b_rank["lo"] * 100, b_rank["hi"] * 100, color="#d62728", alpha=0.12)
    ax0.axhline(50, color="gray", linestyle=":", linewidth=1)
    ax0.axvline(0, color="gray", linestyle=":", linewidth=1)
    ax0.set(
        title="Error Bars & CI95 Band: Tỷ lệ thắng theo Chênh vàng phút 10",
        xlabel="Chênh lệch vàng đội Xanh lúc 10 phút",
        ylabel="Tỷ lệ thắng Blue (%) ± 95% Wilson CI",
        ylim=(0, 102),
    )
    ax0.legend(frameon=True)

    ax1 = axes[1]
    pop = pro_blue["duration_min"].dropna().to_numpy(dtype=float)
    rng = np.random.default_rng(42)
    means = np.array([rng.choice(pop, size=30, replace=True).mean() for _ in range(1000)])
    mu, se = pop.mean(), pop.std(ddof=1) / np.sqrt(30)
    xs = np.linspace(means.min() - 0.5, means.max() + 0.5, 200)
    pdf = (1.0 / (se * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((xs - mu) / se) ** 2)
    ax1.hist(means, bins=28, density=True, alpha=0.55, color="#2ca02c", edgecolor="white", label="Phân phối thực nghiệm (n=30, 1000 lần)")
    ax1.plot(xs, pdf, color="#1b4332", linewidth=2.2, label=f"Normal PDF lý thuyết N({mu:.2f}, {se:.2f}²)")
    ax1.annotate(
        f"Trung bình hội tụ = {means.mean():.2f} phút\nSE thực nghiệm = {means.std(ddof=1):.2f} ≈ σ/√30 = {se:.2f}",
        xy=(mu, pdf.max()), xytext=(mu + 1.1, pdf.max() * 0.78),
        arrowprops={"arrowstyle": "->", "color": "#1b4332", "lw": 1.3},
        fontsize=8.5, bbox={"boxstyle": "round,pad=0.35", "fc": "#f0fdf4", "ec": "#2ca02c"},
    )
    ax1.set(
        title="Định lý Giới hạn Trung tâm (CLT): Thời lượng trận Pro",
        xlabel="Trung bình mẫu thời lượng trận đấu (phút)",
        ylabel="Mật độ xác suất (Density)",
    )
    ax1.legend(loc="upper left", fontsize=8.5, frameon=True)
    fig.tight_layout()
    p1 = out_dir / "fig_ch3_errorbars_clt.png"
    fig.savefig(p1, dpi=dpi)
    plt.close(fig)

    # --- Figure 2: 2D KDE Density & Contour + Text/Arrow Annotations ---
    fig, ax = plt.subplots(figsize=(8.8, 6.4), dpi=dpi)
    wins = pro_blue[pro_blue["result"] == 1]
    losses = pro_blue[pro_blue["result"] == 0]
    sns.kdeplot(data=losses, x="golddiffat10", y="xpdiffat10", fill=True, levels=6, thresh=0.08, cmap="Reds", alpha=0.45, ax=ax)
    sns.kdeplot(data=wins, x="golddiffat10", y="xpdiffat10", fill=True, levels=6, thresh=0.08, cmap="Blues", alpha=0.45, ax=ax)
    sns.kdeplot(data=losses, x="golddiffat10", y="xpdiffat10", levels=5, color="#b91c1c", linewidths=1.0, ax=ax)
    sns.kdeplot(data=wins, x="golddiffat10", y="xpdiffat10", levels=5, color="#1d4ed8", linewidths=1.0, ax=ax)
    w_mx, w_my = wins["golddiffat10"].mean(), wins["xpdiffat10"].mean()
    l_mx, l_my = losses["golddiffat10"].mean(), losses["xpdiffat10"].mean()
    ax.scatter([w_mx, l_mx], [w_my, l_my], c=["#1d4ed8", "#b91c1c"], s=70, zorder=5, edgecolor="white")
    ax.annotate(
        f"Tâm nhóm Thắng\n({w_mx:+.0f}G, {w_my:+.0f}XP)",
        xy=(w_mx, w_my), xytext=(w_mx + 1200, w_my + 950),
        arrowprops={"arrowstyle": "->", "color": "#1d4ed8", "lw": 1.5},
        fontsize=9, fontweight="bold", color="#1e3a8a",
        bbox={"boxstyle": "round,pad=0.35", "fc": "#eff6ff", "ec": "#1d4ed8"},
    )
    ax.annotate(
        f"Tâm nhóm Thua\n({l_mx:+.0f}G, {l_my:+.0f}XP)",
        xy=(l_mx, l_my), xytext=(l_mx - 2800, l_my - 1350),
        arrowprops={"arrowstyle": "->", "color": "#b91c1c", "lw": 1.5},
        fontsize=9, fontweight="bold", color="#7f1d1d",
        bbox={"boxstyle": "round,pad=0.35", "fc": "#fef2f2", "ec": "#b91c1c"},
    )
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.9)
    ax.axvline(0, color="gray", linestyle="--", linewidth=0.9)
    ax.set(
        title="2D KDE & Contour Plot: Mật độ (Chênh vàng, Chênh XP) lúc 10 phút — Pro Play",
        xlabel="Chênh lệch vàng phút 10 (Gold Diff @10)",
        ylabel="Chênh lệch kinh nghiệm phút 10 (XP Diff @10)",
        xlim=(-4500, 4500), ylim=(-3500, 3500),
    )
    fig.tight_layout()
    p2 = out_dir / "fig_ch3_2d_kde_contour.png"
    fig.savefig(p2, dpi=dpi)
    plt.close(fig)

    # --- Figure 3: 3D Scatter Plot (Gold, XP, CS @10) ---
    fig = plt.figure(figsize=(9.2, 6.8), dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    sub3d = pro_blue[["golddiffat10", "xpdiffat10", "csdiffat10", "result"]].dropna()
    w3 = sub3d[sub3d["result"] == 1]
    l3 = sub3d[sub3d["result"] == 0]
    ax.scatter3D(w3["golddiffat10"], w3["xpdiffat10"], w3["csdiffat10"], c="#2563eb", alpha=0.38, s=14, label=f"Thắng (n={len(w3):,})")
    ax.scatter3D(l3["golddiffat10"], l3["xpdiffat10"], l3["csdiffat10"], c="#dc2626", alpha=0.38, s=14, label=f"Thua (n={len(l3):,})")
    ax.set_xlabel("Gold Diff @10")
    ax.set_ylabel("XP Diff @10")
    ax.set_zlabel("CS Diff @10")
    ax.set_title("3D Scatter Plot: Không gian 3 chỉ số kinh tế phút 10 (Pro Play)")
    ax.view_init(elev=22, azim=38)
    ax.legend(loc="upper left")
    fig.tight_layout()
    p3 = out_dir / "fig_ch3_3d_scatter.png"
    fig.savefig(p3, dpi=dpi)
    plt.close(fig)

    return [p1, p2, p3]


if __name__ == "__main__":
    paths = generate_all()
    for p in paths:
        print("Generated:", p)
