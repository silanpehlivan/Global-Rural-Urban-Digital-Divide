"""Engineering evidence layer: quality gate and quarantine, idempotent loads, Spark tuning, scale ladder,
model comparisons and open-data metadata.

Every step runs offline on files the live pipeline has already written (the bronze cache in ``data/raw`` and
the silver layer in ``data/processed``). Nothing is downloaded again and no pipeline number changes; the
measurements land in ``outputs/tables`` (tables), ``results/bench`` (raw runs) and
``results/engineering_summary.json`` (the values the report cites).

    python -m src.engineering                       # all steps
    python -m src.engineering --steps quality bench  # selected steps
"""
