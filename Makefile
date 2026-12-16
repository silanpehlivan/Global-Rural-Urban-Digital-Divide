# Global Rural-Urban Digital Divide - task runner
# Windows (no make): run the python commands shown under each target in PowerShell.

ifeq ($(OS),Windows_NT)
PY ?= .venv/Scripts/python.exe
else
PY ?= .venv/bin/python
endif

.PHONY: setup test test-fast test-live quick run-sample run-full engineering verify-data dashboard notebooks screenshots build-deliverables license-audit package clean all

# pinned environment: requirements.lock holds the exact versions that produced the results (Python 3.13)
setup:
	python -m venv .venv
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.lock

test:
	$(PY) -m pytest -q

test-fast:
	$(PY) -m pytest -q -m "not slow"

test-live:
	$(PY) -m pytest -q -m live

quick:
	$(PY) -m src.pipeline --mode sample --quick

run-sample:
	$(PY) -m src.pipeline --mode sample

# engineering evidence on the cached data (no network): quality gate + quarantine, fault injection, MERGE
# idempotency, Delta Lake bronze and silver tables, pandas/DuckDB/Spark scale ladder and Spark tuning, MLlib vs DL with 95% CIs, pandas_udf inference,
# domain shift, open data + DCAT metadata, raw-data SHA-256 list, architecture figure, work journal
engineering:
	$(PY) -m src.engineering

# offline check of data/raw against results/raw_data_sha256.csv
verify-data:
	$(PY) -m src.engineering --steps verify

dashboard:
	$(PY) -m streamlit run app/dashboard.py

run-full:
	$(PY) -m src.pipeline --mode full

notebooks:
	$(PY) scripts/build_notebooks.py --execute

screenshots:
	$(PY) scripts/capture_screenshots.py

build-deliverables:
	$(PY) scripts/build_deliverables.py

license-audit:
	$(PY) -m src.utils.license_guard --audit outputs results deliverables/canva_assets

# submission zip (1-Kod, 2-Rapor, 3-Sunum) on the Desktop; needs the exported report and deck
package:
	$(PY) scripts/make_package.py

all: test run-sample engineering notebooks screenshots build-deliverables license-audit

clean:
	rm -rf data/processed outputs spark-warehouse .pytest_cache
