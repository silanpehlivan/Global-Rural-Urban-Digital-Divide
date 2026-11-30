import numpy as np
import pandas as pd
import pytest

from src.utils import geo_utils as gu


def test_bing_reference_quadkey():
    # Example from the Bing Maps Tile System documentation: tile (3, 5) at level 3 -> "213"
    assert gu.tile_to_quadkey(3, 5, 3) == "213"
    assert gu.quadkey_to_tile("213") == (3, 5, 3)


@pytest.mark.parametrize("x,y,z", [(0, 0, 1), (37_000, 24_000, 16), (65_535, 65_535, 16), (123, 456, 10)])
def test_quadkey_roundtrip(x, y, z):
    assert gu.quadkey_to_tile(gu.tile_to_quadkey(x, y, z)) == (x, y, z)


def test_vectorised_decoder_matches_real_ookla_tile_centres():
    # (quadkey, tile_x, tile_y) copied from Ookla Open Data 2026Q3 fixed tiles
    qk = ["1203223022131233", "1203223022132322"]
    lon, lat = gu.quadkeys_to_lonlat(qk)
    np.testing.assert_allclose(lon, [25.6393, 25.6009], atol=1e-3)
    np.testing.assert_allclose(lat, [42.1980, 42.1654], atol=1e-3)


def test_vectorised_matches_scalar():
    rng = np.random.default_rng(0)
    pts = [(rng.uniform(-170, 170), rng.uniform(-60, 70)) for _ in range(50)]
    qks = [gu.lonlat_to_quadkey(lo, la, 16) for lo, la in pts]
    lon, lat = gu.quadkeys_to_lonlat(qks)
    for (lo, la), a, b in zip(pts, lon, lat):
        assert abs(lo - a) < 0.006 and abs(la - b) < 0.006   # within one z16 tile


def test_bbox_prefixes_cover_points():
    bbox = (26.0, 36.0, 45.0, 42.0)
    prefixes = set(gu.bbox_quadkey_prefixes(bbox, 6))
    for lo, la in [(28.97, 41.01), (32.85, 39.93), (43.0, 36.5)]:
        assert gu.lonlat_to_quadkey(lo, la, 16)[:6] in prefixes


def test_h3_and_spatial_lag():
    c = gu.latlng_to_h3([39.93], [32.85], 8)[0]
    ring = [n for n in __import__("h3").grid_disk(c, 1) if n != c]
    df = pd.DataFrame({"cell": [c, *ring[:2]], "v": [100.0, 10.0, 20.0]})
    out = gu.spatial_lag(df, "cell", ["v"]).set_index("cell")
    assert out.loc[c, "lag_v"] == pytest.approx(15.0)          # self excluded
    assert out.loc[ring[0], "lag_v"] == pytest.approx(60.0)    # neighbours: c and maybe ring[1]
    assert gu.h3_parent([c], 4)[0] == __import__("h3").cell_to_parent(c, 4)


def test_haversine_known_distance():
    # Ankara -> Istanbul ~ 350 km great-circle
    d = gu.haversine_km(np.array([39.93]), np.array([32.85]), np.array([41.01]), np.array([28.97]))
    assert 340 < d[0] < 360


def test_tile_area_shrinks_with_latitude():
    assert gu.tile_area_km2(0.0) > gu.tile_area_km2(60.0)
    assert gu.tile_area_km2(0.0) == pytest.approx(0.6115 ** 2, rel=0.01)
