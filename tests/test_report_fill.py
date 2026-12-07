import pytest

from src.utils import report_fill as rf

S = {"key_findings": [{"id": "ratio", "value": 0.3123}, {"id": "nan", "value": None}],
     "rq1": {"tr": [{"net_type": "fixed", "year_quarter": "2026Q3", "oran": 0.31},
                    {"net_type": "mobile", "year_quarter": "2026Q3", "oran": 0.4}]},
     "turkey": {"last_mile_provinces": ["Kars", "Ardahan"]}}


def test_formats_turkish():
    assert rf.format_value(0.3123, "2") == "0,31"
    assert rf.format_value(0.0974, "pct1") == "%9,7"
    assert rf.format_value(3.2818, "x2") == "×3,28"
    assert rf.format_value(25_135_344, "m1") == "25,1"
    assert rf.format_value(1234567, "int") == "1.234.567"
    assert rf.format_value(0.0004, "p") == "< 0,001"


def test_fill_paths_and_selectors():
    t, used = rf.fill("oran {{kf.ratio|2}} / mobil {{rq1.tr[net_type=mobile,year_quarter=2026Q3].oran|2}} / "
                      "{{turkey.last_mile_provinces.0}}", S)
    assert t == "oran 0,31 / mobil 0,40 / Kars" and len(used) == 3


def test_unresolved_placeholder_fails_loudly():
    with pytest.raises(rf.UnresolvedPlaceholder):
        rf.fill("{{kf.missing|2}}", S)
    with pytest.raises(rf.UnresolvedPlaceholder):
        rf.fill("{{kf.nan|2}}", S)


def test_table_directive(tmp_path):
    import pandas as pd

    pd.DataFrame({"dilim": ["Kırsal", "Kentsel"], "rmse": [1.234, 0.9], "n": [10, 2000]}).to_csv(tmp_path / "t.csv", index=False)
    out = rf.render_tables("<!-- TABLE: t.csv | dilim,rmse,n | nd=2;sort=rmse;headers=Dilim,RMSE,n -->", tmp_path)
    assert out.splitlines()[0] == "| Dilim | RMSE | n |"
    assert "| Kentsel | 0,90 | 2.000 |" in out
    with pytest.raises(rf.UnresolvedPlaceholder):
        rf.render_tables("<!-- TABLE: t.csv | nope | nd=2 -->", tmp_path)
