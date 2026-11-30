import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.etl.mlab_bq_extractor import HIST_EDGES
from src.spatial import inequality_metrics as im
from src.spatial import method_divergence as md
from src.spatial import spatio_temporal_join as sj
from src.spatial import uncertainty as un


# ----------------------------------------------------------------------------- method divergence
def test_bland_altman_recovers_multiplicative_bias():
    rng = np.random.default_rng(0)
    ndt = np.exp(rng.normal(3, 0.6, 200))
    ookla = 2.5 * ndt * np.exp(rng.normal(0, 0.1, 200))
    ba = md.bland_altman(ookla, ndt, log=True)
    assert ba.ratio == pytest.approx(2.5, rel=0.05)
    assert ba.bias_ci_low < np.log(2.5) < ba.bias_ci_high
    assert ba.prop_p > 0.01                    # no proportional bias simulated
    assert ba.loa_low < ba.bias < ba.loa_high


def test_weighted_ks_matches_scipy_unweighted_and_detects_shift():
    rng = np.random.default_rng(1)
    x, y = rng.normal(0, 1, 300), rng.normal(0, 1, 300)
    ours = md.weighted_ks(x, y)
    assert ours["ks_d"] == pytest.approx(stats.ks_2samp(x, y).statistic, abs=1e-12)
    assert ours["ks_p"] > 0.01
    assert md.weighted_ks(x, y + 1.0)["ks_p"] < 1e-6


def test_wasserstein_one_decade():
    x = np.array([1.0, 10.0, 100.0])
    assert md.wasserstein_log10(x, x * 10) == pytest.approx(1.0)


def test_binned_tests_identical_hist():
    h = [5, 10, 20, 40, 10, 2, 0, 0]
    assert md.binned_ks(h, h)["ks_d"] == 0.0
    assert md.wasserstein_binned(h, h, HIST_EDGES) == pytest.approx(0.0, abs=1e-9)


def test_ecological_ratio_recovers_truth():
    rng = np.random.default_rng(2)
    share = rng.uniform(0.2, 0.95, 81)
    speed = np.exp(np.log(20) + share * np.log(3) + rng.normal(0, 0.05, 81))   # rural 20, urban 60
    out = md.ecological_rural_urban_ratio(pd.DataFrame({"y": speed, "urban_share": share}), "y", n_boot=200)
    assert out["ratio_rural_urban"] == pytest.approx(1 / 3, rel=0.1)
    assert out["ratio_ci_low"] < 1 / 3 < out["ratio_ci_high"]


def test_join_methods_and_report():
    ok = pd.DataFrame({"region_code": ["A", "B"], "year_quarter": "2024Q1", "n_tests_x": 0, "n_tests": [500, 10],
                       "median_mbps": [50.0, 40.0], "geo_mean_mbps": [45.0, 30.0],
                       **{f"hist_{i}": [float(i == 4) * 500, float(i == 4) * 10] for i in range(8)}})
    nd = pd.DataFrame({"region_code": ["A", "B"], "year_quarter": "2024Q1", "n_tests": [300, 300],
                       "median_mbps": [10.0, 10.0], "geo_mean_mbps": [9.0, 9.0],
                       **{f"hist_{i}": [float(i == 3) * 300] * 2 for i in range(8)}})
    j = sj.join_methods(ok.drop(columns="n_tests_x"), nd, ["region_code", "year_quarter"], min_tests=30)
    assert list(j["region_code"]) == ["A"]
    assert j["log_ratio_median"].iloc[0] == pytest.approx(np.log(5))
    rep = md.divergence_report(j, HIST_EDGES)
    assert rep["ks_d"].iloc[0] == pytest.approx(1.0)
    assert rep["wasserstein_log10"].iloc[0] == pytest.approx(0.5, abs=1e-6)


def test_aggregate_ookla_for_join(synthetic_tiles):
    agg = sj.aggregate_ookla(synthetic_tiles, ["urban_rural"])
    assert agg["n_tests"].sum() == synthetic_tiles["tests"].sum()
    assert {f"hist_{i}" for i in range(8)} <= set(agg.columns)


# ----------------------------------------------------------------------------- uncertainty (recovery)
def _simulate_tiles(n=3000, mu=3.5, tau=0.4, sigma=1.1, seed=3):
    rng = np.random.default_rng(seed)
    tests = rng.geometric(0.15, n)                          # many 1-3 test tiles, like rural Ookla
    theta = rng.normal(mu, tau, n)
    y = theta + rng.normal(0, sigma / np.sqrt(tests))
    return pd.DataFrame({"download_mbps": np.exp(y), "tests": tests, "urban_rural": "Kırsal"}), theta


def test_variance_components_recovered():
    df, _ = _simulate_tiles()
    mu, tau2, sigma2 = un.variance_components(np.log(df["download_mbps"]), df["tests"])
    assert mu == pytest.approx(3.5, abs=0.05)
    assert tau2 == pytest.approx(0.16, rel=0.3)
    assert sigma2 == pytest.approx(1.21, rel=0.2)


def test_empirical_bayes_beats_raw_and_ci_covers():
    df, theta = _simulate_tiles()
    eb = un.empirical_bayes_shrink(df, group_cols=("urban_rural",))
    raw_mse = np.mean((np.log(df["download_mbps"]) - theta) ** 2)
    eb_mse = np.mean((eb["eb_log"] - theta) ** 2)
    assert eb_mse < 0.6 * raw_mse
    covered = (np.log(eb["eb_ci_low"]) <= theta) & (theta <= np.log(eb["eb_ci_high"]))
    assert 0.90 < covered.mean() < 0.98
    # low-test tiles are shrunk more
    assert eb.loc[eb["tests"] == 1, "shrink_B"].mean() > eb.loc[eb["tests"] >= 20, "shrink_B"].mean()


def test_bootstrap_ci_and_gap():
    rng = np.random.default_rng(4)
    df = pd.DataFrame({"v": np.r_[rng.normal(20, 3, 300), rng.normal(60, 5, 300)],
                       "w": 1.0, "urban_rural": ["Kırsal"] * 300 + ["Kentsel"] * 300,
                       "blk": np.tile(np.arange(30), 20)})
    est, lo, hi = un.bootstrap_ci(df["v"], n_boot=300)
    assert lo < est < hi
    g = un.bootstrap_gap(df, "v", "w", n_boot=200, cluster_col="blk")
    assert g["ci_low"] < g["ratio"] < g["ci_high"]
    assert g["ratio"] == pytest.approx(1 / 3, rel=0.03)
    assert g["ci_high"] - g["ci_low"] < 0.05


# ----------------------------------------------------------------------------- inequality
def test_gini_known_values():
    assert im.gini([5, 5, 5, 5]) == pytest.approx(0.0)
    assert im.gini([1, 2, 3, 4]) == pytest.approx(0.25)
    assert im.gini([1, 2], [3, 1]) == pytest.approx(im.gini([1, 1, 1, 2]))   # weights = replication


def test_theil_decomposition_identity():
    rng = np.random.default_rng(5)
    x = np.r_[rng.lognormal(3, 0.5, 200), rng.lognormal(4, 0.3, 300)]
    w = rng.uniform(1, 100, 500)
    g = np.r_[["Kırsal"] * 200, ["Kentsel"] * 300]
    dec = im.theil_decomposition(x, w, g)
    assert dec["theil_total"] == pytest.approx(dec["theil_between"] + dec["theil_within"], rel=1e-10)
    assert dec["groups"]["contribution_within"].sum() == pytest.approx(dec["theil_within"])
    assert im.theil_t([3, 3, 3]) == pytest.approx(0.0)


def test_inequality_table(synthetic_tiles):
    t = im.inequality_table(synthetic_tiles, "download_mbps", "tile_pop", ["country_code"])
    assert 0 < t["gini"].iloc[0] < 1 and 0 <= t["between_share"].iloc[0] <= 1
