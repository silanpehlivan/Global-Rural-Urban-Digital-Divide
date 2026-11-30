r"""Distributional inequality of internet speed: weighted Gini and decomposable Theil-T.

Theil-T with population weights ``p_i`` and speed ``x_i`` (mu = weighted mean):

    T = \sum_i (p_i / P) (x_i / mu) ln(x_i / mu)

Group decomposition (rural / urban, or provinces):  T = T_between + T_within

    T_between = \sum_g s_g ln(mu_g / mu),     T_within = \sum_g s_g T_g,
    s_g = P_g mu_g / (P mu)   (group share of total "speed mass").
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd


def _clean(x: Sequence[float], w: Sequence[float] | None) -> tuple[np.ndarray, np.ndarray]:
    x = np.asarray(x, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    m = np.isfinite(x) & np.isfinite(w) & (w > 0) & (x > 0)
    return x[m], w[m]


def gini(x: Sequence[float], w: Sequence[float] | None = None) -> float:
    """Weighted Gini coefficient (area between Lorenz curve and equality line)."""
    x, w = _clean(x, w)
    if len(x) == 0:
        return float("nan")
    o = np.argsort(x)
    x, w = x[o], w[o]
    cw = np.cumsum(w) / w.sum()
    cx = np.cumsum(x * w) / np.sum(x * w)
    cw0 = np.concatenate([[0.0], cw])
    cx0 = np.concatenate([[0.0], cx])
    area = np.sum((cw0[1:] - cw0[:-1]) * (cx0[1:] + cx0[:-1]) / 2)
    return float(1 - 2 * area)


def lorenz_curve(x: Sequence[float], w: Sequence[float] | None = None) -> tuple[np.ndarray, np.ndarray]:
    x, w = _clean(x, w)
    o = np.argsort(x)
    x, w = x[o], w[o]
    return (np.concatenate([[0.0], np.cumsum(w) / w.sum()]),
            np.concatenate([[0.0], np.cumsum(x * w) / np.sum(x * w)]))


def theil_t(x: Sequence[float], w: Sequence[float] | None = None) -> float:
    x, w = _clean(x, w)
    mu = np.sum(w * x) / w.sum()
    r = x / mu
    return float(np.sum(w * r * np.log(r)) / w.sum())


def theil_decomposition(x: Sequence[float], w: Sequence[float] | None, groups: Sequence) -> dict:
    """Between/within decomposition. Returns totals and per-group contributions (sum exactly to T)."""
    x = np.asarray(x, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    g = np.asarray(groups)
    m = np.isfinite(x) & np.isfinite(w) & (w > 0) & (x > 0)
    x, w, g = x[m], w[m], g[m]
    P, mu = w.sum(), np.sum(w * x) / w.sum()
    between = within = 0.0
    parts = []
    for k in pd.unique(g):
        sel = g == k
        Pg = w[sel].sum()
        mug = np.sum(w[sel] * x[sel]) / Pg
        sg = Pg * mug / (P * mu)
        Tg = theil_t(x[sel], w[sel])
        between += sg * np.log(mug / mu)
        within += sg * Tg
        parts.append({"group": k, "pop_share": Pg / P, "mean": mug, "speed_share": sg, "theil_within_group": Tg,
                      "contribution_within": sg * Tg})
    total = theil_t(x, w)
    return {"theil_total": total, "theil_between": float(between), "theil_within": float(within),
            "between_share": float(between / total) if total > 0 else float("nan"),
            "groups": pd.DataFrame(parts)}


def inequality_table(df: pd.DataFrame, value_col: str, weight_col: str, by: Sequence[str],
                     group_col: str = "urban_rural") -> pd.DataFrame:
    """Gini + Theil (with rural/urban decomposition) for each ``by`` group (e.g. country x net type)."""
    rows = []
    for key, d in df.groupby(list(by), observed=True):
        key = key if isinstance(key, tuple) else (key,)
        if len(d) < 10:
            continue
        dec = theil_decomposition(d[value_col], d[weight_col], d[group_col])
        rows.append({**dict(zip(by, key)), "n": len(d), "gini": gini(d[value_col], d[weight_col]),
                     "theil": dec["theil_total"], "theil_between_ru": dec["theil_between"],
                     "theil_within_ru": dec["theil_within"], "between_share": dec["between_share"]})
    return pd.DataFrame(rows)
