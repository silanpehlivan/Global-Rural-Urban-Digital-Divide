r"""Selection-bias engine: is "rural internet is slow" an artefact of who runs speed tests?

Unit of analysis: every *populated* H3 cell (WorldPop > 0). A cell is **selected** (S=1) when it
has at least one Ookla test in the quarter; its speed y = log(Mbps) is observed only then.

1. **Naive**       - Ookla-style test-weighted mean over observed cells (what headlines use).
2. **Pop-weighted** - population-weighted mean over observed cells (eq. 1, still S=1 only).
3. **IPW**         - observed cells re-weighted by w_i = P_i / \hat e(X_i), \hat e = Pr(S=1|X) (logit);
                     corrects selection on *observables*.
4. **AIPW**        - doubly robust (Robins, Rotnitzky & Zhao 1994): cross-fitted outcome model m(X)
                     (gradient boosting) + propensity e(X); consistent if *either* model is right:
                     psi_i = m(X_i) + S_i / e(X_i) * (y_i - m(X_i)).
5. **Heckman**     - probit selection equation + inverse Mills ratio
                     \lambda_i = \phi(Z_i\gamma)/\Phi(Z_i\gamma) in the speed equation; the IMR
                     coefficient estimates \rho\sigma_\epsilon (selection on *unobservables*).
                     Exclusion restriction: log population (test *exposure*) enters selection only.
                     E[y*|X] = X\beta is then predicted for *all* populated cells.

``sensitivity_analysis`` asks how strong *unobserved* confounding would have to be to overturn the result:
(a) delta-adjustment (pattern-mixture / MNAR tipping point): untested cells differ from their MAR prediction by
    delta on the log scale; (b) a rho-grid for the Heckman selection correlation.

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
    sensitivity: dict = field(default_factory=dict)
    aipw: dict = field(default_factory=dict)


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


def aipw_psi(df: pd.DataFrame, features: Sequence[str], block_col: str = "block", n_folds: int = 3,
             trim: float = 0.02, seed: int = 0) -> dict:
    """Cross-fitted AIPW pseudo-outcomes. Folds are spatial blocks, so nuisance models never see the cell's block.

    Returns psi (log scale, one per populated cell), out-of-fold m(X) and e(X), and overlap diagnostics.
    """
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import LogisticRegression

    d = df.reset_index(drop=True)
    X = _std(d, features).to_numpy()
    s = d["observed"].to_numpy(int)
    y = d["log_speed"].fillna(0).to_numpy(float)
    blocks = pd.factorize(d[block_col])[0]
    rng = np.random.default_rng(seed)
    fold_of_block = rng.permutation(np.arange(blocks.max() + 1) % n_folds)
    fold = fold_of_block[blocks]
    m = np.zeros(len(d))
    e = np.zeros(len(d))
    for k in range(n_folds):
        tr, te = fold != k, fold == k
        prop = LogisticRegression(C=10.0, max_iter=2000).fit(X[tr], s[tr])
        e[te] = prop.predict_proba(X[te])[:, 1]
        obs_tr = tr & (s == 1)
        reg = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.06, l2_regularization=1.0,
                                            random_state=seed).fit(X[obs_tr], y[obs_tr])
        m[te] = reg.predict(X[te])
    e_c = np.clip(e, trim, 1 - trim)
    psi = m + s / e_c * (y - m)
    return {"psi": psi, "m": m, "e": e, "trimmed_share": float(((e < trim) | (e > 1 - trim)).mean()),
            "outcome_r2_oof": float(1 - np.mean((y[s == 1] - m[s == 1]) ** 2) / np.var(y[s == 1]))}


def _ratio_from_psi(psi: np.ndarray, pop: np.ndarray, urban: np.ndarray) -> dict:
    return class_geo_means(psi, pop, urban)


def sensitivity_analysis(df: pd.DataFrame, m_oof: np.ndarray, heck: dict, sel_features: Sequence[str] = SEL_FEATURES,
                         out_features: Sequence[str] = OUT_FEATURES,
                         deltas: Sequence[float] | None = None, rhos: Sequence[float] | None = None) -> dict:
    """(a) delta tipping point for untested rural cells and (b) Heckman rho-grid; both on the population-weighted
    rural/urban ratio over *all* populated cells."""
    d = df.reset_index(drop=True)
    obs = d["observed"].to_numpy() == 1
    urban = d["urban"].to_numpy(int)
    pop = d["population"].to_numpy(float)
    y = d["log_speed"].to_numpy(float)
    deltas = np.round(np.arange(-1.0, 3.01, 0.1), 2) if deltas is None else np.asarray(deltas)
    rows_d = []
    for dl in deltas:
        full = np.where(obs, y, m_oof + np.where(urban == 0, dl, 0.0))
        r = class_geo_means(full, pop, urban)
        rows_d.append({"delta_log": float(dl), "carpan_exp_delta": float(np.exp(dl)), **r})
    dtab = pd.DataFrame(rows_d)
    # tipping point: smallest delta with ratio >= 1 (gap closed); linear interpolation on the grid
    tip = None
    above = dtab[dtab["ratio"] >= 1.0]
    if len(above):
        j = above.index[0]
        if j > 0:
            a, b = dtab.loc[j - 1], dtab.loc[j]
            tip = float(a["delta_log"] + (1 - a["ratio"]) * (b["delta_log"] - a["delta_log"]) / (b["ratio"] - a["ratio"]))
        else:
            tip = float(dtab.loc[j, "delta_log"])
    # rho grid
    Z = sm.add_constant(d[list(sel_features)].astype(float), has_constant="add").to_numpy()
    gamma = np.array(list(heck["gamma"].values()))
    zg = Z @ gamma
    lam1 = stats.norm.pdf(zg) / np.clip(stats.norm.cdf(zg), 1e-10, None)
    lam0 = stats.norm.pdf(zg) / np.clip(1 - stats.norm.cdf(zg), 1e-10, None)
    Xall = sm.add_constant(d[list(out_features)].astype(float), has_constant="add").to_numpy()
    sigma = heck["sigma"]
    rhos = np.round(np.arange(-0.8, 0.81, 0.1), 2) if rhos is None else np.asarray(rhos)
    rows_r = []
    for rho in rhos:
        beta = np.linalg.lstsq(Xall[obs], y[obs] - rho * sigma * lam1[obs], rcond=None)[0]
        full = np.where(obs, y, Xall @ beta - rho * sigma * lam0)
        rows_r.append({"rho": float(rho), **class_geo_means(full, pop, urban)})
    rtab = pd.DataFrame(rows_r)
    return {"delta_table": dtab, "rho_table": rtab, "tipping_delta_log": tip,
            "tipping_multiplier": float(np.exp(tip)) if tip is not None else None,
            "ratio_at_delta0": float(dtab.loc[(dtab["delta_log"]).abs().idxmin(), "ratio"]),
            "ratio_range_rho": [float(rtab["ratio"].min()), float(rtab["ratio"].max())],
            "gap_closes_within_rho_grid": bool((rtab["ratio"] >= 1).any())}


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
    aipw = aipw_psi(df, list(dict.fromkeys([*sel_features, *out_features])), block_col, seed=seed)
    aipw_key = "AIPW (çift sağlam, uzamsal çapraz uydurma)"
    point[aipw_key] = _ratio_from_psi(aipw["psi"], df["population"].to_numpy(float), df["urban"].to_numpy(int))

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
        boot_ratio[aipw_key].append(_ratio_from_psi(aipw["psi"][idx], bd["population"].to_numpy(float),
                                                    bd["urban"].to_numpy(int))["ratio"])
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
    preds = df[["h3", "population", "urban", "observed"]].assign(
        e_hat=e_hat, heckman_log_speed=heck["pred_all"], heckman_mbps=np.exp(heck["pred_all"]),
        log_speed=df["log_speed"].to_numpy(), aipw_m=aipw["m"], aipw_e=aipw["e"], aipw_psi=aipw["psi"])
    sens = sensitivity_analysis(df, aipw["m"], heck, sel_features, out_features)
    aipw_meta = {k: v for k, v in aipw.items() if k not in ("psi", "m", "e")}
    log.info("Selection analysis: AUC=%.3f, rho=%.3f, lambda=%.3f (boot p=%.3g)", auc, heck["rho"],
             heck["lambda_coef"], heck_out["lambda_p_bootstrap"])
    return SelectionAnalysis(pd.DataFrame(rows), heck_out, auc, frustration_test(df, out_features), preds,
                             sensitivity=sens, aipw=aipw_meta)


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
