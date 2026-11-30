import numpy as np
import pandas as pd
import pytest

from src.etl import mlab_bq_extractor as ml
from src.etl import ookla_s3_ingestor as ok
from src.etl import partition_writer as pw
from src.etl import worldpop_weighter as wp
from src.utils.geo_utils import lonlat_to_quadkey
from src.utils.license_guard import STAMP_KEY


# ----------------------------------------------------------------------------- Ookla
def test_ookla_key_format():
    assert ok.ookla_key("fixed", 2024, 1) == (
        "parquet/performance/type=fixed/year=2024/quarter=1/2024-01-01_performance_fixed_tiles.parquet")
    assert ok.ookla_key("mobile", 2026, 3).endswith("2026-07-01_performance_mobile_tiles.parquet")
    with pytest.raises(ValueError):
        ok.ookla_key("wifi", 2024, 1)


def _raw(lons, lats, with_xy: bool) -> pd.DataFrame:
    df = pd.DataFrame({"quadkey": [lonlat_to_quadkey(a, b, 16) for a, b in zip(lons, lats)],
                       "avg_d_kbps": [50_000, 10_000, 0], "avg_u_kbps": [10_000, 2_000, 1],
                       "avg_lat_ms": [12, 40, 5], "tests": [10, 2, 1], "devices": [3, 1, 1]})
    if with_xy:
        df["tile_x"], df["tile_y"] = lons, lats
    return df


@pytest.mark.parametrize("with_xy", [True, False])
def test_duckdb_bbox_query_both_schemas(tmp_path, with_xy):
    path = tmp_path / "t.parquet"
    _raw([32.85, 2.35, 33.0], [39.93, 48.85, 39.9], with_xy).to_parquet(path)
    got = ok.OoklaS3Ingestor._duckdb_bbox_query(str(path).replace("\\", "/"), (25.5, 35.7, 45.0, 42.3))
    assert len(got) == 2                      # Paris tile excluded


def test_normalize_units_and_h3(tmp_path):
    ing = ok.OoklaS3Ingestor(cache_dir=tmp_path)
    df = ing.normalize(_raw([32.85, 29.0, 33.0], [39.93, 41.0, 39.9], False), "fixed", "2024Q1")
    assert list(df.columns) == ok.OUTPUT_COLUMNS
    assert len(df) == 2                       # zero-speed tile dropped
    assert df["download_mbps"].iloc[0] == pytest.approx(50.0)
    assert df["h3_r8"].str.len().eq(15).all()


# ----------------------------------------------------------------------------- M-Lab
def test_bigquery_sql_contains_required_fields():
    sql = ml.build_bigquery_sql("2024-01-01", "2024-03-31", ["TR"])
    for token in ("a.MeanThroughputMbps", "client.Geo.Latitude", "unified_downloads", "'TR'", "year_quarter"):
        assert token in sql
    assert ml.quarter_dates("2024Q1") == ("2024-01-01", "2024-03-31")


def test_histogram_quantile_and_sampling():
    hist = np.zeros(8)
    hist[3] = 100                              # all mass in [17.8, 56.2)
    med = ml.histogram_quantile(hist, ml.HIST_EDGES, 0.5)
    assert med == pytest.approx(np.sqrt(ml.HIST_EDGES[3] * ml.HIST_EDGES[4]), rel=1e-6)
    s = ml.sample_from_histogram(hist, 500, np.random.default_rng(0))
    assert s.min() >= ml.HIST_EDGES[3] and s.max() < ml.HIST_EDGES[4]


def test_aggregate_quarter_from_daily_rows():
    rows = []
    for day in pd.date_range("2024-01-01", "2024-01-03"):
        for b in range(8):
            rows.append({"date": day.strftime("%Y-%m-%d"), "bucket_min": ml.HIST_EDGES[b],
                         "bucket_max": ml.HIST_EDGES[b + 1], "dl_samples_bucket": 10 if b == 2 else 0,
                         "dl_samples_day": 10, "dl_LOG_AVG_rnd1": 8.0, "download_MED": 8.0,
                         "download_minRTT_MED": 30.0, "country_code": "TR", "region_code": "TR-06"})
    agg = ml.aggregate_quarter(pd.DataFrame(rows), "2024Q1")
    r = agg.iloc[0]
    assert r["n_tests"] == 30 and r["hist_2"] == 30
    assert r["geo_mean_mbps"] == pytest.approx(8.0)
    assert ml.HIST_EDGES[2] <= r["median_mbps"] <= ml.HIST_EDGES[3]
    assert ml.aggregate_quarter(pd.DataFrame(rows), "2024Q2").empty


# ----------------------------------------------------------------------------- WorldPop / DEGURBA
def test_degurba_classes():
    pop = np.zeros((30, 30))
    area = np.ones_like(pop)
    pop[2:12, 2:12] = 2000          # 100 cells -> 200k people, dense -> urban centre
    pop[20:23, 20:23] = 600         # 9 cells -> 5 400 people -> urban cluster
    pop[27, 2] = 400                # isolated -> rural (cluster pop < 5 000)
    pop[25, 25] = 10                # sparse -> rural
    cls = wp.degurba_classify(pop, area)
    assert cls[5, 5] == wp.URBAN_CENTRE
    assert cls[21, 21] == wp.URBAN_CLUSTER
    assert cls[27, 2] == wp.RURAL and cls[25, 25] == wp.RURAL
    assert cls[0, 0] == 0
    assert list(wp.urban_rural_label(np.array([1, 2, 3]))) == ["Kırsal", "Kentsel", "Kentsel"]


def test_population_weighted_formula():
    # eq.1: sum(P*v)/sum(P)
    assert wp.weighted_mean(np.array([10.0, 100.0]), np.array([9.0, 1.0])) == pytest.approx(19.0)


def test_population_weighted_metrics(synthetic_tiles):
    m = wp.population_weighted_metrics(synthetic_tiles, ["urban_rural"]).set_index("urban_rural")
    assert m.loc["Kentsel", "download_mbps_pop_w"] > m.loc["Kırsal", "download_mbps_pop_w"]
    assert m["tests"].sum() == synthetic_tiles["tests"].sum()


def test_pixels_to_h3_conserves_population():
    pixels = pd.DataFrame({"lon": [32.85, 32.851, 30.0], "lat": [39.93, 39.931, 38.0], "pop": [1000.0, 500.0, 5.0],
                           "area_km2": [0.7, 0.7, 0.7], "degurba": [3, 3, 1], "iso3": "TUR"})
    g = wp.pixels_to_h3(pixels, 7)
    assert g["population"].sum() == pytest.approx(1505.0)
    assert set(g["urban_rural"]) == {"Kentsel", "Kırsal"}


def test_aggregate_tiles_to_h3(synthetic_tiles):
    agg = wp.aggregate_tiles_to_h3(synthetic_tiles, "h3_r7")
    assert agg["tests"].sum() == synthetic_tiles["tests"].sum()
    assert (agg["speed_mbps"] > 0).all()


# ----------------------------------------------------------------------------- partitioning
def test_partition_roundtrip(tmp_path, synthetic_tiles):
    df = synthetic_tiles.copy()
    df.loc[df.index[:50], "country_code"] = "GR"
    root = pw.write_partitioned(df, tmp_path / "tiles")
    parts = pw.list_partitions(root)
    assert {"year_quarter": "2024Q1", "country_code": "GR"} in parts and len(parts) == 2
    back = pw.read_partitioned(root, filters=[("country_code", "==", "GR")])
    assert len(back) == 50
    import pyarrow.parquet as pq
    f = next((root / "year_quarter=2024Q1" / "country_code=TR").glob("*.parquet"))
    assert STAMP_KEY.encode() in pq.read_schema(f).metadata


@pytest.mark.slow
def test_spark_and_pandas_aggregation_agree(synthetic_tiles):
    from src.utils.spark_session import get_spark

    spark = get_spark("local")
    cols = ["quadkey", "download_mbps", "latency_ms", "tests", "devices", "tile_pop", "h3_r7", "year_quarter",
            "net_type"]
    sdf = spark.createDataFrame(synthetic_tiles[cols])
    s = wp.aggregate_tiles_to_h3_spark(sdf, "h3_r7").toPandas().set_index("h3_r7").sort_index()
    p = wp.aggregate_tiles_to_h3(synthetic_tiles, "h3_r7").set_index("h3_r7").sort_index()
    np.testing.assert_allclose(s["speed_mbps"], p["speed_mbps"], rtol=1e-9)
    np.testing.assert_allclose(s["speed_pop_w"], p["speed_pop_w"], rtol=1e-9)
