"""Offline tests of the engineering evidence layer (quality gate, fault injection, idempotent loading, engines,
statistics helpers). No network, no Spark."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from src.engineering import bench, lakehouse, models, open_data, quality
from src.etl import live_s3
from src.etl import partition_writer as pw
from src.utils.geo_utils import lonlat_to_quadkey

CTX = {"bbox": [25.5, 35.7, 45.0, 42.3], "first_quarter": "2019Q1", "last_quarter": "2026Q3"}


def _bronze(n: int = 600, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    lon, lat = rng.uniform(26, 44, n), rng.uniform(36, 42, n)
    tests = rng.integers(1, 50, n)
    return pd.DataFrame({
        "quadkey": [lonlat_to_quadkey(x, y, 16) for x, y in zip(lon, lat)],
        "avg_d_kbps": rng.integers(1_000, 300_000, n), "avg_u_kbps": rng.integers(500, 50_000, n),
        "avg_lat_ms": rng.integers(5, 200, n), "tests": tests, "devices": np.maximum(1, tests // 2),
        "net_type": np.where(np.arange(n) % 2 == 0, "fixed", "mobile"), "year_quarter": "2026Q3"}
    ).drop_duplicates(["net_type", "year_quarter", "quadkey"]).reset_index(drop=True)


def test_gate_has_at_least_twelve_rules_and_passes_clean_rows():
    assert len(quality.RULES) >= 12
    assert sum(r.severity == "hata" for r in quality.RULES) >= 12
    passed, quarantined, stats = quality.gate(_bronze(), CTX)
    assert len(quarantined) == 0 and stats["quarantined"] == 0 and len(passed) == stats["rows"]


def test_every_injected_fault_is_caught_by_its_rule():
    dirty, faults = quality.inject_faults(_bronze(), n=20, seed=3)
    v = quality.evaluate(dirty, CTX)
    for name, idx in faults.items():
        assert v.loc[idx, quality.EXPECTED[name]].all(), name
    passed, quarantined, _ = quality.gate(dirty, CTX)
    injected = np.concatenate(list(faults.values()))
    assert set(injected) <= set(quarantined.index)
    assert len(quarantined) == len(injected)          # no clean row is quarantined
    assert quarantined["ihlal"].str.len().gt(0).all()


def test_schema_drift_quarantines_the_whole_batch():
    passed, quarantined, stats = quality.gate(_bronze(50).rename(columns={"avg_d_kbps": "download_kbps"}), CTX)
    assert passed.empty and len(quarantined) == 50 and stats["schema_problems"]


def test_s3_read_failures_are_retried():
    probe = quality._s3_retry_probe()
    assert probe == {"attempts": 3, "recovered": True}


def test_cache_with_another_etag_is_refetched(tmp_path, monkeypatch):
    calls = {"n": 0}

    def fake_read(_uri, _bbox):
        calls["n"] += 1
        return _bronze(5)[["quadkey", "avg_d_kbps", "avg_u_kbps", "avg_lat_ms", "tests", "devices"]]

    def meta(etag):
        return live_s3.ObjectMeta(key="k", s3_uri="s3://b/k", https_url="https://b/k", size=1, etag=etag,
                                  last_modified="-")

    client = live_s3.LiveOoklaClient(tmp_path)
    monkeypatch.setattr(live_s3.LiveOoklaClient, "_duckdb", staticmethod(fake_read))
    monkeypatch.setattr(live_s3, "head_object", lambda *a, **k: meta("a" * 32))
    client.fetch_bbox("fixed", "2024Q1", [0, 0, 1, 1])
    client.fetch_bbox("fixed", "2024Q1", [0, 0, 1, 1])
    assert calls["n"] == 1                                  # same ETag: served from the cache
    data_p, info_p = client._cache_paths("fixed", "2024Q1", [0, 0, 1, 1], "a" * 32)
    info = json.loads(info_p.read_text(encoding="utf-8"))
    info["etag"] = "b" * 32                                 # the cache now belongs to an older object
    info_p.write_text(json.dumps(info), encoding="utf-8")
    client.fetch_bbox("fixed", "2024Q1", [0, 0, 1, 1])
    assert calls["n"] == 2


def _silver(n: int = 300) -> pd.DataFrame:
    b = _bronze(n)
    return pd.DataFrame({"net_type": b["net_type"], "year_quarter": b["year_quarter"], "quadkey": b["quadkey"],
                         "lon": 30.0, "lat": 39.0, "h3_r7": "872830828ffffff",
                         "download_mbps": b["avg_d_kbps"] / 1000.0, "upload_mbps": b["avg_u_kbps"] / 1000.0,
                         "latency_ms": b["avg_lat_ms"].astype(float), "tests": b["tests"].astype("int64"),
                         "devices": b["devices"].astype("int64")})


def test_merge_load_is_idempotent():
    duckdb = pytest.importorskip("duckdb")
    con = duckdb.connect()
    con.execute(lakehouse.DDL)
    s = _silver()
    first = lakehouse.merge_load(con, s)
    fp1 = lakehouse.fingerprint(con)
    again = lakehouse.merge_load(con, s)
    assert first["inserted"] == len(s) and (again["inserted"], again["updated"]) == (0, 0)
    assert lakehouse.fingerprint(con) == fp1
    changed = s.iloc[:7].assign(download_mbps=lambda d: d["download_mbps"] + 1)
    upd = lakehouse.merge_load(con, changed)
    assert (upd["inserted"], upd["updated"]) == (0, 7) and lakehouse.fingerprint(con)[0] == len(s)
    lakehouse.merge_load(con, s.iloc[:7])
    assert lakehouse.fingerprint(con) == fp1


def test_fingerprint_sees_duplicates():
    duckdb = pytest.importorskip("duckdb")
    con = duckdb.connect()
    s = _silver(20)
    con.register("s", s)
    con.execute("CREATE TABLE one AS SELECT * FROM s")
    con.execute("CREATE TABLE two AS SELECT * FROM s UNION ALL SELECT * FROM s")
    assert lakehouse.fingerprint(con, "one")[1] != lakehouse.fingerprint(con, "two")[1]


def test_partitioned_rewrite_is_byte_identical(tmp_path):
    s = _silver()
    pw.write_partitioned(s, tmp_path / "t", ("net_type", "year_quarter"))
    first = lakehouse.tree_sha256(tmp_path / "t")
    pw.write_partitioned(s, tmp_path / "t", ("net_type", "year_quarter"))
    assert lakehouse.tree_sha256(tmp_path / "t") == first and first[0] == 2


def test_engines_compute_the_same_table(tmp_path):
    pytest.importorskip("duckdb")
    p = tmp_path / "b.parquet"
    _bronze(400).to_parquet(p, index=False)
    a, b = bench.job_pandas(p), bench.job_duckdb(p)
    c = bench.compare(a, b)
    assert c["unmatched"] == 0 and c["tests_equal"] and c["max_rel_diff_speed"] < 1e-9
    q = _bronze(30)["quadkey"].to_numpy()
    assert [bench.h3_of_quadkey(x) for x in q] == list(bench.h3_of_quadkeys(q))


def test_block_bootstrap_and_psi():
    rng = np.random.default_rng(1)
    y = rng.normal(3, 1, 2000)
    blocks = np.repeat(np.arange(100), 20)
    boot = models.block_bootstrap(y, {"perfect": y, "noisy": y + rng.normal(0, 0.5, len(y))}, blocks, b=200)
    assert np.allclose(boot["perfect"]["r2_log"], 1.0) and np.allclose(boot["perfect"]["rmse_log"], 0.0)
    lo, hi = models.ci(boot["noisy"]["r2_log"])
    assert lo < models.metrics(y, y + 0.0)["r2_log"] and lo < hi
    assert models.psi(y, y) < 1e-9 and models.psi(y, y + 1) > 0.25
    t = models.ci_table(y, {"A": y + 0.1, "B": y + rng.normal(0, 1, len(y))}, blocks, reference="A")
    diff = t[t["yontem"] == "Fark: A − B"]
    assert len(diff) == 3 and diff["anlamli"].all()


def test_quarter_interval_is_iso8601():
    assert open_data._quarter_interval("2024Q1", "2026Q3") == "2024-01-01/2026-09-30"
    assert open_data._quarter_interval("2019Q4", "2019Q4") == "2019-10-01/2019-12-31"


# ------------------------------------------------------------------------------------------ Delta Lake layer

def _bronze_objects(root, n: int = 400) -> list:
    """Two cached objects in the ``<net_type>/<quarter>_<bbox>.parquet`` layout of the bronze cache."""
    b = _bronze(n)
    files = []
    for net, part in b.groupby("net_type"):
        f = root / "ookla" / net / "2026Q3_25.5_35.7_45_42.parquet"
        f.parent.mkdir(parents=True, exist_ok=True)
        part.drop(columns=["net_type", "year_quarter"]).to_parquet(f, index=False)
        files.append(f)
    return files


def test_delta_bronze_ingest_skips_known_objects(tmp_path, monkeypatch):
    pytest.importorskip("deltalake")
    from src.engineering import delta_lake as dl
    monkeypatch.setattr(dl, "PROJECT_ROOT", tmp_path)
    files = _bronze_objects(tmp_path)
    table = tmp_path / "bronze"
    first = dl.ingest_bronze(files, table)
    assert first["objects_added"] == 2 and first["inserted"] == len(_bronze(400)) and first["version"] == 0
    again = dl.ingest_bronze(files, table)
    assert (again["objects_added"], again["inserted"], again["version"]) == (0, 0, 0)
    snap = dl.read_bronze_snapshot(table)
    assert len(snap) == first["inserted"] and set(snap["net_type"]) == {"fixed", "mobile"}
    lineage = dl._query(table, "SELECT DISTINCT _source_object, _source_sha256 FROM d")
    assert len(lineage) == 2 and lineage["_source_sha256"].str.len().eq(64).all()
    changed = pd.read_parquet(files[0]).assign(avg_d_kbps=lambda d: d["avg_d_kbps"] + 1)
    changed.to_parquet(files[0], index=False)                    # a re-published object: new SHA-256
    third = dl.ingest_bronze(files, table)
    assert (third["objects_added"], third["version"]) == (1, 1)


def test_delta_silver_merge_is_idempotent_and_time_travels(tmp_path):
    pytest.importorskip("deltalake")
    from src.engineering import delta_lake as dl
    table, cols, s = tmp_path / "silver", lakehouse.SILVER_COLS, _silver()
    assert dl.create_empty(table, dl.SILVER_SCHEMA) == 0
    first = dl.merge_silver(s, table)
    fp1 = dl.fingerprint(table, cols)
    assert (first["inserted"], first["updated"], first["version"]) == (len(s), 0, 1)
    again = dl.merge_silver(s, table)
    assert (again["inserted"], again["updated"], again["version"]) == (0, 0, 1) and dl.fingerprint(table, cols) == fp1
    changed = s.iloc[:7].assign(download_mbps=lambda d: d["download_mbps"] + 1)
    upd = dl.merge_silver(changed, table)
    fp_changed = dl.fingerprint(table, cols)
    assert (upd["inserted"], upd["updated"], upd["version"]) == (0, 7, 2) and fp_changed[0] == len(s)
    back = dl.merge_silver(s.iloc[:7], table)
    assert back["version"] == 3 and dl.fingerprint(table, cols) == fp1
    assert dl.fingerprint(table, cols, version=2) == fp_changed != fp1          # time travel
    assert dl.history(table, "gümüş")["islem"].tolist() == ["WRITE", "MERGE", "MERGE", "MERGE"]


def test_delta_refuses_schema_drift_and_matches_duckdb(tmp_path, monkeypatch):
    pytest.importorskip("deltalake")
    duckdb = pytest.importorskip("duckdb")
    from src.engineering import delta_lake as dl
    monkeypatch.setattr(dl, "PROJECT_ROOT", tmp_path)
    files = _bronze_objects(tmp_path)
    table = tmp_path / "bronze"
    dl.ingest_bronze(files, table)
    refused, error = dl.schema_drift_refused(files[0], table)
    assert refused and error != "kabul edildi" and dl._version(table) == 0
    s = _silver()
    dl.create_empty(tmp_path / "silver", dl.SILVER_SCHEMA)
    dl.merge_silver(s, tmp_path / "silver")
    con = duckdb.connect()
    con.execute(lakehouse.DDL)
    lakehouse.merge_load(con, s)
    assert dl.fingerprint(tmp_path / "silver", lakehouse.SILVER_COLS) == lakehouse.fingerprint(con)
