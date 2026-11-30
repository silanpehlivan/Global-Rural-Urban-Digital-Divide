"""Spatio-temporal join of Ookla and M-Lab NDT.

Key: ``(h3_index, year_quarter)`` when test-level NDT geolocation is available (BigQuery, full mode);
``(region_code, year_quarter)`` / ``(country_code, year_quarter)`` for the public statistics API
(sample mode) - the admin-level join is the coarsest common support of the two sources.
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd

from src.etl.mlab_bq_extractor import HIST_EDGES
from src.utils.logger import get_logger

log = get_logger("spatial.join")


def aggregate_ookla(tiles: pd.DataFrame, keys: Sequence[str], value_col: str = "download_mbps") -> pd.DataFrame:
    """Per-key Ookla summary: test-weighted geometric mean, population-weighted mean, histogram on NDT bins."""
    d = tiles.copy()
    d["_lv"] = np.log(d[value_col])
    if "tile_pop" not in d:
        d["tile_pop"] = np.nan
    rows = []
    for key, g in d.groupby(list(keys), observed=True):
        key = key if isinstance(key, tuple) else (key,)
        w = g["tests"].to_numpy(float)
        hist, _ = np.histogram(g[value_col], bins=HIST_EDGES, weights=w)
        order = np.argsort(g[value_col].to_numpy())
        cw = np.cumsum(w[order]) / w.sum()
        med = float(g[value_col].to_numpy()[order][np.searchsorted(cw, 0.5)])
        pop = g["tile_pop"].to_numpy(float)
        rows.append({**dict(zip(keys, key)), "n_tiles": len(g), "n_tests": int(w.sum()),
                     "geo_mean_mbps": float(np.exp(np.average(g["_lv"], weights=w))),
                     "median_mbps": med,
                     "pop_w_mbps": float(np.nansum(pop * g[value_col]) / np.nansum(pop)) if np.nansum(pop) > 0 else np.nan,
                     "latency_ms": float(np.average(g["latency_ms"], weights=w)),
                     **{f"hist_{i}": float(h) for i, h in enumerate(hist)}})
    return pd.DataFrame(rows)


def aggregate_mlab_tests(tests: pd.DataFrame, keys: Sequence[str], value_col: str = "download_mbps") -> pd.DataFrame:
    """Test-level NDT (BigQuery) -> per-key summary with the same columns as the statistics API."""
    rows = []
    for key, g in tests.groupby(list(keys), observed=True):
        key = key if isinstance(key, tuple) else (key,)
        v = g[value_col].to_numpy(float)
        hist, _ = np.histogram(v, bins=HIST_EDGES)
        rows.append({**dict(zip(keys, key)), "n_tests": len(v), "median_mbps": float(np.median(v)),
                     "geo_mean_mbps": float(np.exp(np.mean(np.log(v)))),
                     "p25_mbps": float(np.percentile(v, 25)), "p75_mbps": float(np.percentile(v, 75)),
                     "min_rtt_median_ms": float(np.median(g["min_rtt_ms"])) if "min_rtt_ms" in g else np.nan,
                     **{f"hist_{i}": int(h) for i, h in enumerate(hist)}})
    return pd.DataFrame(rows)


def join_methods(ookla: pd.DataFrame, ndt: pd.DataFrame, keys: Sequence[str], min_tests: int = 30) -> pd.DataFrame:
    """Inner join on ``keys``; keeps pairs with >= ``min_tests`` on both sides and adds log-ratios."""
    j = ookla.merge(ndt, on=list(keys), suffixes=("_ookla", "_ndt"), how="inner")
    j = j[(j["n_tests_ookla"] >= min_tests) & (j["n_tests_ndt"] >= min_tests)].copy()
    j["log_ratio_median"] = np.log(j["median_mbps_ookla"] / j["median_mbps_ndt"])
    j["log_ratio_geo"] = np.log(j["geo_mean_mbps_ookla"] / j["geo_mean_mbps_ndt"])
    log.info("Method join on %s: %d matched units", "+".join(keys), len(j))
    return j.reset_index(drop=True)


def province_urban_share(tiles_or_cells: pd.DataFrame, region_col: str = "region_code",
                         pop_col: str = "population", class_col: str = "urban_rural") -> pd.DataFrame:
    """Population share living in DEGURBA-urban cells for each region."""
    d = tiles_or_cells
    tot = d.groupby(region_col)[pop_col].sum()
    urb = d[d[class_col] == "Kentsel"].groupby(region_col)[pop_col].sum()
    return pd.DataFrame({"urban_share": (urb / tot).reindex(tot.index).fillna(0.0), "population": tot}).reset_index()
