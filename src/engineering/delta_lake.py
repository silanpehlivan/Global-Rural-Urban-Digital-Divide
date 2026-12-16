"""Bronze and silver layers as Delta Lake tables (delta-rs, the ``deltalake`` package).

Bronze keeps every cached Ookla object unchanged, with its lineage: object path, SHA-256 of the file, S3 ETag and
fetch time. An object whose SHA-256 is already in the table is skipped, so ingesting the same objects again adds no
row and writes no version. Silver is built from the current bronze snapshot through the quality gate (rows that
break a rule go to a quarantine table) and loaded with a conditional MERGE keyed on (net type, quarter, quadkey):
a re-run inserts and updates nothing and writes no version; a corrected object updates only the changed rows.
Every load is a version in the transaction log (``_delta_log``) and an earlier version can be read back (time
travel). A batch whose schema drifted is refused by the table. The silver content is compared with the DuckDB
silver table of the ``lakehouse`` step.

    python -m src.engineering --steps delta
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow as pa

from src.engineering import common, lakehouse
from src.engineering.checksums import sha256
from src.engineering.quality import gate, gate_context
from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT

DELTA = common.PROCESSED / "delta"
BRONZE = DELTA / "bronze_ookla"
SILVER = DELTA / "silver_ookla"
QUARANTINE = DELTA / "quarantine_ookla"
PARTITIONS = ["net_type", "year_quarter"]
LINEAGE = ["_source_object", "_source_sha256", "_s3_etag", "_fetched_at_utc", "_ingested_at_utc"]
BRONZE_SCHEMA = pa.schema([("quadkey", pa.string())]
                          + [(c, pa.int64()) for c in common.BRONZE_COLS[1:]]
                          + [(c, pa.string()) for c in PARTITIONS + LINEAGE])
SILVER_SCHEMA = pa.schema([(c, pa.string()) for c in ("net_type", "year_quarter", "quadkey")]
                          + [("lon", pa.float64()), ("lat", pa.float64()), ("h3_r7", pa.string())]
                          + [(c, pa.float64()) for c in ("download_mbps", "upload_mbps", "latency_ms")]
                          + [("tests", pa.int64()), ("devices", pa.int64())])
QUARANTINE_SCHEMA = pa.schema([BRONZE_SCHEMA.field(c) for c in common.BRONZE_COLS + PARTITIONS]
                              + [("ihlal", pa.string())])
KEY = " AND ".join(f"t.{k} = s.{k}" for k in ("net_type", "year_quarter", "quadkey"))
# each comparison in parentheses: the delta-rs SQL parser binds IS DISTINCT FROM more loosely than OR
CHANGED = " OR ".join(f"(t.{c} IS DISTINCT FROM s.{c})" for c in lakehouse.VALUE_COLS)


def _rel(p: Path) -> str:
    return str(Path(p).resolve().relative_to(PROJECT_ROOT)).replace("\\", "/")


def _version(table: Path) -> int | None:
    from deltalake import DeltaTable
    return DeltaTable(str(table)).version() if DeltaTable.is_deltatable(str(table)) else None


def _query(table: Path, sql: str, version: int | None = None, rows: bool = False) -> pd.DataFrame | list:
    """Run ``sql`` in DuckDB over one version of a Delta table, exposed as the view ``d``; a data frame, or with
    ``rows`` the Python rows (exact integers: a HUGEINT would lose precision in a data frame)."""
    import duckdb
    from deltalake import DeltaTable

    con = duckdb.connect()
    con.execute("SET enable_progress_bar = false")
    con.register("d", DeltaTable(str(table), version=version).to_pyarrow_dataset())
    try:
        res = con.execute(sql)
        return res.fetchall() if rows else res.df()
    finally:
        con.close()


def fingerprint(table: Path, cols: list[str], version: int | None = None) -> tuple[int, str]:
    """(row count, order-independent content hash) of a table version: the same sum of row hashes as the DuckDB
    silver table of the ``lakehouse`` step, so the two can be compared directly."""
    n, h = _query(table, f"SELECT count(*), sum(hash({', '.join(cols)})::HUGEINT) FROM d", version, rows=True)[0]
    return int(n), f"{int(h or 0) % 2 ** 64:016x}"


BRONZE_FP = common.BRONZE_COLS + PARTITIONS + LINEAGE[:4]     # ingestion time left out: it differs per run


# ----------------------------------------------------------------------------------------------- bronze

def bronze_batch(f: Path, ingested_utc: str, sha: str | None = None) -> pa.Table:
    """One cached object as bronze rows: the original columns, partition keys and lineage."""
    d = pd.read_parquet(f)
    side = f.with_suffix(".fetch.json")
    meta = json.loads(side.read_text(encoding="utf-8")) if side.exists() else {}
    d["net_type"] = f.parent.name
    d["year_quarter"] = f.name.split("_")[0]
    d["_source_object"] = _rel(f)
    d["_source_sha256"] = sha or sha256(f)
    d["_s3_etag"] = meta.get("etag")
    d["_fetched_at_utc"] = meta.get("fetched_at_utc")
    d["_ingested_at_utc"] = ingested_utc
    return pa.Table.from_pandas(d, preserve_index=False).select(BRONZE_SCHEMA.names).cast(BRONZE_SCHEMA)


def ingest_bronze(files: list[Path], table: Path = BRONZE) -> dict[str, Any]:
    """Append the objects that are not in the bronze table yet (identity: SHA-256 of the file)."""
    from deltalake import write_deltalake

    t0 = time.perf_counter()
    seen: set[str] = set()
    if _version(table) is not None:
        seen = set(_query(table, "SELECT DISTINCT _source_sha256 AS s FROM d")["s"])
    shas = {f: sha256(f) for f in files}
    new = [f for f in files if shas[f] not in seen]
    rows = 0
    if new:
        now = common.utc_now()
        batch = pa.concat_tables([bronze_batch(f, now, shas[f]) for f in new])
        write_deltalake(str(table), batch, mode="append", partition_by=PARTITIONS)
        rows = batch.num_rows
    return {"objects_added": len(new), "objects_skipped": len(files) - len(new), "inserted": rows,
            "version": _version(table), "seconds": round(time.perf_counter() - t0, 2)}


def read_bronze_snapshot(table: Path = BRONZE, version: int | None = None) -> pd.DataFrame:
    """Bronze rows of one table version, with the columns the quality gate and the silver step expect (in key
    order, so the run is deterministic)."""
    cols = ", ".join(common.BRONZE_COLS + PARTITIONS)
    return _query(table, f"SELECT {cols} FROM d ORDER BY net_type, year_quarter, quadkey", version)


# ----------------------------------------------------------------------------------------------- silver

def create_empty(table: Path, schema: pa.Schema) -> int:
    from deltalake import write_deltalake

    write_deltalake(str(table), schema.empty_table(), mode="overwrite", partition_by=PARTITIONS)
    return _version(table)


def merge_silver(staging: pd.DataFrame, table: Path = SILVER) -> dict[str, Any]:
    """Conditional MERGE of one staging batch; inserted and updated rows, files rewritten, version and seconds."""
    from deltalake import DeltaTable

    src = pa.Table.from_pandas(staging[SILVER_SCHEMA.names], preserve_index=False).cast(SILVER_SCHEMA)
    t0 = time.perf_counter()
    m = (DeltaTable(str(table))
         .merge(src, predicate=KEY, source_alias="s", target_alias="t")
         .when_matched_update(updates={c: f"s.{c}" for c in lakehouse.VALUE_COLS}, predicate=CHANGED)
         .when_not_matched_insert_all()
         .execute())
    secs = time.perf_counter() - t0
    return {"inserted": int(m["num_target_rows_inserted"]), "updated": int(m["num_target_rows_updated"]),
            "files_added": int(m["num_target_files_added"]), "files_removed": int(m["num_target_files_removed"]),
            "version": _version(table), "seconds": round(secs, 2)}


def history(table: Path, name: str) -> pd.DataFrame:
    from deltalake import DeltaTable

    rows = []
    for h in sorted(DeltaTable(str(table)).history(), key=lambda r: r["version"]):
        m = h.get("operationMetrics") or {}
        rows.append({"tablo": name, "surum": int(h["version"]),
                     "zaman_utc": pd.Timestamp(h["timestamp"], unit="ms", tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "islem": h.get("operation"),
                     "eklenen_satir": int(m.get("num_added_rows", m.get("num_target_rows_inserted", 0)) or 0),
                     "guncellenen_satir": int(m.get("num_target_rows_updated", 0) or 0),
                     "eklenen_dosya": int(m.get("num_added_files", m.get("num_target_files_added", 0)) or 0),
                     "cikarilan_dosya": int(m.get("num_removed_files", m.get("num_target_files_removed", 0)) or 0)})
    return pd.DataFrame(rows)


def schema_drift_refused(f: Path, table: Path = BRONZE) -> tuple[bool, str]:
    """Append one object whose download column was renamed; the table must refuse it and stay at its version."""
    from deltalake import write_deltalake

    before = _version(table)
    drift = bronze_batch(f, common.utc_now()).rename_columns(
        ["download_kbps" if n == "avg_d_kbps" else n for n in BRONZE_SCHEMA.names])
    try:
        write_deltalake(str(table), drift, mode="append", partition_by=PARTITIONS)
    except Exception as e:  # noqa: BLE001 - the error type is the evidence
        return _version(table) == before, type(e).__name__
    return False, "kabul edildi"


# -------------------------------------------------------------------------------------------------- run

def run_delta(changed_rows: int = 100, seed: int = 11) -> dict[str, Any]:
    import deltalake
    import duckdb

    if DELTA.exists():
        shutil.rmtree(DELTA)
    files = common.bronze_files()
    rows: list[dict[str, Any]] = []

    def record(step: str, layer: str, res: dict[str, Any], fp: tuple[int, str], version: int | None) -> None:
        rows.append({"adim": step, "tablo": layer, "surum": version, "eklenen": res.get("inserted", 0),
                     "guncellenen": res.get("updated", 0), "satir_sayisi": fp[0], "icerik_ozeti": fp[1],
                     "sure_sn": res.get("seconds", 0.0)})

    # bronze: append with file-level identity, then the same objects again
    b1 = ingest_bronze(files)
    b_fp = fingerprint(BRONZE, BRONZE_FP)
    record(f"1. Bronz: ilk alım ({b1['objects_added']} nesne, ekleme)", "bronz", b1, b_fp, b1["version"])
    b2 = ingest_bronze(files)
    record("2. Bronz: aynı nesnelerle yeniden alım", "bronz", b2, fingerprint(BRONZE, BRONZE_FP), b2["version"])

    # silver: gate the bronze snapshot, quarantine, MERGE
    t0 = time.perf_counter()
    passed, quarantined, _ = gate(read_bronze_snapshot(), gate_context())
    silver = lakehouse.to_silver(passed)
    build_s = time.perf_counter() - t0
    create_empty(QUARANTINE, QUARANTINE_SCHEMA)
    if len(quarantined):
        from deltalake import write_deltalake
        q = pa.Table.from_pandas(quarantined.reindex(columns=QUARANTINE_SCHEMA.names), preserve_index=False)
        write_deltalake(str(QUARANTINE), q.cast(QUARANTINE_SCHEMA), mode="append", partition_by=PARTITIONS)
    create_empty(SILVER, SILVER_SCHEMA)
    cols = lakehouse.SILVER_COLS
    s1 = merge_silver(silver)
    first_fp = fingerprint(SILVER, cols)
    record("3. Gümüş: ilk yükleme (MERGE)", "gümüş", s1, first_fp, s1["version"])
    s2 = merge_silver(silver)
    rerun_fp = fingerprint(SILVER, cols)
    record("4. Gümüş: aynı veriyle yeniden yükleme (MERGE)", "gümüş", s2, rerun_fp, s2["version"])
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(silver), changed_rows, replace=False)
    corrected = silver.iloc[idx].copy()
    corrected["download_mbps"] = corrected["download_mbps"] * 1.01        # a re-published object with new values
    s3 = merge_silver(corrected)
    corrected_fp = fingerprint(SILVER, cols)
    record(f"5. Gümüş: düzeltilmiş nesne ({changed_rows} satır değişti, MERGE)", "gümüş", s3, corrected_fp,
           s3["version"])
    s4 = merge_silver(silver.iloc[idx])
    restored_fp = fingerprint(SILVER, cols)
    record("6. Gümüş: özgün değerlere dönüş (MERGE)", "gümüş", s4, restored_fp, s4["version"])

    # time travel: the version written by the corrected object reads back as it was
    tt_fp = fingerprint(SILVER, cols, version=s3["version"])
    record(f"7. Zaman yolculuğu: sürüm {s3['version']} okundu", "gümüş", {}, tt_fp, s3["version"])

    # schema enforcement: an object with a renamed column is refused by the bronze table
    refused, error = schema_drift_refused(files[0])
    record("8. Şema zorlaması: sütun adı değişmiş nesne reddedildi", "bronz", {}, fingerprint(BRONZE, BRONZE_FP),
           _version(BRONZE))

    # the same silver content as the DuckDB table of the lakehouse step
    con = duckdb.connect(str(lakehouse.DB), read_only=True)
    duck_fp = lakehouse.fingerprint(con)
    con.close()
    record("9. Denetim: DuckDB gümüş tablosu (lakehouse adımı)", "DuckDB", {}, duck_fp, None)

    table = pd.DataFrame(rows)
    table["surum"] = table["surum"].astype("Int64")      # the DuckDB check row has no Delta version
    out = lg.write_csv(table, common.TABLES / "delta_lakehouse.csv")
    hist = pd.concat([history(BRONZE, "bronz"), history(SILVER, "gümüş"), history(QUARANTINE, "karantina")],
                     ignore_index=True)
    out_h = lg.write_csv(hist, common.TABLES / "delta_history.csv")
    n_bronze_files = len(list(BRONZE.rglob("*.parquet")))
    summary = {"deltalake_version": deltalake.__version__,
               "bronze_table": _rel(BRONZE), "silver_table": _rel(SILVER), "quarantine_table": _rel(QUARANTINE),
               "partition_columns": PARTITIONS, "lineage_columns": LINEAGE,
               "bronze_objects": b1["objects_added"], "bronze_rows": b1["inserted"], "bronze_files": n_bronze_files,
               "bronze_version": b1["version"], "bronze_ingest_seconds": b1["seconds"],
               "bronze_rerun_added": b2["inserted"], "bronze_rerun_skipped_objects": b2["objects_skipped"],
               "bronze_rerun_new_version": b2["version"] != b1["version"],
               "quarantine_rows": int(len(quarantined)), "silver_build_seconds": round(build_s, 1),
               "silver_rows": first_fp[0], "silver_first_inserted": s1["inserted"],
               "silver_first_merge_seconds": s1["seconds"],
               "silver_rerun_inserted": s2["inserted"], "silver_rerun_updated": s2["updated"],
               "silver_rerun_new_version": s2["version"] != s1["version"],
               "silver_rerun_same_fingerprint": rerun_fp == first_fp,
               "silver_rerun_merge_seconds": s2["seconds"],
               "corrected_rows": changed_rows, "corrected_updated": s3["updated"],
               "corrected_files_rewritten": s3["files_removed"],
               "corrected_row_count_same": corrected_fp[0] == first_fp[0],
               "restored_updated": s4["updated"], "restored_same_fingerprint": restored_fp == first_fp,
               "time_travel_version": s3["version"], "time_travel_ok": tt_fp == corrected_fp and tt_fp != restored_fp,
               "schema_drift_refused": refused, "schema_drift_error": error,
               "silver_latest_version": s4["version"], "silver_versions": int(s4["version"]) + 1,
               "silver_equals_duckdb": duck_fp == first_fp}
    common.update_summary("delta", summary)
    common.log_experiment("delta_lakehouse", "python -m src.engineering --steps delta",
                          {"changed_rows": changed_rows, "seed": seed, "deltalake": deltalake.__version__,
                           "tables": [_rel(BRONZE), _rel(SILVER), _rel(QUARANTINE)]},
                          [out, out_h], summary)
    return summary
