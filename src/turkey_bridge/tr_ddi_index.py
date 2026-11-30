"""TR-DDI: province-level Digital Divide Index (0 = no divide, 100 = largest divide among 81 provinces).

Indicators are measured-performance outcomes from Ookla/WorldPop only - BTK infrastructure statistics
are deliberately *excluded*, so the BTK consistency test (btk_consistency.py) is not circular.

| Indicator                 | Meaning (higher = larger divide)                                      |
|---------------------------|------------------------------------------------------------------------|
| fixed_rural_gap           | 1 - (rural / urban) population-weighted fixed speed                    |
| mobile_rural_gap          | same for mobile                                                        |
| speed_deficit             | -log(population-weighted fixed speed)                                  |
| blind_spot_share          | population share in populated H3 cells with no fixed test             |
| slow_share                | tested population share in cells below 25 Mbps fixed                   |

Aggregation: min-max normalisation, then (a) PCA weights (squared PC1 loadings) and (b) equal weights.
Sensitivity: rank correlation between schemes and leave-one-indicator-out.
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd
from scipy import stats

INDICATORS: list[str] = ["fixed_rural_gap", "mobile_rural_gap", "speed_deficit", "blind_spot_share", "slow_share"]


def build_indicators(prov: pd.DataFrame) -> pd.DataFrame:
    d = pd.DataFrame({"il_kodu": prov["il_kodu"]})
    d["fixed_rural_gap"] = 1 - prov["fixed_kir_kent_orani"]
    d["mobile_rural_gap"] = 1 - prov["mobile_kir_kent_orani"]
    d["speed_deficit"] = -np.log(prov["fixed_pop_w_mbps"])
    d["blind_spot_share"] = prov["kor_nokta_nufus_payi"]
    d["slow_share"] = prov["yavas_nufus_payi"]
    # provinces without enough rural tiles: impute with the national median (flagged)
    d["imputed_indicators"] = d[INDICATORS].isna().sum(axis=1)
    d[INDICATORS] = d[INDICATORS].fillna(d[INDICATORS].median())
    return d


def minmax(df: pd.DataFrame, cols: Sequence[str]) -> pd.DataFrame:
    x = df[list(cols)].astype(float)
    rng = (x.max() - x.min()).replace(0, 1.0)
    return (x - x.min()) / rng


def pca_weights(norm: pd.DataFrame) -> tuple[pd.Series, float]:
    """Weights = squared loadings of PC1 on standardised indicators (sum to 1), sign-aligned."""
    z = (norm - norm.mean()) / norm.std(ddof=0).replace(0, 1.0)
    cov = np.cov(z.to_numpy().T)
    vals, vecs = np.linalg.eigh(cov)
    pc1 = vecs[:, np.argmax(vals)]
    pc1 = pc1 if pc1.sum() >= 0 else -pc1
    w = pc1 ** 2
    return pd.Series(w / w.sum(), index=norm.columns, name="pca_weight"), float(vals.max() / vals.sum())


def compute_tr_ddi(prov: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    ind = build_indicators(prov)
    norm = minmax(ind, INDICATORS)
    w_pca, var_expl = pca_weights(norm)
    w_eq = pd.Series(1 / len(INDICATORS), index=INDICATORS)
    raw_pca = norm @ w_pca
    raw_eq = norm @ w_eq
    out = ind.copy()
    for c in INDICATORS:
        out[f"n_{c}"] = norm[c]
    out["tr_ddi"] = 100 * (raw_pca - raw_pca.min()) / (raw_pca.max() - raw_pca.min())
    out["tr_ddi_equal"] = 100 * (raw_eq - raw_eq.min()) / (raw_eq.max() - raw_eq.min())
    out["tr_ddi_rank"] = out["tr_ddi"].rank(ascending=False).astype(int)
    loo = {}
    for c in INDICATORS:
        keep = [k for k in INDICATORS if k != c]
        loo[c] = float(stats.spearmanr(norm[keep].mean(axis=1), out["tr_ddi"]).statistic)
    meta = {"weights_pca": w_pca.round(4).to_dict(), "pc1_variance_explained": var_expl,
            "spearman_pca_vs_equal": float(stats.spearmanr(out["tr_ddi"], out["tr_ddi_equal"]).statistic),
            "leave_one_out_spearman": loo, "n_imputed_provinces": int((out["imputed_indicators"] > 0).sum())}
    return out, meta
