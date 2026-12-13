"""Figures for the bias/method sections: naive vs debiased gap, propensity, Bland-Altman, distributions, models."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.etl.mlab_bq_extractor import HIST_EDGES
from src.visualization.style import AQUA, AXIS, BLUE, INK_2, MUTED, ORANGE, plt, save_figure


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
        ax.hist(s, bins=bins, color=col, alpha=0.75, label=f"{lab} (n={len(s):,})", density=True)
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


def _sig3(v: float) -> str:
    """Three significant digits without an exponent: 1778.3 -> '1,780', 17.78 -> '17.8' (made Turkish at save)."""
    if v == 0:
        return "0"
    nd = 2 - int(np.floor(np.log10(abs(v))))
    return f"{round(v, nd):,.{max(nd, 0)}f}"


def distribution_chart(hist_ookla: np.ndarray, hist_ndt: np.ndarray, out: Path, title: str, ks: dict, w1: float) -> list[Path]:
    """Share of tests per M-Lab half-decade bin + CDFs, Ookla vs NDT."""
    labels = [f"{_sig3(HIST_EDGES[i])}–{_sig3(HIST_EDGES[i + 1])}" for i in range(len(HIST_EDGES) - 1)]
    po, pn = hist_ookla / hist_ookla.sum(), hist_ndt / hist_ndt.sum()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    x = np.arange(len(labels))
    axes[0].bar(x - 0.2, po * 100, width=0.38, color=BLUE, label="Ookla (test ağırlıklı karolar)")
    axes[0].bar(x + 0.2, pn * 100, width=0.38, color=AQUA, label="M-Lab NDT (testler)")
    axes[0].set_xticks(x, labels, rotation=35, ha="right")
    axes[0].set_xlabel("İndirme hızı aralığı (Mbps)")
    axes[0].set_ylabel("Test payı (%)")
    axes[0].set_ylim(0, max(po.max(), pn.max()) * 100 * 1.3)   # headroom: the legend sits above the tallest bar
    axes[0].legend(loc="upper right")
    axes[0].grid(axis="x", visible=False)
    axes[1].step(np.r_[0, x + 1], np.r_[0, np.cumsum(po)], where="post", color=BLUE, label="Ookla")
    axes[1].step(np.r_[0, x + 1], np.r_[0, np.cumsum(pn)], where="post", color=AQUA, label="M-Lab NDT")
    axes[1].set_xticks(x + 1, [_sig3(HIST_EDGES[i + 1]) for i in range(len(labels))])
    axes[1].set_xlabel("Üst sınır (Mbps)")
    axes[1].set_ylabel("Kümülatif pay")
    axes[1].legend(loc="lower right")
    p_txt = "p < 0.001" if ks["ks_p"] < 0.001 else f"p = {ks['ks_p']:.3f}"   # an underflowed p is not "p = 0"
    axes[1].set_title(f"KS D = {ks['ks_d']:.2f} ({p_txt}); W₁ = {w1:.2f} onluk (log10 Mbps)", fontsize=9,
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
        ax.text(max(v, 0), yi, f" {v:.2f}", va="center", fontsize=8, color=INK_2)   # right of 0 for negative R²
    ax.set_xlabel("R² (log hız; doğrulama türü çubuk adında)")   # bars mix spatial tests and the leaky random CV
    ax.grid(axis="y", visible=False)
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def sensitivity_chart(delta_tab: pd.DataFrame, rho_tab: pd.DataFrame, tip: float | None, out: Path,
                      naive_ratio: float | None = None) -> list[Path]:
    """How strong would unobserved confounding have to be to close the rural-urban gap?"""
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
    ax = axes[0]
    ax.plot(delta_tab["carpan_exp_delta"], delta_tab["ratio"], color=ORANGE)
    ax.axhline(1.0, color=MUTED, linewidth=1, linestyle="--")
    ax.axvline(1.0, color=AXIS, linewidth=1)
    if naive_ratio is not None:
        ax.axhline(naive_ratio, color=INK_2, linewidth=1, linestyle=":")
        ax.text(delta_tab["carpan_exp_delta"].min(), naive_ratio, " naif oran", va="bottom", fontsize=7.5, color=INK_2)
    if tip is not None:
        ax.scatter([np.exp(tip)], [1.0], s=60, color=ORANGE, edgecolors="white", linewidths=1.5, zorder=3)
        ax.annotate(f"uçurum kapanır: ×{np.exp(tip):.1f}", (np.exp(tip), 1.0), xytext=(-8, 8),
                    textcoords="offset points", ha="right", fontsize=8, color=INK_2)
    ax.set_xscale("log")
    from matplotlib.ticker import FixedLocator, NullFormatter, ScalarFormatter
    ax.xaxis.set_major_locator(FixedLocator([0.5, 1, 2, 5, 10, 20]))
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("Testsiz kırsal hücreler, benzer testli hücrelerin kaç katı hızlı? (e^δ)")
    ax.set_ylabel("Kırsal / kentsel oran (tüm nüfus)")
    ax.set_title("δ-duyarlılığı (MNAR devrilme noktası)")
    ax = axes[1]
    ax.plot(rho_tab["rho"], rho_tab["ratio"], color=BLUE)
    ax.axhline(1.0, color=MUTED, linewidth=1, linestyle="--")
    ax.axvline(0.0, color=AXIS, linewidth=1)
    ax.set_xlabel("Varsayılan seçim korelasyonu ρ (Heckman)")
    ax.set_title("ρ-duyarlılığı")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def shap_chart(mean_abs: pd.Series, slices: pd.DataFrame, out: Path, top: int = 10) -> list[Path]:
    """Global mean |SHAP| and signed mean SHAP for rural vs urban cells (log-speed units)."""
    s = mean_abs.head(top)[::-1]
    sl = slices.loc[s.index]
    fig, axes = plt.subplots(1, 2, figsize=(11, 0.34 * len(s) + 1.6), sharey=True)
    y = np.arange(len(s))
    axes[0].barh(y, s.values, color=BLUE, height=0.6)
    axes[0].set_yticks(y, s.index)
    axes[0].set_xlabel("Ortalama |SHAP| (log hız)")
    axes[0].set_title("Küresel etki")
    axes[1].barh(y - 0.18, sl["Kırsal"], height=0.34, color=ORANGE, label="Kırsal")
    axes[1].barh(y + 0.18, sl["Kentsel"], height=0.34, color=BLUE, label="Kentsel")
    axes[1].axvline(0, color=AXIS, linewidth=1)
    axes[1].set_xlabel("Ortalama SHAP (işaretli; <0 tahmini düşürür)")
    axes[1].set_title("Kır ve kentte yön")
    axes[1].legend(loc="lower right")
    for ax in axes:
        ax.grid(axis="y", visible=False)
    fig.suptitle("MLlib GBT: SHAP öznitelik etkileri (uzamsal ayrık test hücreleri)", x=0.01, ha="left",
                 fontsize=11, fontweight="bold")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def cnn_xai_chart(attr: pd.DataFrame, examples: dict, out: Path) -> list[Path]:
    """Channel attribution (gradient x input) and Grad-CAM maps for six example cells."""
    from src.visualization.style import SEQ_BLUE, SEQ_ORANGE

    fig = plt.figure(figsize=(14, 6.6))
    gs = fig.add_gridspec(2, 7, width_ratios=[2.4, 1, 1, 1, 1, 1, 1], hspace=0.45, wspace=0.45)
    ax = fig.add_subplot(gs[:, 0])
    names = {"pop": "Nüfus", "ntl": "Işık/yapılaşma", "road": "Yol", "elev": "Yükseklik", "slope": "Eğim"}
    a = attr.rename(index=names)
    y = np.arange(len(a))[::-1]
    ax.barh(y - 0.18, a["Kırsal"] * 100, height=0.34, color=ORANGE, label="Kırsal")
    ax.barh(y + 0.18, a["Kentsel"] * 100, height=0.34, color=BLUE, label="Kentsel")
    ax.set_yticks(y, a.index)
    ax.set_xlabel("Atıf payı (%, |gradyan × girdi|)")
    ax.set_title("Kanal katkısı")
    ax.legend(loc="lower right")
    ax.grid(axis="y", visible=False)
    X, cams = examples["X"], examples["cams"]
    for k in range(min(6, len(X))):
        r, c = divmod(k, 3)
        a1 = fig.add_subplot(gs[r, 1 + 2 * c])
        a1.imshow(np.log1p(X[k, 0]), cmap=SEQ_BLUE)
        a1.set_axis_off()
        lab = "Kırsal" if examples["urban"][k] == 0 else "Kentsel"
        a1.set_title(f"{lab} · nüfus", fontsize=7.5, fontweight="normal", color=INK_2)
        a2 = fig.add_subplot(gs[r, 2 + 2 * c])
        a2.imshow(cams[k], cmap=SEQ_ORANGE, vmin=0, vmax=1)
        a2.set_axis_off()
        a2.set_title(f"Grad-CAM\n{np.exp(examples['pred'][k]):.0f} Mbps", fontsize=7.5, fontweight="normal",
                     color=INK_2)
    fig.suptitle("CNN kör nokta modeli neye bakıyor? (Saliency + Grad-CAM, 9×9 km pencere)", x=0.01, ha="left",
                 fontsize=11, fontweight="bold")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths
