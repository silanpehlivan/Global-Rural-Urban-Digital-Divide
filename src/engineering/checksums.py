"""SHA-256 list of the downloaded raw files (``data/raw``) and an offline check against it.

The raw data is not shipped in the submission package; this list is. ``python -m src.engineering --steps checksums``
writes ``results/raw_data_sha256.csv`` (path, bytes, Parquet row count, SHA-256); ``--steps verify`` recomputes every
hash and reports missing, changed or new files, so anyone who re-downloads the data can prove it is the same data.
The S3 ETags, URIs and fetch times of the same objects are in ``results/data_manifest.json``.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from src.engineering import common
from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT

RAW = PROJECT_ROOT / "data" / "raw"
SUMS = common.RESULTS / "raw_data_sha256.csv"
MANIFEST = common.RESULTS / "data_manifest.json"


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def _rows(path: Path) -> int | None:
    if path.suffix == ".parquet":
        return pq.ParquetFile(path).metadata.num_rows
    return None


def scan(root: Path = RAW) -> pd.DataFrame:
    files = sorted(p for p in root.rglob("*") if p.is_file())
    return pd.DataFrame([{"dosya": p.relative_to(PROJECT_ROOT).as_posix(), "klasor": p.parent.relative_to(root).as_posix(),
                          "bayt": p.stat().st_size, "satir": _rows(p), "sha256": sha256(p)} for p in files])


def run_checksums() -> dict:
    t0 = common.utc_now()
    df = scan()
    lg.write_csv(df, SUMS)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    ookla = [d for d in manifest["datasets"] if d["dataset_id"].startswith("ookla/")]
    out = {"n_files": int(len(df)), "total_bytes": int(df["bayt"].sum()),
           "by_folder": {k: int(v) for k, v in df.groupby("klasor").size().items()},
           "ookla_parquet_files": int(df["dosya"].str.endswith(".parquet").sum()),
           "ookla_parquet_rows": int(df.loc[df["dosya"].str.startswith("data/raw/ookla"), "satir"].fillna(0).sum()),
           "ookla_source_objects": len(ookla), "ookla_source_bytes": int(sum(d.get("bytes_source") or 0 for d in ookla)),
           "ookla_source_rows_bbox": int(sum(d["rows_raw"] for d in ookla)), "file": SUMS.relative_to(PROJECT_ROOT).as_posix()}
    common.update_summary("raw_data", out)
    common.log_experiment("checksums", "python -m src.engineering --steps checksums", {"root": "data/raw"},
                          [SUMS], {k: out[k] for k in ("n_files", "total_bytes", "ookla_source_bytes")})
    out["started_utc"] = t0
    return out


def verify() -> dict:
    """Compare ``data/raw`` with the stored list; nothing is rewritten."""
    stored = pd.read_csv(SUMS)
    now = scan()
    merged = stored.merge(now, on="dosya", how="outer", suffixes=("_liste", "_disk"), indicator=True)
    missing = merged.loc[merged["_merge"] == "left_only", "dosya"].tolist()
    new = merged.loc[merged["_merge"] == "right_only", "dosya"].tolist()
    both = merged[merged["_merge"] == "both"]
    changed = both.loc[both["sha256_liste"] != both["sha256_disk"], "dosya"].tolist()
    out = {"checked": int(len(both)), "missing": missing, "new": new, "changed": changed,
           "ok": not (missing or new or changed)}
    print(f"verify: {out['checked']} files checked, {len(missing)} missing, {len(new)} new, {len(changed)} changed")
    return out
