import numpy as np
import pandas as pd
import pytest
import torch

from src.models import selection_bias as sb
from src.models import xai
from src.spatial import convergence as cv


# ----------------------------------------------------------------------------- AIPW + sensitivity
@pytest.fixture(scope="module")
def mar_world():
    return sb.simulate_selection(n=12000, rho=0.0, seed=11)


def test_aipw_recovers_truth_under_mar(mar_world):
    df, truth = mar_world
    feats = list(dict.fromkeys([*sb.SEL_FEATURES, *sb.OUT_FEATURES]))
    a = sb.aipw_psi(df, feats)
    r = sb.class_geo_means(a["psi"], df["population"].to_numpy(), df["urban"].to_numpy())
    assert abs(r["ratio"] - truth["ratio"]) < 0.02
    assert 0 <= a["trimmed_share"] < 0.5 and a["outcome_r2_oof"] > 0.2


def test_heckman_beats_aipw_under_mnar():
    df, truth = sb.simulate_selection(n=12000, rho=-0.6, seed=12)
    res = sb.analyse_selection(df, n_boot=8, seed=0)
    t = res.table.set_index("yontem")
    heck = t.loc[[i for i in t.index if i.startswith("Heckman")][0], "oran_kirsal_kentsel"]
    aipw = t.loc[[i for i in t.index if i.startswith("AIPW")][0], "oran_kirsal_kentsel"]
    assert abs(heck - truth["ratio"]) < abs(aipw - truth["ratio"])
    assert {"delta_table", "rho_table", "tipping_delta_log"} <= set(res.sensitivity)


def test_sensitivity_is_monotone_and_finds_tipping_point(mar_world):
    df, _ = mar_world
    feats = list(dict.fromkeys([*sb.SEL_FEATURES, *sb.OUT_FEATURES]))
    a = sb.aipw_psi(df, feats)
    heck = sb.heckman_two_step(df)
    s = sb.sensitivity_analysis(df, a["m"], heck, deltas=np.arange(0, 4.01, 0.25))
    r = s["delta_table"]["ratio"].to_numpy()
    assert np.all(np.diff(r) > 0)                      # faster untested rural cells -> higher ratio
    assert s["tipping_delta_log"] is not None and 0 < s["tipping_delta_log"] < 4
    assert s["delta_table"].iloc[0]["ratio"] == pytest.approx(s["ratio_at_delta0"])


# ----------------------------------------------------------------------------- convergence
def _quarters(n=24):
    out, y, q = [], 2019, 1
    for _ in range(n):
        out.append(f"{y}Q{q}")
        q += 1
        if q == 5:
            y, q = y + 1, 1
    return out


def test_trend_test_detects_narrowing_gap():
    qs = _quarters()
    rng = np.random.default_rng(0)
    ratio = 0.3 * np.exp(0.08 * np.arange(len(qs)) / 4 + rng.normal(0, 0.01, len(qs)))
    tr = cv.trend_test(pd.DataFrame({"year_quarter": qs, "r": ratio}), "r")
    assert tr["slope_per_year"] == pytest.approx(0.08, abs=0.02) and tr["p_value"] < 0.001


def test_beta_and_sigma_convergence():
    rng = np.random.default_rng(1)
    qs = _quarters(9)
    v0 = rng.lognormal(3, 0.6, 81)
    rows = []
    for k, q in enumerate(qs):
        t = k / 4
        v = np.exp(np.log(v0) + t * (0.6 - 0.25 * (np.log(v0) - 3)))   # poorer provinces grow faster
        rows += [{"il_kodu": i + 1, "year_quarter": q, "kirsal_mbps": vi} for i, vi in enumerate(v)]
    prov = pd.DataFrame(rows)
    b = cv.beta_convergence(prov, "kirsal_mbps", qs[0], qs[-1])
    assert b["beta"] < 0 and b["p_value"] < 0.001 and b["half_life_years"] > 0
    sd, tr = cv.sigma_convergence(prov, "kirsal_mbps")
    assert sd["sd_log"].iloc[-1] < sd["sd_log"].iloc[0] and tr["slope_per_year"] < 0


def test_country_convergence_table():
    qs = _quarters(12)
    panel = pd.DataFrame({"country_code": "TR", "net_type": "fixed", "year_quarter": qs,
                          "oran": np.linspace(0.4, 0.3, 12), "kirsal_mbps": np.linspace(20, 50, 12),
                          "kentsel_mbps": np.linspace(50, 170, 12)})
    c = cv.country_convergence(panel).iloc[0]
    assert c["ratio_trend_pct_per_year"] < 0 and c["urban_cagr_pct"] > c["rural_cagr_pct"]
    assert c["verdict"].startswith("Iraksama")


# ----------------------------------------------------------------------------- XAI
def test_saliency_and_gradcam_shapes():
    from src.models.cnn_blindspot import BlindSpotCNN, PatchScaler

    rng = np.random.default_rng(0)
    X = rng.gamma(2, 1, (16, 5, 9, 9)).astype(np.float32)
    X[:, 3] *= 500
    model = BlindSpotCNN()
    scaler = PatchScaler.fit(X)
    sal = xai.saliency_channels(model, scaler, X)
    assert sal.shape == (16, 5) and np.allclose(sal.sum(axis=1), 1.0)
    cams = xai.grad_cam(model, scaler, X)
    assert cams.shape == (16, 9, 9) and cams.min() >= 0 and cams.max() <= 1 + 1e-6
    assert 0 <= xai.centre_focus(cams) <= 1
    summ = xai.cnn_attribution_summary(sal, np.r_[np.zeros(8), np.ones(8)])
    assert list(summ.columns) == ["Tümü", "Kırsal", "Kentsel"]


def test_error_slices():
    y = np.array([3.0, 3.2, 4.0, 4.1, 2.0, 2.2])
    p = y + np.array([0.1, -0.1, 0.0, 0.0, 0.5, 0.5])
    es = xai.error_slices(np.r_[y, y], np.r_[p, p], np.r_[0, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1],
                          np.r_[1, 1, 20, 20, 3, 3, 1, 1, 20, 20, 3, 3])
    assert set(es["dilim"]) >= {"Tümü", "Kırsal", "Kentsel"}


@pytest.mark.slow
def test_shap_on_spark_gbt_is_additive():
    from pyspark.ml.feature import VectorAssembler
    from pyspark.ml.linalg import Vectors
    from pyspark.ml.regression import GBTRegressor

    from src.utils.spark_session import get_spark

    rng = np.random.default_rng(0)
    X = pd.DataFrame(rng.normal(size=(400, 3)), columns=["a", "b", "urban"])
    X["urban"] = (X["urban"] > 0).astype(int)
    X["y"] = 2 * X["a"] - X["b"] + 0.5 * X["urban"] + rng.normal(0, 0.1, 400)
    spark = get_spark("local")
    sdf = VectorAssembler(inputCols=["a", "b", "urban"], outputCol="features").transform(spark.createDataFrame(X))
    m = GBTRegressor(labelCol="y", maxIter=15, maxDepth=3).fit(sdf)
    res = xai.shap_mllib(m, X, ["a", "b", "urban"], max_rows=100)
    direct = np.array([m.predict(Vectors.dense(r)) for r in res["X"].to_numpy(float)])
    np.testing.assert_allclose(res["reconstruction"], direct, atol=1e-6)
    assert res["mean_abs"].index[0] == "a"
    sl = xai.shap_slices(res, X["urban"])
    assert sl.loc["urban", "Kentsel"] > sl.loc["urban", "Kırsal"]
