"""Paths, the bronze reader, timing, the experiment log and the machine record shared by the engineering steps."""
from __future__ import annotations

import json
import os
import platform
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT

RAW_OOKLA = PROJECT_ROOT / "data" / "raw" / "ookla"
PROCESSED = PROJECT_ROOT / "data" / "processed"
TABLES = PROJECT_ROOT / "outputs" / "tables"
SPARK_OUT = PROJECT_ROOT / "outputs" / "spark"
RESULTS = PROJECT_ROOT / "results"
BENCH = RESULTS / "bench"
SUMMARY = RESULTS / "engineering_summary.json"
EXPERIMENT_LOG = RESULTS / "experiment_log.jsonl"
MACHINE = RESULTS / "machine_spec.json"
BRONZE_COLS = ["quadkey", "avg_d_kbps", "avg_u_kbps", "avg_lat_ms", "tests", "devices"]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def bronze_files() -> list[Path]:
    """Cached bronze objects: ``data/raw/ookla/<net_type>/<quarter>_<bbox>.parquet`` (bbox slice of each S3 object)."""
    return sorted(RAW_OOKLA.glob("*/*.parquet"))


def read_bronze(files: list[Path] | None = None) -> pd.DataFrame:
    """All bronze rows with their partition keys (net type from the folder, quarter from the file name)."""
    frames = []
    for f in files or bronze_files():
        d = pd.read_parquet(f)
        d["net_type"] = f.parent.name
        d["year_quarter"] = f.name.split("_")[0]
        frames.append(d)
    if not frames:
        raise FileNotFoundError(f"no bronze objects under {RAW_OOKLA}; run the pipeline first")
    return pd.concat(frames, ignore_index=True)


def git_revision() -> str:
    try:
        out = subprocess.run(["git", "describe", "--always", "--dirty"], cwd=PROJECT_ROOT, capture_output=True,
                             text=True, timeout=20)
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def timed(fn: Callable[[], Any], repeat: int = 3) -> tuple[list[float], Any]:
    """Run ``fn`` ``repeat`` times; return the wall-clock seconds of every run and the last result."""
    secs, out = [], None
    for _ in range(repeat):
        t0 = time.perf_counter()
        out = fn()
        secs.append(time.perf_counter() - t0)
    return secs, out


def load_summary() -> dict[str, Any]:
    if not SUMMARY.exists():
        return {}
    s = json.loads(SUMMARY.read_text(encoding="utf-8"))
    s.pop("_license", None)
    return s


def update_summary(section: str, payload: dict[str, Any]) -> None:
    """Write one section of ``results/engineering_summary.json`` (other sections are kept)."""
    s = load_summary()
    s[section] = payload
    s["updated_utc"] = utc_now()
    s["git_revision"] = git_revision()
    lg.write_json(s, SUMMARY)


def log_experiment(experiment: str, command: str, params: dict[str, Any], outputs: list[Path],
                   result: dict[str, Any]) -> None:
    """Append one record to the experiment log (``results/experiment_log.jsonl``)."""
    rec = {"utc": utc_now(), "experiment": experiment, "command": command, "git_revision": git_revision(),
           "params": params, "outputs": [str(Path(p).relative_to(PROJECT_ROOT)).replace("\\", "/") for p in outputs],
           "result": result}
    EXPERIMENT_LOG.parent.mkdir(parents=True, exist_ok=True)
    with EXPERIMENT_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False, default=lg._json_default) + "\n")


def _powershell(cmd: str) -> str:
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=60)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def machine_spec() -> dict[str, Any]:
    """Hardware and software of the machine that produced the measurements (no host or user names)."""
    import duckdb
    import psutil
    import pyspark
    import torch

    cpu = platform.processor()
    disk_media = ""
    if os.name == "nt":
        cpu = _powershell("(Get-CimInstance Win32_Processor | Select-Object -First 1).Name") or cpu
        drive = str(PROJECT_ROOT.drive).rstrip(":")
        disk_media = _powershell(
            f"(Get-Partition -DriveLetter {drive} | Get-Disk | Get-PhysicalDisk | Select-Object -First 1).MediaType")
    try:
        java = subprocess.run(["java", "-version"], capture_output=True, text=True, timeout=30).stderr.splitlines()[0]
    except (OSError, subprocess.SubprocessError, IndexError):
        java = ""
    freq = psutil.cpu_freq()
    vm = psutil.virtual_memory()
    du = psutil.disk_usage(str(PROJECT_ROOT))
    return {
        "recorded_utc": utc_now(), "os": platform.platform(), "cpu": cpu.strip(),
        "physical_cores": psutil.cpu_count(logical=False), "logical_cores": psutil.cpu_count(logical=True),
        "cpu_max_mhz": round(freq.max, 0) if freq else None,
        "ram_gib": round(vm.total / 1024 ** 3, 1), "disk_total_gib": round(du.total / 1024 ** 3, 0),
        "disk_free_gib": round(du.free / 1024 ** 3, 0), "disk_media": disk_media or "bilinmiyor",
        "python": platform.python_version(), "java": java, "spark": pyspark.__version__,
        "spark_master": "local[*]", "duckdb": duckdb.__version__, "pandas": pd.__version__,
        "numpy": np.__version__, "torch": torch.__version__, "gpu_used": bool(torch.cuda.is_available()),
    }


def write_machine_spec() -> dict[str, Any]:
    spec = machine_spec()
    lg.write_json(spec, MACHINE)
    return spec
