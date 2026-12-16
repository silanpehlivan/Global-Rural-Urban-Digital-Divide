"""Idempotent bronze -> silver loading with DuckDB ``MERGE`` and a byte-level check of the partitioned Parquet layer.

The silver table keeps one row per key (net type, quarter, quadkey). Loading the same bronze objects again must
insert nothing, update nothing and leave the table fingerprint unchanged; a corrected object must update exactly
the changed rows; a plain ``INSERT`` is shown as the counter-example (it duplicates every row).

    python -m src.engineering --steps lakehouse
"""
from __future__ import annotations

import hashlib
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.engineering import common
from src.engineering.quality import gate, gate_context
from src.etl import partition_writer as pw
from src.utils import license_guard as lg
from src.utils.geo_utils import latlng_to_h3, quadkeys_to_lonlat

DB = common.PROCESSED / "lakehouse.duckdb"
SILVER_PARQUET = common.PROCESSED / "silver_ookla_panel"
SILVER_COLS = ["net_type", "year_quarter", "quadkey", "lon", "lat", "h3_r7", "download_mbps", "upload_mbps",
               "latency_ms", "tests", "devices"]
VALUE_COLS = ["lon", "lat", "h3_r7", "download_mbps", "upload_mbps", "latency_ms", "tests", "devices"]


def silver_from_bronze(bronze: pd.DataFrame) -> pd.DataFrame:
    """Gate, decode quadkeys, convert units and index H3 res 7 (the silver definition of the panel)."""
    passed, _, _ = gate(bronze, gate_context())
    return to_silver(passed)


def to_silver(passed: pd.DataFrame) -> pd.DataFrame:
    """Silver rows of bronze rows that already passed the quality gate."""
    lon, lat = quadkeys_to_lonlat(passed["quadkey"].to_numpy(dtype=str))
    out = pd.DataFrame({"net_type": passed["net_type"].to_numpy(), "year_quarter": passed["year_quarter"].to_numpy(),
                        "quadkey": passed["quadkey"].to_numpy(dtype=str), "lon": lon, "lat": lat})
    out["h3_r7"] = latlng_to_h3(lat, lon, 7).astype(str)
    out["download_mbps"] = passed["avg_d_kbps"].to_numpy(float) / 1000.0
    out["upload_mbps"] = passed["avg_u_kbps"].to_numpy(float) / 1000.0
    out["latency_ms"] = passed["avg_lat_ms"].to_numpy(float)
    out["tests"] = passed["tests"].to_numpy(np.int64)
    out["devices"] = passed["devices"].to_numpy(np.int64)
    return out[SILVER_COLS]


DDL = """CREATE TABLE IF NOT EXISTS silver_ookla (
    net_type VARCHAR, year_quarter VARCHAR, quadkey VARCHAR, lon DOUBLE, lat DOUBLE, h3_r7 VARCHAR,
    download_mbps DOUBLE, upload_mbps DOUBLE, latency_ms DOUBLE, tests BIGINT, devices BIGINT,
    PRIMARY KEY (net_type, year_quarter, quadkey))"""

MERGE = """MERGE INTO silver_ookla AS t USING staging AS s
    ON t.net_type = s.net_type AND t.year_quarter = s.year_quarter AND t.quadkey = s.quadkey
    WHEN MATCHED AND ({changed}) THEN UPDATE SET {sets}
    WHEN NOT MATCHED THEN INSERT VALUES ({values})"""


def merge_sql() -> str:
    changed = " OR ".join(f"t.{c} IS DISTINCT FROM s.{c}" for c in VALUE_COLS)
    sets = ", ".join(f"{c} = s.{c}" for c in VALUE_COLS)
    values = ", ".join(f"s.{c}" for c in SILVER_COLS)
    return MERGE.format(changed=changed, sets=sets, values=values)


def merge_load(con, staging: pd.DataFrame) -> dict[str, Any]:
    """MERGE one staging batch; return the counts of inserted and updated rows and the seconds taken."""
    con.register("staging_df", staging)
    con.execute("CREATE OR REPLACE TEMP TABLE staging AS SELECT * FROM staging_df")
    before = con.execute("SELECT count(*) FROM silver_ookla").fetchall()[0][0]
    t0 = time.perf_counter()
    affected = con.execute(merge_sql()).fetchall()[0][0]          # rows inserted + rows updated
    secs = time.perf_counter() - t0
    after = con.execute("SELECT count(*) FROM silver_ookla").fetchall()[0][0]
    con.unregister("staging_df")
    inserted = int(after - before)
    return {"inserted": inserted, "updated": int(affected) - inserted, "seconds": round(secs, 2)}


def fingerprint(con, table: str = "silver_ookla") -> tuple[int, str]:
    """(row count, order-independent content hash) of a table: the sum of row hashes, so a duplicated row
    changes it (an XOR would cancel duplicates out)."""
    cols = ", ".join(SILVER_COLS)
    n, h = con.execute(f"SELECT count(*), sum(hash({cols})::HUGEINT) FROM {table}").fetchall()[0]
    return int(n), f"{int(h or 0) % 2 ** 64:016x}"


def tree_sha256(root: Path) -> tuple[int, str]:
    files = sorted(p for p in Path(root).rglob("*.parquet"))
    h = hashlib.sha256()
    for p in files:
        h.update(str(p.relative_to(root)).encode())
        h.update(p.read_bytes())
    return len(files), h.hexdigest()


def run_lakehouse(changed_rows: int = 100, seed: int = 11) -> dict[str, Any]:
    import duckdb

    t0 = time.perf_counter()
    silver = silver_from_bronze(common.read_bronze())
    build_s = time.perf_counter() - t0
    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))
    con.execute("SET enable_progress_bar = false")
    con.execute(DDL)
    rows: list[dict[str, Any]] = []

    def record(step: str, res: dict[str, Any], table: str = "silver_ookla") -> None:
        n, fp = fingerprint(con, table)
        rows.append({"adim": step, "eklenen": res.get("inserted", 0), "guncellenen": res.get("updated", 0),
                     "satir_sayisi": n, "icerik_ozeti": fp, "sure_sn": res.get("seconds", 0.0)})

    record("1. İlk yükleme (MERGE)", merge_load(con, silver))
    record("2. Aynı nesnelerle yeniden yükleme (MERGE)", merge_load(con, silver))
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(silver), changed_rows, replace=False)
    corrected = silver.iloc[idx].copy()
    corrected["download_mbps"] = corrected["download_mbps"] * 1.01        # a re-published object with new values
    record(f"3. Düzeltilmiş nesne ({changed_rows} satır değişti, MERGE)", merge_load(con, corrected))
    record("4. Özgün değerlere dönüş (MERGE)", merge_load(con, silver.iloc[idx]))
    # counter-example: a key-less table loaded twice with INSERT doubles every row
    con.register("silver_df", silver)
    con.execute("CREATE TABLE append_only AS SELECT * FROM silver_df WHERE false")
    for _ in range(2):
        t1 = time.perf_counter()
        con.execute("INSERT INTO append_only SELECT * FROM silver_df")
        secs = round(time.perf_counter() - t1, 2)
    con.unregister("silver_df")
    record("Karşı örnek: anahtarsız tabloya iki kez INSERT", {"inserted": 2 * len(silver), "seconds": secs},
           table="append_only")
    con.execute("DROP TABLE append_only")
    con.close()
    # Parquet layer: writing the same silver partitions twice must give byte-identical files
    pw.write_partitioned(silver, SILVER_PARQUET, ("net_type", "year_quarter"))
    n1, h1 = tree_sha256(SILVER_PARQUET)
    pw.write_partitioned(silver, SILVER_PARQUET, ("net_type", "year_quarter"))
    n2, h2 = tree_sha256(SILVER_PARQUET)
    table = pd.DataFrame(rows)
    out = lg.write_csv(table, common.TABLES / "idempotency.csv")
    first, second = rows[0], rows[1]
    summary = {"silver_rows": int(len(silver)), "silver_build_seconds": round(build_s, 1),
               "first_inserted": first["eklenen"], "rerun_inserted": second["eklenen"],
               "rerun_updated": second["guncellenen"],
               "rerun_same_fingerprint": first["icerik_ozeti"] == second["icerik_ozeti"],
               "corrected_rows": changed_rows, "corrected_updated": rows[2]["guncellenen"],
               "corrected_row_count_same": rows[2]["satir_sayisi"] == first["satir_sayisi"],
               "restored_same_fingerprint": rows[3]["icerik_ozeti"] == first["icerik_ozeti"],
               "append_rows_after_two_loads": rows[4]["satir_sayisi"],
               "parquet_files": n1, "parquet_rewrite_identical": (n1, h1) == (n2, h2),
               "parquet_sha256": h1}
    common.update_summary("idempotency", summary)
    common.log_experiment("idempotent_load", "python -m src.engineering --steps lakehouse",
                          {"changed_rows": changed_rows, "seed": seed, "db": "data/processed/lakehouse.duckdb"},
                          [out], summary)
    return summary
