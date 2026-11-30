"""How different are Ookla (multi-stream, nearby server) and M-Lab NDT (single TCP stream, transit)?

* Bland-Altman agreement (log scale -> multiplicative bias & limits of agreement)
* Kolmogorov-Smirnov (weighted / binned) distribution test
* Wasserstein-1 (earth mover's) distance on log10 Mbps
* rural/urban speed ratio under each method (direct, or ecological regression on urban share)
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Sequence

import numpy as np
import pandas as pd
from scipy import stats


@dataclass
class BlandAltman:
    n: int
    bias: float
    sd: float
    loa_low: float
    loa_high: float
    bias_ci_low: float
    bias_ci_high: float
    loa_ci_halfwidth: float
    prop_slope: float
    prop_p: float
    ratio: float          # exp(bias) when computed on log scale
    log_scale: bool

    def as_dict(self) -> dict:
        return asdict(self)


def bland_altman(a: Sequence[float], b: Sequence[float], log: bool = True, alpha: float = 0.05) -> BlandAltman:
    """Bland & Altman (1986, 1999). ``a`` = Ookla, ``b`` = NDT. On log scale the bias is a log-ratio."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if log:
        a, b = np.log(a), np.log(b)
    diff, mean = a - b, (a + b) / 2
    n = len(diff)
    if n < 3:
        raise ValueError("Bland-Altman needs at least 3 pairs")
    bias, sd = float(diff.mean()), float(diff.std(ddof=1))
    z = stats.norm.ppf(1 - alpha / 2)
    t = stats.t.ppf(1 - alpha / 2, n - 1)
    se_bias = sd / np.sqrt(n)
    se_loa = np.sqrt(3 * sd ** 2 / n)
    reg = stats.linregress(mean, diff)
    return BlandAltman(n=n, bias=bias, sd=sd, loa_low=bias - z * sd, loa_high=bias + z * sd,
                       bias_ci_low=bias - t * se_bias, bias_ci_high=bias + t * se_bias,
                       loa_ci_halfwidth=float(t * se_loa), prop_slope=float(reg.slope), prop_p=float(reg.pvalue),
                       ratio=float(np.exp(bias)) if log else float("nan"), log_scale=log)


def _weighted_ecdf(x: np.ndarray, w: np.ndarray, grid: np.ndarray) -> np.ndarray:
    o = np.argsort(x)
    xs, cw = x[o], np.cumsum(w[o]) / w.sum()
    idx = np.searchsorted(xs, grid, side="right")
    return np.where(idx > 0, cw[np.maximum(idx - 1, 0)], 0.0)


def effective_n(w: np.ndarray) -> float:
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / np.sum(w ** 2))


def weighted_ks(x: Sequence[float], y: Sequence[float], wx: Sequence[float] | None = None,
                wy: Sequence[float] | None = None) -> dict:
    """Two-sample KS with observation weights; p-value from Kolmogorov distribution with Kish effective n."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    wx = np.ones_like(x) if wx is None else np.asarray(wx, float)
    wy = np.ones_like(y) if wy is None else np.asarray(wy, float)
    grid = np.union1d(x, y)
    d = float(np.max(np.abs(_weighted_ecdf(x, wx, grid) - _weighted_ecdf(y, wy, grid))))
    nx, ny = effective_n(wx), effective_n(wy)
    en = np.sqrt(nx * ny / (nx + ny))
    p = float(stats.kstwobign.sf(d * en))
    return {"ks_d": d, "ks_p": p, "n_eff_x": nx, "n_eff_y": ny}


def binned_ks(hist_a: Sequence[float], hist_b: Sequence[float], n_a: float | None = None,
              n_b: float | None = None) -> dict:
    """KS distance between two histograms on identical bins (e.g. the 8 M-Lab half-decade buckets)."""
    ha, hb = np.asarray(hist_a, float), np.asarray(hist_b, float)
    d = float(np.max(np.abs(np.cumsum(ha) / ha.sum() - np.cumsum(hb) / hb.sum())))
    n_a, n_b = n_a or ha.sum(), n_b or hb.sum()
    en = np.sqrt(n_a * n_b / (n_a + n_b))
    return {"ks_d": d, "ks_p": float(stats.kstwobign.sf(d * en))}


def wasserstein_log10(x: Sequence[float], y: Sequence[float], wx: Sequence[float] | None = None,
                      wy: Sequence[float] | None = None) -> float:
    """W1 distance between speed distributions on log10(Mbps) - unit: decades."""
    return float(stats.wasserstein_distance(np.log10(x), np.log10(y), wx, wy))


def hist_midpoints(edges: np.ndarray) -> np.ndarray:
    lo = np.maximum(edges[:-1], 0.5)
    return np.sqrt(lo * edges[1:])


def wasserstein_binned(hist_a: Sequence[float], hist_b: Sequence[float], edges: np.ndarray) -> float:
    mids = hist_midpoints(edges)
    return wasserstein_log10(mids, mids, np.asarray(hist_a, float) + 1e-12, np.asarray(hist_b, float) + 1e-12)


def ecological_rural_urban_ratio(df: pd.DataFrame, y_col: str, share_col: str = "urban_share",
                                 weight_col: str | None = None, n_boot: int = 500, seed: int = 0) -> dict:
    """Goodman ecological regression: log(speed_region) = a + b * urban_share.

    Implied rural level = a, urban level = a + b  ->  rural/urban ratio = exp(-b). Bootstrap CI over regions.
    """
    d = df[[y_col, share_col] + ([weight_col] if weight_col else [])].dropna()
    y, s = np.log(d[y_col].to_numpy(float)), d[share_col].to_numpy(float)
    w = d[weight_col].to_numpy(float) if weight_col else np.ones(len(d))

    def fit(idx: np.ndarray) -> float:
        X = np.column_stack([np.ones(len(idx)), s[idx]])
        W = w[idx]
        beta = np.linalg.lstsq(X * np.sqrt(W)[:, None], y[idx] * np.sqrt(W), rcond=None)[0]
        return float(beta[1])

    rng = np.random.default_rng(seed)
    b = fit(np.arange(len(d)))
    boots = np.array([fit(rng.integers(0, len(d), len(d))) for _ in range(n_boot)])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"slope": b, "ratio_rural_urban": float(np.exp(-b)), "ratio_ci_low": float(np.exp(-hi)),
            "ratio_ci_high": float(np.exp(-lo)), "n_regions": len(d)}


def direct_rural_urban_ratio(cells: pd.DataFrame, y_col: str, class_col: str = "urban_rural",
                             weight_col: str | None = None) -> float:
    """Ratio of weighted geometric means (Kırsal / Kentsel) when tests carry a rural/urban label."""
    def gm(g: pd.DataFrame) -> float:
        w = g[weight_col] if weight_col else np.ones(len(g))
        return float(np.exp(np.average(np.log(g[y_col]), weights=w)))

    return gm(cells[cells[class_col] == "Kırsal"]) / gm(cells[cells[class_col] == "Kentsel"])


def divergence_report(joined: pd.DataFrame, edges: np.ndarray) -> pd.DataFrame:
    """Per-unit binned KS + Wasserstein between Ookla and NDT histograms."""
    ha = joined[[f"hist_{i}_ookla" for i in range(len(edges) - 1)]].to_numpy(float)
    hb = joined[[f"hist_{i}_ndt" for i in range(len(edges) - 1)]].to_numpy(float)
    rows = []
    for k in range(len(joined)):
        ks = binned_ks(ha[k], hb[k], joined["n_tests_ookla"].iloc[k], joined["n_tests_ndt"].iloc[k])
        rows.append({"ks_d": ks["ks_d"], "ks_p": ks["ks_p"], "wasserstein_log10": wasserstein_binned(ha[k], hb[k], edges)})
    return pd.concat([joined.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
