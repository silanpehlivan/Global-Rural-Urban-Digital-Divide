"""Figures for the bias/method sections: naive vs debiased gap, propensity, Bland-Altman, distributions, models."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.etl.mlab_bq_extractor import HIST_EDGES
from src.utils.license_guard import save_figure
from src.visualization.style import AQUA, AXIS, BLUE, INK_2, MUTED, ORANGE, plt


def debiasing_chart(table: pd.DataFrame, out: Path, title: str) -> list[Path]:
    """Rural/urban ratio under each estimator with bootstrap CI (1 = no gap)."""
    d = table.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.5, 3.4))
    y = np.arange(len(d))[::-1]
    err = np.vstack([d["oran_kirsal_kentsel"] - d["oran_ci_low"], d["oran_ci_high"] - d["oran_kirsal_kentsel"]])
    cols = [MUTED] + [BLUE] * (len(d) - 1)
    ax.errorbar(d["oran_kirsal_kentsel"], y, xerr=err, fmt="none", ecolor=AXIS, elinewidth=2, capsize=0, zorder=1)
    ax.scatter(d["oran_kirsal_kentsel"], y, s=80, c=cols, zorder=3, edgecolors="white", linewidths=1.5)
    ax.set_yticks(y, d["yontem"])
    ax.axvline(1.0, color=MUTED, linewidth=1, linestyle="--")
    for yi, r in zip(y, d.itertuples()):
        ax.annotate(f"{r.oran_kirsal_kentsel:.2f}  (uçurum %{r.ucurum_yuzde:.0f})", (r.oran_ci_high, yi), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8, color=INK_2)
    ax.set_xlabel("Kırsal / kentsel hız oranı (1 = uçurum yok)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(min(0.2, d["oran_ci_low"].min() - 0.05), max(1.15, d["oran_ci_high"].max() + 0.35))
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def propensity_chart(preds: pd.DataFrame, out: Path) -> list[Path]:
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    bins = np.linspace(0, 1, 41)
    for urb, lab, col in ((0, "Kırsal", ORANGE), (1, "Kentsel", BLUE)):
        s = preds.loc[preds["urban"] == urb, "e_hat"]
        ax.hist(s, bins=bins, color=col, alpha=0.75, label=f"{lab} (n={len(s):,})".replace(",", "."), density=True)
    ax.set_xlabel("ê(X) = P(hücrede en az bir Ookla testi var | X)")
    ax.set_ylabel("Yoğunluk")
    ax.legend()
    ax.set_title("Test yapılma eğilimi (propensity) kır ve kentte çok farklı")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def bland_altman_chart(joined: pd.DataFrame, ba: dict, out: Path, title: str) -> list[Path]:
    a, b = np.log(joined["median_mbps_ookla"]), np.log(joined["median_mbps_ndt"])
    mean, diff = (a + b) / 2, a - b
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.scatter(np.exp(mean), np.exp(diff), s=36, color=BLUE, edgecolors="white", linewidths=1, zorder=3)
    for v, lab, ls in ((ba["bias"], f"ortalama oran ×{np.exp(ba['bias']):.2f}", "-"),
                       (ba["loa_low"], f"alt uyum sınırı ×{np.exp(ba['loa_low']):.2f}", "--"),
                       (ba["loa_high"], f"üst uyum sınırı ×{np.exp(ba['loa_high']):.2f}", "--")):
        ax.axhline(np.exp(v), color=INK_2 if ls == "-" else MUTED, linewidth=1.4 if ls == "-" else 1, linestyle=ls)
        ax.text(np.exp(mean).max(), np.exp(v), f" {lab}", va="bottom", ha="right",
                fontsize=7.5, color=INK_2)
    ax.axhline(1.0, color=AXIS, linewidth=1)
    ax.set_xscale("log")
    ax.set_yscale("log")
    from matplotlib.ticker import FixedLocator, NullFormatter, ScalarFormatter
    ax.yaxis.set_major_locator(FixedLocator([1, 1.5, 2, 3, 4, 6, 8]))
    ax.xaxis.set_major_locator(FixedLocator([5, 10, 15, 20, 30, 40, 60, 80]))
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(ScalarFormatter())
        axis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("İki yöntemin geometrik ortalaması (medyan Mbps)")
    ax.set_ylabel("Ookla / NDT oranı")
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def distribution_chart(hist_ookla: np.ndarray, hist_ndt: np.ndarray, out: Path, title: str, ks: dict, w1: float) -> list[Path]:
    """Share of tests per M-Lab half-decade bin + CDFs, Ookla vs NDT."""
    labels = [f"{HIST_EDGES[i]:.3g}–{HIST_EDGES[i + 1]:.3g}" for i in range(len(HIST_EDGES) - 1)]
    po, pn = hist_ookla / hist_ookla.sum(), hist_ndt / hist_ndt.sum()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    x = np.arange(len(labels))
    axes[0].bar(x - 0.2, po * 100, width=0.38, color=BLUE, label="Ookla (test ağırlıklı karolar)")
    axes[0].bar(x + 0.2, pn * 100, width=0.38, color=AQUA, label="M-Lab NDT (testler)")
    axes[0].set_xticks(x, labels, rotation=35, ha="right")
    axes[0].set_xlabel("İndirme hızı aralığı (Mbps)")
    axes[0].set_ylabel("Test payı (%)")
    axes[0].legend()
    axes[0].grid(axis="x", visible=False)
    axes[1].step(np.r_[0, x + 1], np.r_[0, np.cumsum(po)], where="post", color=BLUE, label="Ookla")
    axes[1].step(np.r_[0, x + 1], np.r_[0, np.cumsum(pn)], where="post", color=AQUA, label="M-Lab NDT")
    axes[1].set_xticks(x + 1, [f"{HIST_EDGES[i + 1]:.3g}" for i in range(len(labels))])
    axes[1].set_xlabel("Üst sınır (Mbps)")
    axes[1].set_ylabel("Kümülatif pay")
    axes[1].legend(loc="lower right")
    axes[1].set_title(f"KS D = {ks['ks_d']:.2f} (p={ks['ks_p']:.1e}),  W₁ = {w1:.2f} on yıl", fontsize=9,
                      fontweight="normal", color=INK_2)
    fig.suptitle(title, x=0.01, ha="left", fontsize=11, fontweight="bold")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def feature_importance_chart(imp: dict[str, float], out: Path, title: str) -> list[Path]:
    s = pd.Series(imp).sort_values()
    fig, ax = plt.subplots(figsize=(6.5, 0.28 * len(s) + 1.2))
    ax.barh(range(len(s)), s.values, color=BLUE, height=0.6)
    ax.set_yticks(range(len(s)), s.index)
    for i, v in enumerate(s.values):
        ax.text(v, i, f" {v:.2f}", va="center", fontsize=7.5, color=INK_2)
    ax.set_xlabel("Öznitelik önemi")
    ax.grid(axis="y", visible=False)
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def cv_comparison_chart(rows: pd.DataFrame, out: Path, title: str) -> list[Path]:
    """R² (log) per model/validation scheme - shows the leakage optimism of random CV."""
    fig, ax = plt.subplots(figsize=(6.5, 0.45 * len(rows) + 1.2))
    y = np.arange(len(rows))[::-1]
    cols = [ORANGE if "rastgele" in s else BLUE for s in rows["model"]]
    ax.barh(y, rows["r2_log"], color=cols, height=0.6)
    ax.set_yticks(y, rows["model"])
    for yi, v in zip(y, rows["r2_log"]):
        ax.text(v, yi, f" {v:.2f}", va="center", fontsize=8, color=INK_2)
    ax.set_xlabel("R² (log hız, uzamsal ayrık test)")
    ax.grid(axis="y", visible=False)
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths
