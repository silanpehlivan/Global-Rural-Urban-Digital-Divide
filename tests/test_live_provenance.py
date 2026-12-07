import json

import numpy as np
import pandas as pd
import pytest

from src.etl import live_s3 as L
from src.etl import mlab_bq_extractor as ml
from src.etl.provenance import DataManifest, ManifestEntry, file_sha256, files_sha256
from src.utils.geo_utils import lonlat_to_quadkey


def test_object_key_and_exact_bbox():
    assert L.object_key("fixed", "2026Q3").endswith("year=2026/quarter=3/2026-07-01_performance_fixed_tiles.parquet")
    df = pd.DataFrame({"quadkey": [lonlat_to_quadkey(32.85, 39.93, 16), lonlat_to_quadkey(2.35, 48.85, 16)]})
    assert len(L._exact_bbox(df, (25.5, 35.7, 45, 42.3))) == 1


def test_where_clause_switches_on_schema():
    assert "tile_x BETWEEN" in L.LiveOoklaClient._where({"tile_x", "tile_y", "quadkey"}, (25.5, 35.7, 45, 42.3))
    assert "substr(quadkey, 1, 6) IN" in L.LiveOoklaClient._where({"quadkey"}, (25.5, 35.7, 45, 42.3))


def test_resolve_latest_spec(monkeypatch):
    monkeypatch.setattr(L, "latest_quarter", lambda net_types=("fixed", "mobile"): "2020Q2")
    assert L.resolve_quarter_spec("2019Q3..latest") == ["2019Q3", "2019Q4", "2020Q1", "2020Q2"]
    assert L.resolve_quarter_spec(["2019Q1", "latest", "latest"]) == ["2019Q1", "2020Q2"]


def test_manifest_roundtrip_and_cleaned_share(tmp_path):
    f = tmp_path / "a.bin"
    f.write_bytes(b"hello")
    m = DataManifest.open(tmp_path / "results" / "data_manifest.json")
    m.add_file("x/file", "test source", f, "https://example.org/a.bin", "worldpop")
    m.add(ManifestEntry(dataset_id="ookla/fixed/2026Q3", source="Ookla", uri="s3://ookla-open-data/k",
                        access="anonymous S3", fetched_at_utc="2026-12-07T10:00:00Z", fingerprint="etag",
                        fingerprint_type="s3_etag", license="CC BY-NC-SA 4.0", rows_raw=100, rows_clean=97))
    p = m.save()
    raw = json.loads(p.read_text(encoding="utf-8"))
    assert raw["summary"]["n_datasets"] == 2
    e = {d["dataset_id"]: d for d in raw["datasets"]}
    assert e["ookla/fixed/2026Q3"]["cleaned_share"] == pytest.approx(0.03)
    assert e["x/file"]["fingerprint"] == file_sha256(f) == \
        "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    assert DataManifest.open(p).entries["ookla/fixed/2026Q3"].rows_clean == 97
    assert files_sha256([f, f])[1] == 2


def test_bigquery_runner_reports_missing_credentials(monkeypatch):
    import google.auth

    def boom():
        raise google.auth.exceptions.DefaultCredentialsError("none")

    monkeypatch.setattr(google.auth, "default", boom)
    ok, reason = ml.BigQueryRunner().available()
    assert not ok and "DefaultCredentialsError" in reason


def test_bigquery_budget_is_enforced(monkeypatch):
    r = ml.BigQueryRunner(max_bytes=1e9)
    monkeypatch.setattr(r, "dry_run", lambda sql: {"bytes": 5e9, "gb": 5.0, "usd_estimate": 0.03})
    with pytest.raises(ml.BigQueryBudgetExceeded):
        r.run("SELECT 1")


def test_ndt_fallback_is_transparent(monkeypatch, tmp_path):
    class NoGCP(ml.BigQueryRunner):
        def available(self):
            return False, "no GCP credentials: DefaultCredentialsError"

    fake = pd.DataFrame({"country_code": ["TR"], "region_code": ["ALL"], "year_quarter": ["2024Q1"], "n_tests": [10]})
    monkeypatch.setattr(ml, "fetch_sample_mlab", lambda *a, **k: fake)
    (tmp_path / "TR_ALL_2024.json").write_text("[]", encoding="utf-8")
    man = DataManifest.open(tmp_path / "m.json")
    agg, mode = ml.fetch_ndt_live(["TR"], [], ["2024Q1"], ml.MLabStatsClient(cache_dir=tmp_path), man, NoGCP())
    assert mode["mode"] == "statistics_api_fallback" and "DefaultCredentialsError" in mode["reason"]
    assert man.entries["mlab/ndt/statistics_api"].rows_raw == 10
    assert "fallback" in man.entries["mlab/ndt/statistics_api"].access


@pytest.mark.live
def test_live_bucket_discovery_and_head():
    st = L.live_status((25.5, 35.7, 45.0, 42.3))
    assert st["latest_quarter"] >= "2026Q1"
    assert st["objects"]["fixed"]["etag"] and st["objects"]["fixed"]["size"] > 50e6
    assert st["n_quarters_fixed"] >= 30
