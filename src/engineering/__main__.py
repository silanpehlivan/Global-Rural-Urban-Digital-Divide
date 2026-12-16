"""CLI for the engineering evidence layer: ``python -m src.engineering [--steps ...]``."""
from __future__ import annotations

import argparse
import json
import os
import time

from src.engineering import common

# joblib asks wmic (gone in Windows 11) for the physical core count and warns; it then uses the logical count
os.environ.setdefault("LOKY_MAX_CPU_COUNT", str(os.cpu_count() or 1))


def _machine() -> dict:
    return common.write_machine_spec()


def _quality() -> dict:
    from src.engineering import quality
    return quality.run_quality()


def _faults() -> dict:
    from src.engineering import quality
    return quality.run_fault_injection()


def _lakehouse() -> dict:
    from src.engineering import lakehouse
    return lakehouse.run_lakehouse()


def _delta() -> dict:
    from src.engineering import delta_lake
    return delta_lake.run_delta()


def _bench() -> dict:
    from src.engineering import bench
    return bench.run_bench()


def _models() -> dict:
    from src.engineering import models
    return models.run_models()


def _opendata() -> dict:
    from src.engineering import open_data
    return open_data.run_open_data()


def _journal() -> dict:
    from src.engineering import journal
    return journal.run_journal()


def _architecture() -> dict:
    from src.engineering import architecture
    return {"figures": [str(p) for p in architecture.draw()]}


def _checksums() -> dict:
    from src.engineering import checksums
    return checksums.run_checksums()


def _verify() -> dict:
    from src.engineering import checksums
    return checksums.verify()


# "verify" only reads; it is not part of the default run
STEPS = {"machine": _machine, "checksums": _checksums, "quality": _quality, "faults": _faults,
         "lakehouse": _lakehouse, "delta": _delta, "bench": _bench, "models": _models, "opendata": _opendata,
         "architecture": _architecture, "journal": _journal, "verify": _verify}
DEFAULT = [s for s in STEPS if s != "verify"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--steps", nargs="*", default=DEFAULT, choices=list(STEPS))
    args = ap.parse_args(argv)
    for name in args.steps:
        t0 = time.perf_counter()
        out = STEPS[name]()
        dt = time.perf_counter() - t0
        if name != "verify":   # wall time of each step, for the hardware and run-time line of the report (Ek A)
            common.update_summary("timings_s", {**common.load_summary().get("timings_s", {}), name: round(dt, 1)})
        short = {k: v for k, v in out.items() if not isinstance(v, (dict, list))}
        print(f"[{name}] {dt:.1f} s  {json.dumps(short, ensure_ascii=False, default=str)[:400]}")
        if name == "verify" and not out["ok"]:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
