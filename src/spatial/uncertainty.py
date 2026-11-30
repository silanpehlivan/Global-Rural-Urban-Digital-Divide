r"""Uncertainty for low-test tiles: Empirical-Bayes shrinkage and bootstrap confidence intervals.

Model on the log scale for tile ``i`` in stratum ``s`` (e.g. country x urban/rural x net type):

    y_i | theta_i ~ N(theta_i, sigma_s^2 / n_i),   theta_i ~ N(mu_s, tau_s^2)

with ``n_i`` = number of tests. Moments: Var(y_i) = tau^2 + sigma^2 / n_i, so regressing the
squared deviations (y_i - mu)^2 on 1/n_i (weighted least squares) estimates tau^2 (intercept)
and sigma^2 (slope). Posterior (James-Stein / Morris 1983):

    B_i = (sigma^2/n_i) / (sigma^2/n_i + tau^2)
    theta_i^EB = (1 - B_i) y_i + B_i mu_s,     Var_post = (1 - B_i) sigma^2 / n_i
"""
from __future__ import annotations

from typing import Callable, Sequence

import numpy as np
import pandas as pd
from scipy import stats

from src.utils.logger import get_logger

log = get_logger("spatial.uncertainty")


def variance_components(y: np.ndarray, n: np.ndarray, weights: np.ndarray | None = None) -> tuple[float, float, float]:
    """Method-of-moments (mu, tau2, sigma2) from tile log-speeds ``y`` with ``n`` tests each."""
    y, n = np.asarray(y, float), np.asarray(n, float)
    w = np.asarray(weights, float) if weights is not None else n
    mu = float(np.average(y, weights=w))
    sq = (y - mu) ** 2
    X = np.column_stack([np.ones_like(n), 1.0 / n])
    # weight ~ 1/Var(sq) ~ 1/(tau2 + sigma2/n)^2 ; iterate twice from OLS start
    beta = np.linalg.lstsq(X, sq, rcond=None)[0]
    for _ in range(3):
        v = np.clip(beta[0] + beta[1] / n, 1e-6, None)
        sw = 1.0 / v
        beta = np.linalg.lstsq(X * np.sqrt(sw)[:, None], sq * np.sqrt(sw), rcond=None)[0]
    tau2 = float(max(beta[0], 1e-6))
    sigma2 = float(max(beta[1], 1e-6))
    return mu, tau2, sigma2


def empirical_bayes_shrink(df: pd.DataFrame, value_col: str = "download_mbps", n_col: str = "tests",
                           group_cols: Sequence[str] = ("urban_rural",), ci: float = 0.95,
                           min_tests_reliable: int = 10, min_group_size: int = 30) -> pd.DataFrame:
    """Add EB-shrunk speed, shrinkage factor, posterior CI (Mbps) and raw CI to every tile."""
    out = df.copy()
    z = stats.norm.ppf(0.5 + ci / 2)
    out["_y"] = np.log(out[value_col].to_numpy(float))
    cols = {k: np.full(len(out), np.nan) for k in ("eb_log", "shrink_B", "post_sd", "raw_sd", "mu_s", "tau2_s", "sigma2_s")}
    pos = pd.RangeIndex(len(out))
    global_comp = variance_components(out["_y"].to_numpy(), out[n_col].to_numpy())
    groups = out.groupby(list(group_cols), observed=True).indices if group_cols else {"all": np.arange(len(out))}
    for _, idx in groups.items():
        idx = pos[idx].to_numpy()
        y, n = out["_y"].to_numpy()[idx], out[n_col].to_numpy(float)[idx]
        mu, tau2, sigma2 = variance_components(y, n) if len(idx) >= min_group_size else global_comp
        se2 = sigma2 / n
        B = se2 / (se2 + tau2)
        cols["eb_log"][idx] = (1 - B) * y + B * mu
        cols["shrink_B"][idx] = B
        cols["post_sd"][idx] = np.sqrt((1 - B) * se2)
        cols["raw_sd"][idx] = np.sqrt(se2)
        cols["mu_s"][idx], cols["tau2_s"][idx], cols["sigma2_s"][idx] = mu, tau2, sigma2
    for k, v in cols.items():
        out[k] = v
    out["eb_mbps"] = np.exp(out["eb_log"])
    out["eb_ci_low"] = np.exp(out["eb_log"] - z * out["post_sd"])
    out["eb_ci_high"] = np.exp(out["eb_log"] + z * out["post_sd"])
    out["raw_ci_low"] = np.exp(out["_y"] - z * out["raw_sd"])
    out["raw_ci_high"] = np.exp(out["_y"] + z * out["raw_sd"])
    out["ci_rel_width"] = (out["eb_ci_high"] - out["eb_ci_low"]) / out["eb_mbps"]
    out["reliable"] = out[n_col] >= min_tests_reliable
    return out.drop(columns="_y")


def bootstrap_ci(values: Sequence[float], weights: Sequence[float] | None = None,
                 stat: Callable[[np.ndarray, np.ndarray], float] | None = None, n_boot: int = 1000,
                 ci: float = 0.95, seed: int = 0) -> tuple[float, float, float]:
    """Percentile bootstrap CI of a weighted statistic (default: weighted mean). Returns (est, lo, hi)."""
    v = np.asarray(values, float)
    w = np.ones_like(v) if weights is None else np.asarray(weights, float)
    stat = stat or (lambda a, b: float(np.sum(a * b) / np.sum(b)))
    rng = np.random.default_rng(seed)
    est = stat(v, w)
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    boots = np.array([stat(v[i], w[i]) for i in idx])
    a = (1 - ci) / 2
    lo, hi = np.quantile(boots, [a, 1 - a])
    return float(est), float(lo), float(hi)


def bootstrap_gap(df: pd.DataFrame, value_col: str, weight_col: str, class_col: str = "urban_rural",
                  rural: str = "Kırsal", urban: str = "Kentsel", n_boot: int = 1000, ci: float = 0.95,
                  seed: int = 0, cluster_col: str | None = None) -> dict:
    """Rural/urban ratio of weighted means with a (cluster) bootstrap CI.

    With ``cluster_col`` (e.g. H3 res-4 block) whole clusters are resampled, respecting spatial dependence.
    """
    rng = np.random.default_rng(seed)
    d = df[[value_col, weight_col, class_col] + ([cluster_col] if cluster_col else [])].dropna()

    def ratio(x: pd.DataFrame) -> float:
        r, u = x[x[class_col] == rural], x[x[class_col] == urban]
        if r.empty or u.empty:
            return np.nan
        return float(np.average(r[value_col], weights=r[weight_col]) / np.average(u[value_col], weights=u[weight_col]))

    est = ratio(d)
    # Vectorised (cluster) bootstrap on sufficient statistics: per cluster, sum(w*v) and sum(w) by class.
    cl = d[cluster_col].to_numpy() if cluster_col else np.arange(len(d))
    codes, uniq = pd.factorize(cl)
    k = len(uniq)
    wv = (d[value_col] * d[weight_col]).to_numpy(float)
    w = d[weight_col].to_numpy(float)
    is_r = (d[class_col] == rural).to_numpy()
    is_u = (d[class_col] == urban).to_numpy()
    S = np.zeros((k, 4))
    np.add.at(S[:, 0], codes[is_r], wv[is_r])
    np.add.at(S[:, 1], codes[is_r], w[is_r])
    np.add.at(S[:, 2], codes[is_u], wv[is_u])
    np.add.at(S[:, 3], codes[is_u], w[is_u])
    boots = np.empty(n_boot)
    chunk = max(1, int(2e7 // max(k, 1)))
    for start in range(0, n_boot, chunk):
        b = min(chunk, n_boot - start)
        counts = rng.multinomial(k, np.full(k, 1.0 / k), size=b).astype(float)
        T = counts @ S
        with np.errstate(divide="ignore", invalid="ignore"):
            boots[start:start + b] = (T[:, 0] / T[:, 1]) / (T[:, 2] / T[:, 3])
    a = (1 - ci) / 2
    lo, hi = np.nanquantile(boots, [a, 1 - a])
    return {"ratio": est, "ci_low": float(lo), "ci_high": float(hi), "gap_pct": (1 - est) * 100,
            "n_boot": n_boot, "cluster": cluster_col or "tile"}


def cell_uncertainty(tiles_eb: pd.DataFrame, cell_col: str) -> pd.DataFrame:
    """H3-cell summary of tile-level uncertainty (for the uncertainty map layer)."""
    g = tiles_eb.groupby(cell_col).agg(tests=("tests", "sum"), n_tiles=("tests", "size"),
                                       mean_shrink=("shrink_B", "mean"), ci_rel_width=("ci_rel_width", "median"),
                                       share_unreliable=("reliable", lambda s: 1 - s.mean()))
    return g.reset_index()
