"""Hive-style partitioned Parquet layers: ``<root>/year_quarter=YYYYQn/country_code=CC/part-*.parquet``.

Two engines write the *same* layout:
* ``spark``   - ``DataFrame.write.partitionBy(...)`` (cluster / Linux / Windows with winutils);
* ``pyarrow`` - ``pyarrow.dataset.write_dataset`` (laptop, Windows without Hadoop binaries).
Every file carries the CC BY-NC-SA 4.0 schema metadata (see ``license_guard``).
"""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

import pandas as pd

from src.utils.license_guard import NOTICE, stamp_arrow_table
from src.utils.logger import get_logger
from src.utils.spark_session import spark_can_write_files

log = get_logger("etl.partition")
DEFAULT_PARTITIONS: tuple[str, str] = ("year_quarter", "country_code")


def write_partitioned(df: pd.DataFrame, root: str | Path, partition_cols: Sequence[str] = DEFAULT_PARTITIONS,
                      compression: str = "zstd") -> Path:
    """Write a pandas DataFrame as a partitioned, license-stamped Parquet dataset (overwrites partitions).

    Rows keep their input order (``preserve_order``), so writing the same frame twice gives byte-identical files."""
    import pyarrow as pa
    import pyarrow.dataset as ds

    root = Path(root)
    missing = [c for c in partition_cols if c not in df.columns]
    if missing:
        raise KeyError(f"Partition columns missing: {missing}")
    d = df.copy()
    for c in partition_cols:
        d[c] = d[c].astype(str)
    table = stamp_arrow_table(pa.Table.from_pandas(d, preserve_index=False))
    part_schema = pa.schema([table.schema.field(c) for c in partition_cols])
    ds.write_dataset(table, root, format="parquet", partitioning=ds.partitioning(part_schema, flavor="hive"),
                     existing_data_behavior="delete_matching", basename_template="part-{i}.parquet",
                     preserve_order=True,
                     file_options=ds.ParquetFileFormat().make_write_options(compression=compression))
    (root / "_LICENSE.txt").write_text(NOTICE + "\n", encoding="utf-8")
    log.info("Wrote %d rows -> %s (partitions: %s)", len(df), root, " x ".join(partition_cols))
    return root


def write_partitioned_spark(sdf, root: str | Path, partition_cols: Sequence[str] = DEFAULT_PARTITIONS,
                            compression: str = "zstd") -> Path:
    """Spark writer (dynamic partition overwrite)."""
    if not spark_can_write_files():
        raise RuntimeError("Spark file writes need HADOOP_HOME/winutils on Windows; use write_partitioned().")
    (sdf.repartition(*partition_cols).write.mode("overwrite")
        .option("compression", compression).option("partitionOverwriteMode", "dynamic")
        .partitionBy(*partition_cols).parquet(str(root)))
    Path(root).mkdir(parents=True, exist_ok=True)
    (Path(root) / "_LICENSE.txt").write_text(NOTICE + "\n", encoding="utf-8")
    return Path(root)


def read_partitioned(root: str | Path, filters: list[tuple] | None = None,
                     columns: Sequence[str] | None = None) -> pd.DataFrame:
    """Read a partitioned dataset back (partition pruning via ``filters``)."""
    import pyarrow.dataset as ds

    dataset = ds.dataset(str(root), format="parquet", partitioning="hive")
    expr = None
    for col, op, val in filters or []:
        f = ds.field(col)
        term = {"==": f == val, "in": f.isin(val), "!=": f != val}[op]
        expr = term if expr is None else expr & term
    return dataset.to_table(filter=expr, columns=list(columns) if columns else None).to_pandas()


def list_partitions(root: str | Path) -> list[dict[str, str]]:
    out = []
    for p in sorted(Path(root).glob("*=*/*=*")):
        if p.is_dir():
            out.append(dict(part.split("=", 1) for part in p.relative_to(root).parts))
    return out
