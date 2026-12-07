from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app" / "dashboard.py"
HAS_RESULTS = (ROOT / "results" / "metrics_summary.json").exists()


@pytest.mark.skipif(not HAS_RESULTS, reason="run the pipeline first (results/metrics_summary.json)")
def test_dashboard_renders_all_tabs_without_exceptions():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP), default_timeout=120).run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.tabs) == 5
    assert len(at.metric) >= 5
    labels = [m.label for m in at.metric]
    assert "Ookla / M-Lab NDT" in labels


@pytest.mark.skipif(not HAS_RESULTS, reason="run the pipeline first (results/metrics_summary.json)")
def test_sensitivity_slider_recomputes_ratio():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP), default_timeout=120).run()
    if not at.slider:
        pytest.skip("selection predictions not available")
    before = next(m.value for m in at.metric if m.label.startswith("Kırsal / kentsel oran (tüm"))
    at.slider[0].set_value(2.0).run()
    after = next(m.value for m in at.metric if m.label.startswith("Kırsal / kentsel oran (tüm"))
    assert float(after) > float(before)
    assert not at.exception
