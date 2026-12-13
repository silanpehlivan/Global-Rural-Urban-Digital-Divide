# Global Rural-Urban Digital Divide - task runner
# Windows (no make): run the python commands shown under each target in PowerShell.

ifeq ($(OS),Windows_NT)
PY ?= .venv/Scripts/python.exe
else
PY ?= .venv/bin/python
endif

.PHONY: setup test test-fast test-live quick run-sample run-full dashboard notebooks screenshots build-deliverables license-audit clean all

setup:
	python -m venv .venv
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt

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

all: test run-sample notebooks screenshots build-deliverables license-audit

clean:
	rm -rf data/processed outputs spark-warehouse .pytest_cache
