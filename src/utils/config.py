"""Configuration loading and project paths."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
CONFIG_DIR: Path = PROJECT_ROOT / "config"


def load_yaml(name: str) -> dict[str, Any]:
    """Load a YAML file from ``config/``."""
    with open(CONFIG_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@dataclass(frozen=True)
class Paths:
    raw: Path
    processed: Path
    cache: Path
    outputs: Path
    figures: Path
    tables: Path
    maps: Path
    models: Path
    canva_assets: Path
    results: Path

    def ensure(self) -> "Paths":
        for p in self.__dict__.values():
            Path(p).mkdir(parents=True, exist_ok=True)
        return self


def get_paths(cfg: dict[str, Any] | None = None, root: Path | None = None) -> Paths:
    cfg = cfg or load_yaml("pipeline_config.yaml")
    base = root or PROJECT_ROOT
    return Paths(**{k: base / v for k, v in cfg["paths"].items()})


def parse_quarter(yq: str) -> tuple[int, int]:
    """'2024Q1' -> (2024, 1)."""
    yq = yq.strip().upper()
    year, q = yq.split("Q")
    qi = int(q)
    if qi not in (1, 2, 3, 4):
        raise ValueError(f"Invalid quarter: {yq}")
    return int(year), qi


def quarter_range(spec: str) -> list[str]:
    """'2019Q1..2020Q2' -> ['2019Q1', '2019Q2', ..., '2020Q2']."""
    start, end = spec.split("..")
    (y0, q0), (y1, q1) = parse_quarter(start), parse_quarter(end)
    out: list[str] = []
    y, q = y0, q0
    while (y, q) <= (y1, q1):
        out.append(f"{y}Q{q}")
        q += 1
        if q == 5:
            y, q = y + 1, 1
    return out


def resolve_quarters(cfg: dict[str, Any], mode: str) -> list[str]:
    """Quarter list for a config section; 'latest' is resolved live against s3://ookla-open-data."""
    spec = cfg[mode]["quarters"]
    if "latest" in str(spec):
        from src.etl.live_s3 import resolve_quarter_spec

        return resolve_quarter_spec(spec)
    return quarter_range(spec) if isinstance(spec, str) else list(spec)
