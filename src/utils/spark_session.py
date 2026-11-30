"""SparkSession factory driven by ``config/spark_config.yaml``."""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

from src.utils.config import load_yaml
from src.utils.logger import get_logger

log = get_logger("spark")
_SESSION = None


def get_spark(profile: str = "local"):
    """Create (or reuse) a SparkSession for ``profile`` ('local' or 'cluster')."""
    global _SESSION
    if _SESSION is not None:
        return _SESSION
    from pyspark.sql import SparkSession

    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
    prof = load_yaml("spark_config.yaml")[profile]
    builder = SparkSession.builder.master(prof["master"]).appName(prof["app_name"])
    for k, v in prof.get("conf", {}).items():
        builder = builder.config(k, v)
    if profile == "local":
        builder = builder.config("spark.ui.enabled", "false")
    _SESSION = builder.getOrCreate()
    _SESSION.sparkContext.setLogLevel("ERROR")
    log.info("Spark %s session started (%s)", _SESSION.version, prof["master"])
    return _SESSION


def stop_spark() -> None:
    global _SESSION
    if _SESSION is not None:
        _SESSION.stop()
        _SESSION = None


def spark_can_write_files() -> bool:
    """Spark's Hadoop file committer needs winutils.exe on Windows."""
    if os.name != "nt":
        return True
    home = os.environ.get("HADOOP_HOME")
    return bool(home) and (Path(home) / "bin" / "winutils.exe").exists() or bool(shutil.which("winutils"))
