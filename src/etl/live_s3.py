"""Live, credential-free connection to ``s3://ookla-open-data``.

* **Discovery** - lists the bucket anonymously (pyarrow ``S3FileSystem(anonymous=True)``) and finds
  the most recent quarter published for every network type.
* **Predicate push-down** - reads only the rows inside a bounding box straight from S3, never the
  whole ~380 MB file. Engine ``duckdb`` (default, ``s3://`` via httpfs with no credentials, row-group
  statistics pruning) or ``pyarrow`` (``pyarrow.dataset`` filter on the anonymous S3 filesystem).
  2019-2022 files lack ``tile_x/tile_y`` and are filtered on zoom-6 quadkey prefixes instead.
* **Provenance** - every fetch is fingerprinted with the object's S3 ETag, size and Last-Modified and
  registered in :class:`src.etl.provenance.DataManifest`. A local cache is keyed on the ETag, so a
  re-published object is always re-fetched.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
import requests

from src.etl.provenance import LICENSES, DataManifest, ManifestEntry, utc_now
from src.utils.config import parse_quarter
from src.utils.geo_utils import bbox_quadkey_prefixes, quadkeys_to_lonlat
from src.utils.logger import get_logger

log = get_logger("etl.live_s3")

BUCKET = "ookla-open-data"
REGION = "us-west-2"
HTTPS = f"https://{BUCKET}.s3.amazonaws.com"
RAW_COLUMNS = ["quadkey", "avg_d_kbps", "avg_u_kbps", "avg_lat_ms", "tests", "devices"]


def object_key(net_type: str, yq: str) -> str:
    y, q = parse_quarter(yq)
    m = (q - 1) * 3 + 1
    return f"parquet/performance/type={net_type}/year={y}/quarter={q}/{y}-{m:02d}-01_performance_{net_type}_tiles.parquet"


def _s3fs():
    import pyarrow.fs as pafs

    return pafs.S3FileSystem(anonymous=True, region=REGION)


def list_quarters(net_type: str = "fixed") -> list[str]:
    """All quarters present in the bucket for ``net_type`` (anonymous listing)."""
    import pyarrow.fs as pafs

    fs = _s3fs()
    base = f"{BUCKET}/parquet/performance/type={net_type}/"
    out: list[str] = []
    for y in fs.get_file_info(pafs.FileSelector(base, recursive=False)):
        ym = re.search(r"year=(\d{4})$", y.path)
        if not ym:
            continue
        for q in fs.get_file_info(pafs.FileSelector(y.path + "/", recursive=False)):
            qm = re.search(r"quarter=(\d)$", q.path)
            if qm:
                out.append(f"{ym.group(1)}Q{qm.group(1)}")
    return sorted(out, key=parse_quarter)


def latest_quarter(net_types: Sequence[str] = ("fixed", "mobile")) -> str:
    """Most recent quarter available for *all* requested network types."""
    common = None
    for nt in net_types:
        qs = set(list_quarters(nt))
        common = qs if common is None else common & qs
    if not common:
        raise RuntimeError("No common quarter found in s3://ookla-open-data")
    return max(common, key=parse_quarter)


def resolve_quarter_spec(spec: str | Sequence[str], net_types: Sequence[str] = ("fixed", "mobile")) -> list[str]:
    """Expand 'latest' and '2019Q1..latest' against the live bucket."""
    from src.utils.config import quarter_range

    if isinstance(spec, str):
        if "latest" in spec:
            spec = spec.replace("latest", latest_quarter(net_types))
        return quarter_range(spec) if ".." in spec else [spec]
    latest = None
    out = []
    for s in spec:
        if s == "latest":
            latest = latest or latest_quarter(net_types)
            out.append(latest)
        else:
            out.append(s)
    return list(dict.fromkeys(out))


@dataclass
class ObjectMeta:
    key: str
    s3_uri: str
    https_url: str
    size: int
    etag: str
    last_modified: str


def head_object(net_type: str, yq: str, timeout: int = 30) -> ObjectMeta:
    key = object_key(net_type, yq)
    r = requests.head(f"{HTTPS}/{key}", timeout=timeout)
    if r.status_code == 404:
        raise FileNotFoundError(f"s3://{BUCKET}/{key} does not exist")
    r.raise_for_status()
    return ObjectMeta(key=key, s3_uri=f"s3://{BUCKET}/{key}", https_url=f"{HTTPS}/{key}",
                      size=int(r.headers.get("Content-Length", 0)), etag=r.headers.get("ETag", "").strip('"'),
                      last_modified=r.headers.get("Last-Modified", ""))


@dataclass
class LiveOoklaClient:
    cache_dir: Path = Path("data/raw/ookla")
    engine: str = "duckdb"            # "duckdb" | "pyarrow"
    max_attempts: int = 3

    def _cache_paths(self, net_type: str, yq: str, bbox: Sequence[float], etag: str) -> tuple[Path, Path]:
        tag = "_".join(f"{v:g}" for v in bbox)
        stem = self.cache_dir / net_type / f"{yq}_{tag}_{etag[:12]}"
        return stem.with_suffix(".parquet"), stem.with_suffix(".fetch.json")

    def fetch_bbox(self, net_type: str, yq: str, bbox: Sequence[float], manifest: DataManifest | None = None,
                   force: bool = False) -> pd.DataFrame:
        """Raw Ookla rows inside ``bbox`` (centroid test), fetched live or from the cache.

        The cache is used only when its ``.fetch.json`` records the object's current ETag (and the same bbox, when
        recorded): a re-published object or another bbox triggers a fresh live read instead of serving stale rows."""
        meta = head_object(net_type, yq)
        data_p, info_p = self._cache_paths(net_type, yq, bbox, meta.etag)
        info = json.loads(info_p.read_text(encoding="utf-8")) if info_p.exists() else {}
        cache_ok = (data_p.exists() and info.get("etag") == meta.etag
                    and [float(v) for v in info.get("bbox", bbox)] == [float(v) for v in bbox])
        if cache_ok and not force:
            raw = pd.read_parquet(data_p)
            live = False
        else:
            t0 = time.time()
            raw = None
            for attempt in range(1, self.max_attempts + 1):
                try:
                    raw = self._duckdb(meta.s3_uri, bbox) if self.engine == "duckdb" else self._pyarrow(meta.key, bbox)
                    break
                except Exception as err:  # noqa: BLE001 - network I/O from DuckDB/pyarrow
                    if attempt == self.max_attempts:
                        raise
                    wait = 15 * attempt
                    log.warning("s3 %s %s attempt %d/%d failed (%s); retrying in %ds", net_type, yq, attempt,
                                self.max_attempts, str(err)[:120], wait)
                    time.sleep(wait)
            info = {"fetched_at_utc": utc_now(), "seconds": round(time.time() - t0, 2), "engine": self.engine,
                    "etag": meta.etag, "bbox": [float(v) for v in bbox]}
            data_p.parent.mkdir(parents=True, exist_ok=True)
            raw.to_parquet(data_p, index=False)
            info_p.write_text(json.dumps(info), encoding="utf-8")
            live = True
            log.info("LIVE s3 %s %s: %d rows in bbox (%.1fs, %s, ETag %s)", net_type, yq, len(raw), info["seconds"],
                     self.engine, meta.etag[:12])
        prev = manifest.entries.get(f"ookla/{net_type}/{yq}") if manifest is not None else None
        if prev is not None and prev.fingerprint == meta.etag and prev.live and not live:
            return raw            # already fetched live earlier in this run (e.g. by the parallel prefetch)
        if manifest is not None:
            manifest.add(ManifestEntry(
                dataset_id=f"ookla/{net_type}/{yq}", source="Ookla Open Data (Speedtest Intelligence tiles)",
                uri=meta.s3_uri, access=f"anonymous S3, {info['engine']} predicate push-down on bbox {list(bbox)}",
                fetched_at_utc=info["fetched_at_utc"], fingerprint=meta.etag, fingerprint_type="s3_etag",
                license=LICENSES["ookla"], rows_raw=len(raw), bytes_source=meta.size,
                source_last_modified=meta.last_modified, live=live,
                notes="" if live else f"served from local cache of the live fetch at {info['fetched_at_utc']} (same ETag)",
                extra={"fetch_seconds": info["seconds"], "bbox": list(bbox)}))
        return raw

    # ------------------------------------------------------------------ engines
    @staticmethod
    def _where(cols: set[str], bbox: Sequence[float]) -> str:
        lon0, lat0, lon1, lat1 = bbox
        if {"tile_x", "tile_y"} <= cols:
            return f"tile_x BETWEEN {lon0} AND {lon1} AND tile_y BETWEEN {lat0} AND {lat1}"
        prefixes = ",".join(f"'{p}'" for p in bbox_quadkey_prefixes(bbox, 6))
        return f"substr(quadkey, 1, 6) IN ({prefixes})"

    @classmethod
    def _duckdb(cls, s3_uri: str, bbox: Sequence[float]) -> pd.DataFrame:
        import duckdb

        con = duckdb.connect()
        con.execute(f"INSTALL httpfs; LOAD httpfs; SET s3_region='{REGION}'; SET enable_progress_bar=false; "
                    "SET http_timeout=120; SET http_retries=8; SET http_retry_wait_ms=1000; SET http_retry_backoff=2.0;")
        cols = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{s3_uri}')").fetchall()}
        df = con.execute(f"SELECT {', '.join(RAW_COLUMNS)} FROM read_parquet('{s3_uri}') "
                         f"WHERE {cls._where(cols, bbox)}").df()
        con.close()
        return _exact_bbox(df, bbox)

    @staticmethod
    def _pyarrow(key: str, bbox: Sequence[float]) -> pd.DataFrame:
        import pyarrow.compute as pc
        import pyarrow.dataset as ds

        dset = ds.dataset(f"{BUCKET}/{key}", filesystem=_s3fs(), format="parquet")
        lon0, lat0, lon1, lat1 = bbox
        names = set(dset.schema.names)
        if {"tile_x", "tile_y"} <= names:
            flt = (ds.field("tile_x") >= lon0) & (ds.field("tile_x") <= lon1) & \
                  (ds.field("tile_y") >= lat0) & (ds.field("tile_y") <= lat1)
        else:
            flt = pc.is_in(pc.utf8_slice_codeunits(ds.field("quadkey"), 0, 6),
                           value_set=__import__("pyarrow").array(bbox_quadkey_prefixes(bbox, 6)))
        return _exact_bbox(dset.to_table(columns=RAW_COLUMNS, filter=flt).to_pandas(), bbox)


def prefetch(jobs: Sequence[tuple[str, str]], bbox: Sequence[float], cache_dir: Path, manifest: DataManifest | None = None,
             workers: int = 4, engine: str = "duckdb") -> dict[tuple[str, str], int]:
    """Fetch many (net_type, quarter) objects concurrently. 2019-2022 files hold a single row group, so no
    predicate can skip bytes there; parallel streams keep the wall-clock time network-bound, not serial."""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    client = LiveOoklaClient(Path(cache_dir), engine)
    out: dict[tuple[str, str], int] = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(client.fetch_bbox, nt, q, bbox, manifest): (nt, q) for nt, q in jobs}
        for f in as_completed(futs):
            try:
                out[futs[f]] = len(f.result())
            except Exception as err:  # noqa: BLE001 - one failed object must not abort the panel
                log.error("prefetch failed for %s %s: %s", *futs[f], str(err)[:200])
                out[futs[f]] = -1
    return out


def _exact_bbox(df: pd.DataFrame, bbox: Sequence[float]) -> pd.DataFrame:
    lon, lat = quadkeys_to_lonlat(df["quadkey"].to_numpy())
    lon0, lat0, lon1, lat1 = bbox
    keep = (lon >= lon0) & (lon <= lon1) & (lat >= lat0) & (lat <= lat1)
    return df.loc[np.asarray(keep)].reset_index(drop=True)


def live_status(bbox: Sequence[float], net_types: Sequence[str] = ("fixed", "mobile")) -> dict:
    """Small, fast health check used by the dashboard: latest quarter + object metadata (no data read)."""
    t0 = time.time()
    latest = latest_quarter(net_types)
    objs = {nt: head_object(nt, latest).__dict__ for nt in net_types}
    return {"checked_at_utc": utc_now(), "latest_quarter": latest, "objects": objs,
            "n_quarters_fixed": len(list_quarters("fixed")), "seconds": round(time.time() - t0, 2), "bbox": list(bbox)}
