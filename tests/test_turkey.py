from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box

from src.turkey_bridge import btk_consistency as bc
from src.turkey_bridge import provinces as pv
from src.turkey_bridge import tr_data_integrator as ti
from src.turkey_bridge import tr_ddi_index as ddi

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name,plate", [("İÇEL ", 33), ("K.Maras", 46), ("KAHRAMANMARAŞ", 46), ("Zinguldak", 67),
                                        ("Kinkkale", 71), ("AFYONKARAHİSAR", 3), ("Afyon", 3), ("IĞDIR", 76),
                                        ("Gümüshane", 29), ("ŞANLIURFA", 63), ("İstanbul", 34), ("Istanbul", 34)])
def test_province_name_matching(name, plate):
    assert pv.plate_from_name(name) == plate


def test_all_81_provinces_and_nuts():
    assert len(pv.PROVINCES) == 81 and set(pv.PLATE_TO_NUTS1) == set(pv.PROVINCES)
    assert all(pv.plate_from_name(n) == k for k, n in pv.PROVINCES.items())


@pytest.mark.skipif(not (ROOT / "data/raw/turkey/gadm41_TUR_1.json").exists(), reason="GADM not downloaded")
def test_gadm_polygons_matched():
    g = pv.load_province_polygons(ROOT / "data/raw/turkey/gadm41_TUR_1.json")
    assert len(g) == 81 and g["il_kodu"].is_unique and g["region_code"].iloc[0] == "TR-01"


@pytest.mark.skipif(not (ROOT / "data/raw/turkey/btk_il_bulteni.xlsx").exists(), reason="BTK bulletin not downloaded")
def test_real_btk_bulletin_parses():
    long = ti.parse_btk_bulletin(ROOT / "data/raw/turkey/btk_il_bulteni.xlsx")
    w = ti.btk_wide(long, 2024)
    assert len(w) == 81 and w["nufus"].sum() > 80e6
    assert w["fiber_payi"].between(0, 1).all()
    assert w.loc[w["il_kodu"] == 34, "sabit_genisbant"].item() > w.loc[w["il_kodu"] == 30, "sabit_genisbant"].item()


def _prov_frame(seed=0):
    rng = np.random.default_rng(seed)
    n = 81
    return pd.DataFrame({"il_kodu": range(1, 82), "fixed_kir_kent_orani": rng.uniform(0.3, 0.9, n),
                         "mobile_kir_kent_orani": rng.uniform(0.4, 1.0, n), "fixed_pop_w_mbps": rng.uniform(20, 90, n),
                         "kor_nokta_nufus_payi": rng.uniform(0, 0.3, n), "yavas_nufus_payi": rng.uniform(0, 0.6, n)})


def test_tr_ddi_range_and_direction():
    p = _prov_frame()
    out, meta = ddi.compute_tr_ddi(p)
    assert out["tr_ddi"].min() == pytest.approx(0) and out["tr_ddi"].max() == pytest.approx(100)
    assert sum(meta["weights_pca"].values()) == pytest.approx(1.0)
    # making one province strictly worse on every indicator must not lower its score
    worse = p.copy()
    worse.loc[0, ["fixed_kir_kent_orani", "mobile_kir_kent_orani"]] = 0.05
    worse.loc[0, "fixed_pop_w_mbps"] = 5
    worse.loc[0, ["kor_nokta_nufus_payi", "yavas_nufus_payi"]] = 0.9
    assert ddi.compute_tr_ddi(worse)[0]["tr_ddi"].iloc[0] == pytest.approx(100)


def _lattice(k=9):
    polys = [box(i, j, i + 1, j + 1) for j in range(k) for i in range(k)]
    return gpd.GeoDataFrame({"il_kodu": range(k * k)}, geometry=polys, crs="EPSG:4326")


def test_morans_i_gradient_vs_checkerboard():
    g = _lattice()
    W, ids = bc.queen_weights(g)
    assert np.allclose(W.sum(axis=1), 1.0)
    xs = np.array([geom.centroid.x for geom in g.geometry])
    ys = np.array([geom.centroid.y for geom in g.geometry])
    grad = bc.morans_i(xs + ys, W, permutations=499)
    assert grad["I"] > 0.5 and grad["p_sim"] < 0.01
    rook = np.zeros_like(W)
    for a in range(len(g)):
        for b in range(len(g)):
            if abs(xs[a] - xs[b]) + abs(ys[a] - ys[b]) == 1:
                rook[a, b] = 1
    rook /= rook.sum(axis=1, keepdims=True)
    cheq = ((xs + ys).astype(int) % 2).astype(float)
    assert bc.morans_i(cheq, rook, permutations=499)["I"] < -0.5


def test_lisa_finds_hot_spot():
    g = _lattice()
    W, _ = bc.queen_weights(g)
    y = np.zeros(len(g))
    xs = np.array([geom.centroid.x for geom in g.geometry])
    ys = np.array([geom.centroid.y for geom in g.geometry])
    hot = (xs < 3) & (ys < 3)
    y[hot] = 10
    y += np.random.default_rng(0).normal(0, 0.1, len(g))
    lisa = bc.local_morans(y, W, permutations=499)
    assert (lisa.loc[np.flatnonzero(hot & (xs > 0.6) & (ys > 0.6) & (xs < 2) & (ys < 2)), "lisa"] == "HH").all()


def test_correlation_and_last_mile_flags():
    rng = np.random.default_rng(1)
    d = pd.DataFrame({"tr_ddi": rng.uniform(0, 100, 81), "sabit_genisbant_100": rng.uniform(5, 30, 81),
                      "fiber_payi": rng.uniform(0.2, 0.6, 81), "fiber_km_10bin_kisi": rng.uniform(30, 200, 81)})
    d.loc[0, ["sabit_genisbant_100", "fiber_payi", "fiber_km_10bin_kisi", "tr_ddi"]] = [35, 0.7, 250, 100]
    out = bc.last_mile_bottlenecks(d)
    assert out.loc[0, "son_km_darbogazi"]
    tab = bc.correlation_table(d, "tr_ddi", bc.INFRA_COLS)
    assert set(tab["btk_gosterge"]) == set(bc.INFRA_COLS) and tab["spearman_p"].between(0, 1).all()
