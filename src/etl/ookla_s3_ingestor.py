"""Ookla Open Data ingestion (anonymous S3: ``s3://ookla-open-data``).

* sample mode - DuckDB ``httpfs`` reads only the bbox rows of one quarter straight from the
  public HTTPS endpoint (column pruning + predicate push-down, ~10 s per file);
* full mode   - Spark reads every quarter 2019Q1-2026Q3 from ``s3a://`` and decodes quadkeys
  and H3 indices with vectorised pandas UDFs.

Output schema (both modes):
    quadkey, lon, lat, download_mbps, upload_mbps, latency_ms, tests, devices,
    net_type, year_quarter, h3_r7, h3_r8
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from src.utils.config import parse_quarter
from src.utils.geo_utils import bbox_quadkey_prefixes, latlng_to_h3, quadkeys_to_lonlat
from src.utils.logger import get_logger

log = get_logger("etl.ookla")

OUTPUT_COLUMNS = ["quadkey", "lon", "lat", "download_mbps", "upload_mbps", "latency_ms", "tests",
                  "devices", "net_type", "year_quarter", "h3_r7", "h3_r8"]


def ookla_key(net_type: str, year: int, quarter: int) -> str:
    """Object key inside the bucket, e.g. parquet/performance/type=fixed/year=2024/quarter=1/2024-01-01_..."""
    if net_type not in ("fixed", "mobile"):
        raise ValueError(f"net_type must be fixed|mobile, got {net_type}")
    month = (quarter - 1) * 3 + 1
    return (f"parquet/performance/type={net_type}/year={year}/quarter={quarter}/"
            f"{year}-{month:02d}-01_performance_{net_type}_tiles.parquet")


@dataclass
class OoklaS3Ingestor:
    https_base: str = "https://ookla-open-data.s3.amazonaws.com"
    s3a_base: str = "s3a://ookla-open-data"
    cache_dir: Path = Path("data/raw/ookla")
    h3_resolutions: tuple[int, int] = (7, 8)

    @classmethod
    def from_config(cls, cfg: dict[str, Any], raw_dir: Path) -> "OoklaS3Ingestor":
        o = cfg["ookla"]
        return cls(https_base=o["https_base"], s3a_base=o["s3a_base"], cache_dir=Path(raw_dir) / "ookla",
                   h3_resolutions=(cfg["h3"]["global_res"], cfg["h3"]["turkey_res"]))

    def https_url(self, net_type: str, yq: str) -> str:
        return f"{self.https_base}/{ookla_key(net_type, *parse_quarter(yq))}"

    def s3a_url(self, net_type: str, yq: str) -> str:
        return f"{self.s3a_base}/{ookla_key(net_type, *parse_quarter(yq))}"

    # ------------------------------------------------------------------ sample mode (live anonymous S3)
    def read_bbox(self, net_type: str, yq: str, bbox: Sequence[float], manifest=None, force: bool = False,
                  engine: str = "duckdb") -> pd.DataFrame:
        """Fetch the tiles of one quarter inside ``bbox`` live from ``s3://ookla-open-data`` and normalise them.

        Uses :class:`src.etl.live_s3.LiveOoklaClient` (anonymous S3, predicate push-down, ETag-keyed cache)
        and records rows before/after cleaning in the data manifest.
        """
        from src.engineering.quality import RULES, gate, gate_context
        from src.etl.live_s3 import LiveOoklaClient
        from src.utils.license_guard import write_parquet

        raw = LiveOoklaClient(self.cache_dir, engine).fetch_bbox(net_type, yq, bbox, manifest, force=force)
        # bronze quality gate: rows breaking a "hata" rule go to quarantine instead of the silver layer
        passed, quarantined, qstats = gate(raw.assign(net_type=net_type, year_quarter=yq),
                                           {**gate_context(), "bbox": list(bbox)})
        if len(quarantined):
            write_parquet(quarantined, Path(self.cache_dir).parents[1] / "processed" / "quarantine"
                          / f"ookla_{net_type}_{yq}.parquet")
            log.warning("Ookla %s %s: %d rows quarantined %s", net_type, yq, len(quarantined), qstats["violations"])
        clean = self.normalize(passed, net_type, yq)
        if manifest is not None:
            e = manifest.entries[f"ookla/{net_type}/{yq}"]
            e.rows_clean = len(clean)
            e.cleaned_share = round(1 - len(clean) / max(len(raw), 1), 6)
            e.extra["cleaning_rule"] = "drop tiles with avg_d_kbps <= 0 or tests <= 0"
            e.extra["quality_gate"] = {"rules": len(RULES), "quarantined": int(len(quarantined))}
        return clean

    @staticmethod
    def _duckdb_bbox_query(url: str, bbox: Sequence[float]) -> pd.DataFrame:
        import duckdb

        lon0, lat0, lon1, lat1 = bbox
        con = duckdb.connect()
        con.execute("INSTALL httpfs; LOAD httpfs; SET enable_progress_bar=false;")
        cols = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{url}')").fetchall()}
        base_cols = "quadkey, avg_d_kbps, avg_u_kbps, avg_lat_ms, tests, devices"
        if {"tile_x", "tile_y"} <= cols:              # 2023+ files carry tile centroids
            sql = (f"SELECT {base_cols} FROM read_parquet('{url}') "
                   f"WHERE tile_x BETWEEN {lon0} AND {lon1} AND tile_y BETWEEN {lat0} AND {lat1}")
        else:                                         # 2019-2022 files: quadkey-prefix filter
            prefixes = ",".join(f"'{p}'" for p in bbox_quadkey_prefixes(bbox, 6))
            sql = f"SELECT {base_cols} FROM read_parquet('{url}') WHERE substr(quadkey, 1, 6) IN ({prefixes})"
        df = con.execute(sql).df()
        con.close()
        lon, lat = quadkeys_to_lonlat(df["quadkey"].to_numpy())
        keep = (lon >= lon0) & (lon <= lon1) & (lat >= lat0) & (lat <= lat1)
        return df.loc[keep].reset_index(drop=True)

    def normalize(self, raw: pd.DataFrame, net_type: str, yq: str) -> pd.DataFrame:
        """Unit conversion (kbps -> Mbps), quadkey decoding and H3 indexing."""
        df = pd.DataFrame({"quadkey": raw["quadkey"].astype(str)})
        df["lon"], df["lat"] = quadkeys_to_lonlat(df["quadkey"].to_numpy())
        df["download_mbps"] = raw["avg_d_kbps"].to_numpy(dtype=float) / 1000.0
        df["upload_mbps"] = raw["avg_u_kbps"].to_numpy(dtype=float) / 1000.0
        df["latency_ms"] = raw["avg_lat_ms"].to_numpy(dtype=float)
        df["tests"] = raw["tests"].to_numpy(dtype=np.int64)
        df["devices"] = raw["devices"].to_numpy(dtype=np.int64)
        df["net_type"] = net_type
        df["year_quarter"] = yq
        r_glob, r_tr = self.h3_resolutions
        df[f"h3_r{r_glob}"] = latlng_to_h3(df["lat"], df["lon"], r_glob)
        df[f"h3_r{r_tr}"] = latlng_to_h3(df["lat"], df["lon"], r_tr)
        df = df[(df["download_mbps"] > 0) & (df["tests"] > 0)]
        return df.rename(columns={f"h3_r{r_glob}": "h3_r7", f"h3_r{r_tr}": "h3_r8"})[OUTPUT_COLUMNS] \
            .reset_index(drop=True)

    # ------------------------------------------------------------------ full mode (Spark)
    def read_spark(self, spark, net_types: Sequence[str], quarters: Sequence[str]):
        """Union of all requested quarters as a normalised Spark DataFrame (lazy)."""
        from functools import reduce

        from pyspark.sql import functions as F

        frames = []
        for nt in net_types:
            for yq in quarters:
                sdf = (spark.read.parquet(self.s3a_url(nt, yq))
                       .select("quadkey", "avg_d_kbps", "avg_u_kbps", "avg_lat_ms", "tests", "devices")
                       .withColumn("net_type", F.lit(nt)).withColumn("year_quarter", F.lit(yq)))
                frames.append(sdf)
        sdf = reduce(lambda a, b: a.unionByName(b), frames)
        return spark_normalize(sdf, self.h3_resolutions)


def spark_normalize(sdf, h3_resolutions: tuple[int, int] = (7, 8)):
    """Spark equivalent of :meth:`OoklaS3Ingestor.normalize` using vectorised pandas UDFs."""
    from pyspark.sql import functions as F
    from pyspark.sql.functions import pandas_udf

    @pandas_udf("double")
    def qk_lon(q: pd.Series) -> pd.Series:
        return pd.Series(quadkeys_to_lonlat(q.to_numpy())[0])

    @pandas_udf("double")
    def qk_lat(q: pd.Series) -> pd.Series:
        return pd.Series(quadkeys_to_lonlat(q.to_numpy())[1])

    def h3_udf(res: int):
        @pandas_udf("string")
        def _f(lat: pd.Series, lon: pd.Series) -> pd.Series:
            return pd.Series(latlng_to_h3(lat, lon, res))
        return _f

    r_glob, r_tr = h3_resolutions
    out = (sdf.withColumn("lon", qk_lon("quadkey")).withColumn("lat", qk_lat("quadkey"))
              .withColumn("download_mbps", F.col("avg_d_kbps") / 1000.0)
              .withColumn("upload_mbps", F.col("avg_u_kbps") / 1000.0)
              .withColumn("latency_ms", F.col("avg_lat_ms").cast("double"))
              .withColumn("h3_r7", h3_udf(r_glob)("lat", "lon"))
              .withColumn("h3_r8", h3_udf(r_tr)("lat", "lon"))
              .where((F.col("download_mbps") > 0) & (F.col("tests") > 0)))
    return out.select(*OUTPUT_COLUMNS)
