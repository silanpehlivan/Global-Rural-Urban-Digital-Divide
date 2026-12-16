"""Every direction the report states ("C brings no gain over B", "pandas is fastest on 1% of the data") holds
for the measured results in results/ and outputs/tables/."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import report_claims  # noqa: E402


def test_report_claims_hold_for_the_results():
    assert report_claims.failures() == []
