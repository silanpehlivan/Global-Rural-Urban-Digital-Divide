"""Auditable data lineage: ``results/data_manifest.json``.

Every dataset the pipeline touches gets one entry with: source URI, access method, UTC fetch time,
content fingerprint (S3 ETag or SHA-256), row counts before/after cleaning, cleaned share and license.
A reviewer can re-check any entry independently (e.g. ``aws s3api head-object --no-sign-request``
returns the same ETag, ``certutil -hashfile <file> SHA256`` the same hash).
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from src.utils.logger import get_logger

log = get_logger("etl.provenance")

LICENSES: dict[str, str] = {
    "ookla": "CC BY-NC-SA 4.0",
    "mlab": "M-Lab open data (CC0 1.0), attribution requested; BigQuery terms for test-level access",
    "worldpop": "CC BY 4.0",
    "ghsl": "CC BY 4.0 (JRC)",
    "natural_earth": "Public domain",
    "gadm": "GADM licence: free for academic / non-commercial use",
    "terrain": "AWS Terrain Tiles (multi-source, attribution)",
    "btk": "Resmî kamu verisi - kaynak gösterilerek kullanılır",
    "derived": "CC BY-NC-SA 4.0 (derived from Ookla Open Data)",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def utc_from_timestamp(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def file_sha256(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def files_sha256(paths: Iterable[str | Path]) -> tuple[str, int]:
    """Order-independent combined fingerprint of many files (sha256 of sorted per-file hashes)."""
    hashes = sorted(file_sha256(p) for p in paths)
    return hashlib.sha256("".join(hashes).encode()).hexdigest(), len(hashes)


@dataclass
class ManifestEntry:
    dataset_id: str
    source: str
    uri: str
    access: str                       # e.g. "anonymous S3 (DuckDB httpfs predicate push-down)"
    fetched_at_utc: str
    fingerprint: str                  # S3 ETag or sha256
    fingerprint_type: str             # "s3_etag" | "sha256" | "sha256_combined"
    license: str
    rows_raw: int | None = None
    rows_clean: int | None = None
    cleaned_share: float | None = None
    bytes_source: int | None = None
    source_last_modified: str | None = None
    live: bool = True                 # False when served from a verified local cache of an earlier live fetch
    notes: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class DataManifest:
    path: Path
    entries: dict[str, ManifestEntry] = field(default_factory=dict)
    run: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def open(cls, path: str | Path) -> "DataManifest":
        path = Path(path)
        m = cls(path)
        if path.exists():
            raw = json.loads(path.read_text(encoding="utf-8"))
            m.run = {k: v for k, v in raw.get("run", {}).items() if k not in ("python", "platform")}
            for e in raw.get("datasets", []):
                m.entries[e["dataset_id"]] = ManifestEntry(**e)
        return m

    def add(self, entry: ManifestEntry) -> ManifestEntry:
        if entry.rows_raw and entry.rows_clean is not None and entry.cleaned_share is None:
            entry.cleaned_share = round(1 - entry.rows_clean / entry.rows_raw, 6)
        self.entries[entry.dataset_id] = entry
        return entry

    def add_file(self, dataset_id: str, source: str, path: str | Path, uri: str, license_key: str,
                 access: str = "HTTPS download (no key)", **kw: Any) -> ManifestEntry:
        p = Path(path)
        return self.add(ManifestEntry(dataset_id=dataset_id, source=source, uri=uri, access=access,
                                      fetched_at_utc=utc_from_timestamp(p.stat().st_mtime), fingerprint=file_sha256(p),
                                      fingerprint_type="sha256", license=LICENSES[license_key],
                                      bytes_source=p.stat().st_size, **kw))

    def save(self) -> Path:
        from src.utils.license_guard import license_metadata

        self.path.parent.mkdir(parents=True, exist_ok=True)
        live = [e for e in self.entries.values() if e.live]
        payload = {
            "generated_at_utc": utc_now(),
            "run": {**self.run, "python": sys.version.split()[0], "platform": platform.platform()},
            "summary": {"n_datasets": len(self.entries), "n_live_fetches": len(live),
                        "total_rows_raw": int(sum(e.rows_raw or 0 for e in self.entries.values())),
                        "total_rows_clean": int(sum(e.rows_clean or 0 for e in self.entries.values()))},
            "how_to_verify": {
                "ookla_etag": "aws s3api head-object --no-sign-request --bucket ookla-open-data --key <key>  (or HTTPS HEAD)",
                "sha256": "certutil -hashfile <file> SHA256  |  sha256sum <file>",
            },
            "datasets": [asdict(e) for e in sorted(self.entries.values(), key=lambda x: x.dataset_id)],
            "_license": license_metadata(),
        }
        self.path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        log.info("Data manifest: %d datasets (%d live) -> %s", len(self.entries), len(live), self.path)
        return self.path
