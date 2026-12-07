r"""Longitudinal layer: is the rural-urban gap closing between 2019Q1 and the latest quarter?

* **Trend test** - OLS of log(rural/urban ratio) on time with Newey-West (HAC) errors; a positive slope
  means the ratio rises towards 1 (gap narrowing). Reported as % change of the ratio per year.
* **Rural vs urban growth** - compound annual growth rate (CAGR) of the population-weighted speeds.
* **sigma-convergence** - cross-province dispersion SD(log speed) per quarter, with its own trend.
* **beta-convergence** - growth_i = a + b * log(v_i, start); b < 0 means lagging provinces catch up;
  half-life = ln 2 / -ln(1 + b T) / T  (Barro & Sala-i-Martin 1992 discrete form).
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.utils.config import parse_quarter


def quarter_time(yq: str) -> float:
    y, q = parse_quarter(yq)
    return y + (q - 1) / 4.0


def trend_test(series: pd.DataFrame, value_col: str, time_col: str = "year_quarter", log: bool = True,
               maxlags: int = 2) -> dict:
    d = series[[time_col, value_col]].dropna().copy()
    if len(d) < 4:
        return {"n": len(d), "slope_per_year": np.nan, "p_value": np.nan}
    t = d[time_col].map(quarter_time).to_numpy()
    y = np.log(d[value_col].to_numpy(float)) if log else d[value_col].to_numpy(float)
    X = sm.add_constant(t - t.min())
    fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": maxlags})
    b, p = float(fit.params[1]), float(fit.pvalues[1])
    lo, hi = (float(v) for v in fit.conf_int()[1])
    return {"n": int(len(d)), "slope_per_year": b, "p_value": p, "ci_low": lo, "ci_high": hi,
            "pct_change_per_year": float((np.exp(b) - 1) * 100) if log else np.nan,
            "first": float(np.exp(y[0]) if log else y[0]), "last": float(np.exp(y[-1]) if log else y[-1]),
            "r2": float(fit.rsquared)}


def cagr(start: float, end: float, years: float) -> float:
    return float((end / start) ** (1 / years) - 1) if start > 0 and years > 0 else float("nan")


def country_convergence(panel: pd.DataFrame, ratio_col: str = "oran") -> pd.DataFrame:
    """One row per (country, net_type): ratio trend + rural/urban CAGR."""
    rows = []
    for (cc, nt), g in panel.groupby(["country_code", "net_type"]):
        g = g.sort_values("year_quarter", key=lambda s: s.map(quarter_time))
        tr = trend_test(g, ratio_col)
        years = quarter_time(g["year_quarter"].iloc[-1]) - quarter_time(g["year_quarter"].iloc[0])
        rows.append({"country_code": cc, "net_type": nt, "first_quarter": g["year_quarter"].iloc[0],
                     "last_quarter": g["year_quarter"].iloc[-1], "n_quarters": tr["n"],
                     "ratio_first": tr.get("first"), "ratio_last": tr.get("last"),
                     "ratio_trend_pct_per_year": tr.get("pct_change_per_year"), "trend_p": tr.get("p_value"),
                     "trend_ci_low": tr.get("ci_low"), "trend_ci_high": tr.get("ci_high"),
                     "rural_cagr_pct": cagr(g["kirsal_mbps"].iloc[0], g["kirsal_mbps"].iloc[-1], years) * 100,
                     "urban_cagr_pct": cagr(g["kentsel_mbps"].iloc[0], g["kentsel_mbps"].iloc[-1], years) * 100,
                     "verdict": ("Yakınsama (uçurum daralıyor)" if tr.get("p_value", 1) < 0.05 and tr["slope_per_year"] > 0
                                 else "Iraksama (uçurum açılıyor)" if tr.get("p_value", 1) < 0.05 and tr["slope_per_year"] < 0
                                 else "Anlamlı eğilim yok")})
    return pd.DataFrame(rows)


def sigma_convergence(prov: pd.DataFrame, value_col: str, group_col: str = "il_kodu",
                      time_col: str = "year_quarter") -> tuple[pd.DataFrame, dict]:
    sd = prov.groupby(time_col)[value_col].apply(lambda s: float(np.std(np.log(s.dropna()), ddof=1))).reset_index(
        name="sd_log")
    sd = sd.sort_values(time_col, key=lambda s: s.map(quarter_time)).reset_index(drop=True)
    tr = trend_test(sd, "sd_log", time_col, log=False)
    tr["verdict"] = ("sigma-yakınsama (iller arası dağılım daralıyor)" if tr.get("p_value", 1) < 0.05 and tr["slope_per_year"] < 0
                     else "sigma-ıraksama" if tr.get("p_value", 1) < 0.05 else "Anlamlı eğilim yok")
    return sd, tr


def beta_convergence(prov: pd.DataFrame, value_col: str, start: str, end: str, group_col: str = "il_kodu",
                     time_col: str = "year_quarter") -> dict:
    a = prov[prov[time_col] == start].set_index(group_col)[value_col]
    b = prov[prov[time_col] == end].set_index(group_col)[value_col]
    d = pd.concat([a.rename("v0"), b.rename("v1")], axis=1).dropna()
    d = d[(d["v0"] > 0) & (d["v1"] > 0)]
    T = quarter_time(end) - quarter_time(start)
    g = (np.log(d["v1"]) - np.log(d["v0"])) / T
    fit = sm.OLS(g.to_numpy(), sm.add_constant(np.log(d["v0"].to_numpy()))).fit(cov_type="HC1")
    beta, p = float(fit.params[1]), float(fit.pvalues[1])
    lam = -np.log(1 + beta * T) / T if 1 + beta * T > 0 else np.nan
    return {"start": start, "end": end, "years": T, "n": int(len(d)), "beta": beta, "p_value": p,
            "ci_low": float(fit.conf_int()[1][0]), "ci_high": float(fit.conf_int()[1][1]), "r2": float(fit.rsquared),
            "half_life_years": float(np.log(2) / lam) if lam and lam > 0 else None,
            "verdict": "beta-yakınsama (geride kalan iller daha hızlı büyüyor)" if beta < 0 and p < 0.05
            else "beta-ıraksama" if beta > 0 and p < 0.05 else "Anlamlı yakınsama yok"}


def panel_long(frames: Sequence[pd.DataFrame]) -> pd.DataFrame:
    out = pd.concat(list(frames), ignore_index=True)
    return out.sort_values(["country_code", "net_type", "year_quarter"],
                           key=lambda s: s.map(quarter_time) if s.name == "year_quarter" else s).reset_index(drop=True)
