r"""Consistency of TR-DDI with official BTK infrastructure indicators + spatial autocorrelation.

* Spearman / Pearson correlation between TR-DDI and BTK indicators (fixed broadband per 100, fiber
  share, fiber km per 10 000 people, ...). Expectation: negative (more infrastructure -> smaller divide).
* Global Moran's I (queen contiguity, row-standardised, 9 999 permutations) and Local Moran's I (LISA,
  conditional permutation) for TR-DDI.
* **Last-mile bottleneck**: provinces whose official infrastructure looks strong (BTK infra index in the
  top tercile) but whose measured divide is also high (TR-DDI top tercile), plus provinces with a large
  positive residual in DDI ~ infra (z > 1).

    I = (n / S_0) * (z' W z) / (z' z),   I_i = (z_i / m_2) * \sum_j w_ij z_j
"""
from __future__ import annotations

import warnings
from typing import Sequence

import numpy as np
import pandas as pd
from scipy import stats

INFRA_COLS: list[str] = ["sabit_genisbant_100", "fiber_payi", "fiber_km_10bin_kisi"]


def queen_weights(gdf, id_col: str = "il_kodu") -> tuple[np.ndarray, list[int]]:
    """Row-standardised queen-contiguity matrix from polygons (shared boundary or vertex)."""
    g = gdf.reset_index(drop=True)
    with warnings.catch_warnings():          # tiny degree buffer closes GADM sliver gaps on purpose
        warnings.simplefilter("ignore", UserWarning)
        geoms = g.geometry.buffer(1e-6)
    n = len(g)
    W = np.zeros((n, n))
    sidx = geoms.sindex
    for i, geom in enumerate(geoms):
        for j in sidx.query(geom, predicate="intersects"):
            if i != j:
                W[i, j] = 1.0
    rs = W.sum(axis=1, keepdims=True)
    W = np.divide(W, rs, out=np.zeros_like(W), where=rs > 0)
    return W, g[id_col].tolist()


def knn_weights(lat: np.ndarray, lon: np.ndarray, k: int = 5) -> np.ndarray:
    from src.utils.geo_utils import haversine_km

    n = len(lat)
    D = haversine_km(lat[:, None], lon[:, None], lat[None, :], lon[None, :])
    np.fill_diagonal(D, np.inf)
    W = np.zeros((n, n))
    for i in range(n):
        W[i, np.argsort(D[i])[:k]] = 1.0 / k
    return W


def morans_i(y: Sequence[float], W: np.ndarray, permutations: int = 9999, seed: int = 0) -> dict:
    y = np.asarray(y, float)
    z = y - y.mean()
    n, s0 = len(y), W.sum()
    I = n / s0 * (z @ W @ z) / (z @ z)
    rng = np.random.default_rng(seed)
    sims = np.empty(permutations)
    for k in range(permutations):
        zp = rng.permutation(z)
        sims[k] = n / s0 * (zp @ W @ zp) / (zp @ zp)
    p = (np.sum(np.abs(sims - sims.mean()) >= abs(I - sims.mean())) + 1) / (permutations + 1)
    return {"I": float(I), "expected_I": -1 / (n - 1), "z_sim": float((I - sims.mean()) / sims.std()),
            "p_sim": float(p), "permutations": permutations}


def local_morans(y: Sequence[float], W: np.ndarray, permutations: int = 999, alpha: float = 0.05,
                 seed: int = 0) -> pd.DataFrame:
    """LISA with conditional permutation pseudo p-values and HH/LL/HL/LH quadrants."""
    y = np.asarray(y, float)
    z = (y - y.mean()) / y.std()
    n = len(y)
    lag = W @ z
    Ii = z * lag
    rng = np.random.default_rng(seed)
    p = np.empty(n)
    for i in range(n):
        nb = np.flatnonzero(W[i] > 0)
        others = np.delete(np.arange(n), i)
        k = len(nb)
        if k == 0:
            p[i] = 1.0
            continue
        draws = others[np.argsort(rng.random((permutations, n - 1)), axis=1)[:, :k]]
        sim = z[i] * (W[i, nb][None, :] * z[draws]).sum(axis=1)
        larger = np.sum(sim >= Ii[i]) if Ii[i] >= 0 else np.sum(sim <= Ii[i])
        p[i] = (larger + 1) / (permutations + 1)
    quad = np.where(z > 0, np.where(lag > 0, "HH", "HL"), np.where(lag > 0, "LH", "LL"))
    label = np.where(p < alpha, quad, "Anlamsız")
    return pd.DataFrame({"local_I": Ii, "lag_z": lag, "z": z, "p_sim": p, "lisa": label})


def correlation_table(df: pd.DataFrame, target: str, cols: Sequence[str]) -> pd.DataFrame:
    rows = []
    for c in cols:
        d = df[[target, c]].dropna()
        sp = stats.spearmanr(d[target], d[c])
        pe = stats.pearsonr(d[target], d[c])
        rows.append({"btk_gosterge": c, "n": len(d), "spearman_rho": float(sp.statistic), "spearman_p": float(sp.pvalue),
                     "pearson_r": float(pe.statistic), "pearson_p": float(pe.pvalue)})
    return pd.DataFrame(rows)


def last_mile_bottlenecks(df: pd.DataFrame, ddi_col: str = "tr_ddi", infra_cols: Sequence[str] = INFRA_COLS) -> pd.DataFrame:
    d = df.copy()
    z = (d[list(infra_cols)] - d[list(infra_cols)].mean()) / d[list(infra_cols)].std(ddof=0)
    d["btk_altyapi_endeksi"] = z.mean(axis=1)
    slope, intercept, *_ = stats.linregress(d["btk_altyapi_endeksi"], d[ddi_col])
    resid = d[ddi_col] - (intercept + slope * d["btk_altyapi_endeksi"])
    d["ddi_artik_z"] = (resid - resid.mean()) / resid.std(ddof=0)
    hi_infra = d["btk_altyapi_endeksi"] >= d["btk_altyapi_endeksi"].quantile(2 / 3)
    hi_ddi = d[ddi_col] >= d[ddi_col].quantile(2 / 3)
    d["son_km_tercile"] = hi_infra & hi_ddi
    d["son_km_artik"] = d["ddi_artik_z"] > 1.0
    d["son_km_darbogazi"] = d["son_km_tercile"] | (d["son_km_artik"] & (d["btk_altyapi_endeksi"] > 0))
    return d
