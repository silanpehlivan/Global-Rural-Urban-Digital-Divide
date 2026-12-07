import h3
import numpy as np
import pandas as pd
import pytest
import torch

from src.etl.covariate_rasters import CovariateStack, grid_for_bbox, slope_degrees
from src.models import cnn_blindspot as cnn
from src.models import mllib_regressor as mr
from src.models import selection_bias as sb


# ----------------------------------------------------------------------------- selection bias (recovery)
@pytest.fixture(scope="module")
def sim():
    return sb.simulate_selection(n=12000, rho=-0.6, seed=7)


def test_heckman_recovers_true_gap_where_naive_fails(sim):
    df, truth = sim
    res = sb.analyse_selection(df, n_boot=20, seed=1)
    t = res.table.set_index("yontem")
    naive = t.iloc[0]["oran_kirsal_kentsel"]
    heck = t.iloc[3]["oran_kirsal_kentsel"]
    assert abs(heck - truth["ratio"]) < 0.02
    assert abs(naive - truth["ratio"]) > 2 * abs(heck - truth["ratio"])
    assert res.heckman["rho"] < -0.3                         # simulated rho = -0.6
    assert res.heckman["lambda_p_bootstrap"] < 0.01
    assert 0.5 < res.propensity_auc < 1.0


def test_no_selection_gives_insignificant_lambda():
    df, truth = sb.simulate_selection(n=12000, rho=0.0, seed=3)
    h = sb.heckman_two_step(df)
    assert abs(h["rho"]) < 0.2


def test_frustration_test_detects_outcome_driven_testing():
    rng = np.random.default_rng(0)
    n = 4000
    df = pd.DataFrame({"urban": rng.integers(0, 2, n), "log_ntl": rng.normal(0, 1, n), "log_road": rng.normal(0, 1, n),
                       "slope": rng.uniform(0, 10, n), "elev_km": rng.uniform(0, 2, n), "log_pop": rng.normal(4, 1, n),
                       "observed": 1, "devices": rng.integers(1, 20, n)})
    resid = rng.normal(0, 0.5, n)
    df["log_speed"] = 3 + 0.5 * df["urban"] + resid
    df["tests"] = np.maximum((df["devices"] * np.exp(-0.8 * resid + rng.normal(0, 0.2, n))).round(), 1)
    out = sb.frustration_test(df)
    assert out["beta_speed_resid"] < 0 and out["p_value"] < 1e-3


# ----------------------------------------------------------------------------- MLlib helpers
def _cells(n_side=12):
    base = h3.latlng_to_cell(39.9, 32.8, 7)
    cells = list(h3.grid_disk(base, n_side))
    rng = np.random.default_rng(0)
    df = pd.DataFrame({"h3": cells})
    for f in mr.BASE_FEATURES:
        df[f] = rng.normal(0, 1, len(df))
    df["urban"] = (df["urban"] > 0).astype(int)
    df["log_speed"] = 3 + 0.6 * df["log_ntl"] + 0.4 * df["urban"] + rng.normal(0, 0.2, len(df))
    df["tests"] = rng.integers(1, 30, len(df))
    df["block"] = [h3.cell_to_parent(c, 5) for c in cells]
    return df


def test_block_fold_keeps_blocks_together():
    df = _cells()
    f = mr.block_fold(df["block"], 3)
    assert df.assign(f=f).groupby("block")["f"].nunique().max() == 1


def test_target_lag_uses_only_available_cells():
    df = _cells(3)
    test = np.zeros(len(df), bool)
    test[0] = True                                            # centre cell is test
    feat, feats = mr.build_features(df, test_mask=test, block_col=None)
    # the centre's label must not enter any neighbour's lag_target
    ring = [c for c in h3.grid_disk(df["h3"][0], 1) if c != df["h3"][0]]
    manual = []
    for c in ring:
        nbs = [n for n in h3.grid_disk(c, 1) if n != c and n != df["h3"][0]]
        manual.append(df.set_index("h3").loc[[n for n in nbs if n in set(df["h3"])], "log_speed"].mean())
    got = feat.set_index("h3").loc[ring, "lag_target"].to_numpy()
    np.testing.assert_allclose(got, manual)
    assert "lag_target" in feats and len(feats) == 2 * len(mr.BASE_FEATURES) + 2


def test_target_lag_is_block_consistent():
    df = _cells(6)
    feat, _ = mr.build_features(df, test_mask=np.zeros(len(df), bool), block_col="block", target_k=2)
    blk = df.set_index("h3")["block"]
    y = df.set_index("h3")["log_speed"]
    for c in df["h3"].sample(25, random_state=0):
        nbs = [n for n in h3.grid_disk(c, 2) if n != c and n in blk.index and blk[n] != blk[c]]
        got = feat.set_index("h3").loc[c]
        if nbs:
            assert got["has_lag_target"] == 1.0 and got["lag_target"] == pytest.approx(y[nbs].mean())
        else:
            assert got["has_lag_target"] == 0.0


@pytest.mark.slow
def test_train_mllib_small_spark():
    from src.utils.config import load_yaml
    from src.utils.spark_session import get_spark

    cfg = load_yaml("pipeline_config.yaml")
    cfg["models"]["ml"] = {"cv_folds": 2, "gbt": {"maxDepth": [3], "maxIter": [10]},
                           "rf": {"numTrees": [10], "maxDepth": [4]}}
    out = mr.train_mllib(get_spark("local"), _cells(10), cfg)
    assert out["GBTRegressor"]["metrics"]["r2_log"] > 0.3
    assert out["RandomForestRegressor"]["metrics"]["r2_log"] > 0.3
    assert set(out["GBTRegressor"]["feature_importance"]) == set(out["features"])


# ----------------------------------------------------------------------------- CNN
def _toy_stack():
    tr, shape = grid_for_bbox((32.0, 39.0, 33.0, 40.0))
    rng = np.random.default_rng(0)
    data = rng.gamma(2.0, 1.0, (5, *shape)).astype(np.float32)
    data[3] = rng.uniform(500, 1500, shape)
    data[4] = slope_degrees(data[3], tr)
    return CovariateStack(data, tr)


def test_patches_shape_and_centre():
    st = _toy_stack()
    lon, lat = np.array([32.5, 32.0001]), np.array([39.5, 39.9999])
    p = st.patches(lon, lat, 9)
    assert p.shape == (2, 5, 9, 9)
    r, c = st.rowcol(lon, lat)
    assert p[0, 0, 4, 4] == st.data[0, r[0], c[0]]


def test_cnn_forward_and_spatial_cv_learns_signal():
    st = _toy_stack()
    rng = np.random.default_rng(1)
    n = 900
    lon, lat = rng.uniform(32.05, 32.95, n), rng.uniform(39.05, 39.95, n)
    X = st.patches(lon, lat, 9)
    y = 2.0 + 0.6 * np.log1p(X[:, 1, 4, 4]) + 0.8 * np.log1p(X[:, 0]).mean(axis=(1, 2)) + rng.normal(0, 0.05, n)
    m = cnn.BlindSpotCNN()
    assert m(torch.from_numpy(X[:4])).shape == (4,)
    groups = (lon * 5).astype(int) * 10 + (lat * 5).astype(int)
    cfg = {"lr": 3e-3, "epochs": 25, "batch_size": 64, "folds": 3}
    res = cnn.cross_validate(X, y, np.ones(n), groups, cfg)
    assert res["overall"]["r2_log"] > 0.5
    fold_groups = [set(groups[np.isfinite(res["oof"])])]
    assert fold_groups[0] == set(groups)                     # every block predicted out-of-fold
