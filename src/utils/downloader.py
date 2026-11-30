"""Cached HTTP downloads for public open-data sources."""
from __future__ import annotations

import time
from pathlib import Path

import requests

from src.utils.logger import get_logger

log = get_logger("downloader")
_UA = "GRUDD-research-pipeline/1.0 (academic, non-commercial)"


def cached_download(url: str, dest: str | Path, min_bytes: int = 64, retries: int = 3,
                    timeout: int = 120) -> Path | None:
    """Download ``url`` to ``dest`` once; return the path, or ``None`` on HTTP 404.

    Files smaller than ``min_bytes`` are treated as failed downloads and fetched again.
    """
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size >= min_bytes:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with requests.get(url, stream=True, timeout=timeout, headers={"User-Agent": _UA}) as r:
                if r.status_code == 404:
                    log.warning("404 Not Found: %s", url)
                    return None
                r.raise_for_status()
                with open(tmp, "wb") as fh:
                    for chunk in r.iter_content(chunk_size=1 << 20):
                        fh.write(chunk)
            if tmp.stat().st_size < min_bytes:
                raise IOError(f"Downloaded file too small ({tmp.stat().st_size} B): {url}")
            tmp.replace(dest)
            log.info("Downloaded %s (%.1f MB)", dest.name, dest.stat().st_size / 1e6)
            return dest
        except (requests.RequestException, IOError) as err:
            last_err = err
            log.warning("Download attempt %d/%d failed for %s: %s", attempt, retries, url, err)
            time.sleep(2 * attempt)
    raise RuntimeError(f"Could not download {url}: {last_err}")
