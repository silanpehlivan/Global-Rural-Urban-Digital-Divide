r"""Selection-bias engine: is "rural internet is slow" an artefact of who runs speed tests?

Unit of analysis: every *populated* H3 cell (WorldPop > 0). A cell is **selected** (S=1) when it
has at least one Ookla test in the quarter; its speed y = log(Mbps) is observed only then.

1. **Naive**       - Ookla-style test-weighted mean over observed cells (what headlines use).
2. **Pop-weighted** - population-weighted mean over observed cells (eq. 1, still S=1 only).
3. **IPW**         - observed cells re-weighted by w_i = P_i / \hat e(X_i), \hat e = Pr(S=1|X) (logit);
                     corrects selection on *observables*.
4. **Heckman**     - probit selection equation + inverse Mills ratio
                     \lambda_i = \phi(Z_i\gamma)/\Phi(Z_i\gamma) in the speed equation; the IMR
                     coefficient estimates \rho\sigma_\epsilon (selection on *unobservables*).
                     Exclusion restriction: log population (test *exposure*) enters selection only.
                     E[y*|X] = X\beta is then predicted for *all* populated cells.

``frustration_test`` checks the mechanism directly: do cells whose speed is lower than their
covariates predict generate more tests per device ("people test when the line is bad")?
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from src.utils.logger import get_logger

log = get_logger("models.selection")

SEL_FEATURES: list[str] = ["log_pop", "log_ntl", "log_road", "slope", "urban"]
OUT_FEATURES: list[str] = ["urban", "log_ntl", "log_road", "slope", "elev_km"]


@dataclass
class SelectionAnalysis:
    table: pd.DataFrame
    heckman: dict
    propensity_auc: float
    frustration: dict
    cell_predictions: pd.DataFrame = field(repr=False, default_factory=pd.DataFrame)


# --------------------------------------------------------------------------- building blocks
def _std(df: pd.DataFrame, cols: Sequence[str]) -> pd.DataFrame:
    x = df[list(cols)].astype(float)
    sd = x.std(ddof=0).replace(0, 1.0)
    return (x - x.mean()) / sd


def fit_propensity(df: pd.DataFrame, features: Sequence[str] = SEL_FEATURES, clip: float = 0.01) -> tuple[np.ndarray, float]:
    """Logistic propensity Pr(S=1 | X); returns clipped e-hat and in-sample AUC."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score

    X = _std(df, features).to_numpy()
    s = df["observed"].to_numpy(int)
    m = LogisticRegression(C=10.0, max_iter=2000).fit(X, s)
    e = m.predict_proba(X)[:, 1]
    return np.clip(e, clip, 1 - clip), float(roc_auc_score(s, e))


def class_geo_means(y: np.ndarray, w: np.ndarray, urban: np.ndarray) -> dict:
    """Weighted geometric means (Mbps) for rural (urban==0) and urban (urban==1) and their ratio."""
    def gm(mask: np.ndarray) -> float:
        return float(np.exp(np.sum(y[mask] * w[mask]) / np.sum(w[mask]))) if mask.any() and w[mask].sum() > 0 else np.nan

    r, u = gm(urban == 0), gm(urban == 1)
    return {"rural_mbps": r, "urban_mbps": u, "ratio": r / u, "gap_pct": (1 - r / u) * 100}


def heckman_two_step(df: pd.DataFrame, sel_features: Sequence[str] = SEL_FEATURES,
                     out_features: Sequence[str] = OUT_FEATURES, y_col: str = "log_speed") -> dict:
    """Heckman (1979) two-step estimator. Returns coefficients, rho, sigma and E[y*|X] for all rows."""
    Z = sm.add_constant(df[list(sel_features)].astype(float), has_constant="add")
    s = df["observed"].to_numpy(int)
    probit = sm.Probit(s, Z).fit(disp=0, maxiter=200)
    zg = Z.to_numpy() @ probit.params.to_numpy()
    imr = stats.norm.pdf(zg) / np.clip(stats.norm.cdf(zg), 1e-10, None)
    obs = s == 1
    X_all = sm.add_constant(df[list(out_features)].astype(float), has_constant="add")
    X = X_all.loc[obs].copy()
    X["imr"] = imr[obs]
    y = df.loc[obs, y_col].to_numpy(float)
    ols = sm.OLS(y, X).fit()
    b_l = float(ols.params["imr"])
    delta = imr[obs] * (imr[obs] + zg[obs])
    sigma2 = float(ols.ssr / obs.sum() + b_l ** 2 * delta.mean())
    sigma = float(np.sqrt(max(sigma2, 1e-12)))
    rho = float(np.clip(b_l / sigma, -1, 1))
    beta = ols.params.drop("imr")
    pred = X_all.to_numpy() @ beta.to_numpy()
    return {"beta": beta.to_dict(), "gamma": probit.params.to_dict(), "lambda_coef": b_l,
            "lambda_se_naive": float(ols.bse["imr"]), "lambda_p_naive": float(ols.pvalues["imr"]),
            "rho": rho, "sigma": sigma, "rho_sigma": b_l, "pred_all": pred, "imr": imr,
            "probit_pseudo_r2": float(probit.prsquared), "n_obs": int(obs.sum()), "n_total": len(df)}


def frustration_test(df: pd.DataFrame, out_features: Sequence[str] = OUT_FEATURES) -> dict:
    """Regress log(tests/device) on the speed residual (speed relative to covariate expectation).

    beta < 0 and significant => slower-than-expected lines generate more tests => test-weighted
    averages are pulled down where problems are common (selection on the outcome).
    """
    d = df[df["observed"] == 1].copy()
    X = sm.add_constant(d[list(out_features)].astype(float), has_constant="add")
    d["speed_resid"] = sm.OLS(d["log_speed"], X).fit().resid
    d["log_tests_per_device"] = np.log(d["tests"] / d["devices"].clip(lower=1))
    Xf = sm.add_constant(d[["speed_resid", "log_pop", "urban"]].astype(float), has_constant="add")
    fit = sm.OLS(d["log_tests_per_device"], Xf).fit(cov_type="HC1")
    return {"beta_speed_resid": float(fit.params["speed_resid"]), "se": float(fit.bse["speed_resid"]),
            "p_value": float(fit.pvalues["speed_resid"]), "n": int(len(d)),
            "interpretation": ("Yavaş bağlantılar daha çok test ediyor (sonuca bağlı seçim)"
                               if fit.params["speed_resid"] < 0 and fit.pvalues["speed_resid"] < 0.05
                               else "Yavaşlığa bağlı aşırı test kanıtı yok")}


# --------------------------------------------------------------------------- orchestration
def _estimates(df: pd.DataFrame, e_hat: np.ndarray, heck: dict) -> dict[str, dict]:
    obs = df["observed"].to_numpy() == 1
    y = df["log_speed"].to_numpy(float)
    urban = df["urban"].to_numpy(int)
    pop = df["population"].to_numpy(float)
    tests = df["tests"].to_numpy(float)
    ipw = pop / e_hat
    cap = np.quantile(ipw[obs], 0.99)
    return {
        "Naif (test ağırlıklı, testli hücreler)": class_geo_means(y[obs], tests[obs], urban[obs]),
        "Nüfus ağırlıklı (testli hücreler)": class_geo_means(y[obs], pop[obs], urban[obs]),
        "IPW (nüfus × 1/ê, gözlenenlere göre)": class_geo_means(y[obs], np.minimum(ipw[obs], cap), urban[obs]),
        "Heckman (tüm nüfuslu hücreler, E[y*|X])": class_geo_means(heck["pred_all"], pop, urban),
    }


def analyse_selection(cells: pd.DataFrame, n_boot: int = 200, block_col: str = "block", seed: int = 0,
                      sel_features: Sequence[str] = SEL_FEATURES, out_features: Sequence[str] = OUT_FEATURES
                      ) -> SelectionAnalysis:
    """Full comparison table with cluster-bootstrap (spatial block) CIs and the Heckman lambda test."""
    df = cells.reset_index(drop=True)
    e_hat, auc = fit_propensity(df, sel_features)
    heck = heckman_two_step(df, sel_features, out_features)
    point = _estimates(df, e_hat, heck)

    rng = np.random.default_rng(seed)
    blocks = df[block_col].to_numpy()
    uniq = pd.unique(blocks)
    idx_by_block = {b: np.flatnonzero(blocks == b) for b in uniq}
    boot_ratio: dict[str, list[float]] = {k: [] for k in point}
    boot_lambda: list[float] = []
    for _ in range(n_boot):
        pick = rng.choice(uniq, len(uniq), replace=True)
        idx = np.concatenate([idx_by_block[b] for b in pick])
        bd = df.iloc[idx].reset_index(drop=True)
        if bd["observed"].nunique() < 2 or bd["urban"].nunique() < 2:
            continue
        try:
            be, _ = fit_propensity(bd, sel_features)
            bh = heckman_two_step(bd, sel_features, out_features)
        except (np.linalg.LinAlgError, ValueError):
            continue
        for k, v in _estimates(bd, be, bh).items():
            boot_ratio[k].append(v["ratio"])
        boot_lambda.append(bh["lambda_coef"])

    rows = []
    naive_gap = point["Naif (test ağırlıklı, testli hücreler)"]["gap_pct"]
    for k, v in point.items():
        lo, hi = np.nanpercentile(boot_ratio[k], [2.5, 97.5]) if boot_ratio[k] else (np.nan, np.nan)
        rows.append({"yontem": k, "kirsal_mbps": v["rural_mbps"], "kentsel_mbps": v["urban_mbps"],
                     "oran_kirsal_kentsel": v["ratio"], "oran_ci_low": lo, "oran_ci_high": hi,
                     "ucurum_yuzde": v["gap_pct"],
                     "naif_ucuruma_gore_yanlilik_payi_yuzde": (naive_gap - v["gap_pct"]) / naive_gap * 100
                     if naive_gap else np.nan})
    se_l = float(np.nanstd(boot_lambda, ddof=1)) if len(boot_lambda) > 2 else np.nan
    z = heck["lambda_coef"] / se_l if se_l and np.isfinite(se_l) else np.nan
    heck_out = {k: v for k, v in heck.items() if k not in ("pred_all", "imr")}
    heck_out.update({"lambda_se_bootstrap": se_l, "lambda_p_bootstrap": float(2 * stats.norm.sf(abs(z))) if np.isfinite(z) else np.nan,
                     "n_boot_ok": len(boot_lambda)})
    preds = df[["h3", "population", "urban", "observed"]].assign(e_hat=e_hat, heckman_log_speed=heck["pred_all"],
                                                                 heckman_mbps=np.exp(heck["pred_all"]))
    log.info("Selection analysis: AUC=%.3f, rho=%.3f, lambda=%.3f (boot p=%.3g)", auc, heck["rho"],
             heck["lambda_coef"], heck_out["lambda_p_bootstrap"])
    return SelectionAnalysis(pd.DataFrame(rows), heck_out, auc, frustration_test(df, out_features), preds)


def simulate_selection(n: int = 20000, rho: float = -0.6, seed: int = 0) -> tuple[pd.DataFrame, dict]:
    """Synthetic world with known truth (used by recovery tests and the methods notebook)."""
    rng = np.random.default_rng(seed)
    urban = (rng.random(n) < 0.3).astype(int)
    log_pop = rng.normal(3 + 2.5 * urban, 1.0)
    log_ntl = 0.6 * urban + 0.3 * (log_pop - 3) + rng.normal(0, 0.5, n)
    log_road = 0.4 * urban + rng.normal(0, 0.6, n)
    slope = np.abs(rng.normal(5 - 2 * urban, 3))
    elev_km = np.abs(rng.normal(1.0 - 0.3 * urban, 0.4))
    u, v = rng.multivariate_normal([0, 0], [[0.36, rho * 0.6], [rho * 0.6, 1.0]], n).T
    y_star = 3.0 + 0.5 * urban + 0.3 * log_ntl + 0.1 * log_road - 0.02 * slope - 0.1 * elev_km + u
    s = (-2.2 + 0.7 * log_pop + 0.4 * urban + 0.2 * log_ntl - 0.02 * slope + v > 0).astype(int)
    pop = np.exp(log_pop)
    tests = np.where(s == 1, rng.poisson(2 + pop / 50) + 1, 0)
    df = pd.DataFrame({"h3": [f"c{i}" for i in range(n)], "urban": urban, "log_pop": log_pop, "log_ntl": log_ntl,
                       "log_road": log_road, "slope": slope, "elev_km": elev_km, "population": pop,
                       "observed": s, "log_speed": np.where(s == 1, y_star, np.nan), "tests": tests,
                       "devices": np.maximum(tests // 2, 1), "block": rng.integers(0, 200, n)})
    truth = class_geo_means(y_star, pop, urban)
    return df, truth
