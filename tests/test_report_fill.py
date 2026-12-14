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


def test_tdk_typography():
    # value already in percent -> percent sign first, typographic minus (TDK)
    assert rf.format_value(-8.1698, "pc1", tdk=True) == "%−8,2"
    assert rf.format_value(27.88, "pc1", tdk=True) == "%27,9"
    assert rf.format_value(-0.049, "3", tdk=True) == "−0,049"
    assert rf.format_value(-0.049, "3") == "-0,049"          # default (README/DATASHEET) unchanged
    assert rf.format_value(-0.00001, "1", tdk=True) == "0,0"  # no "-0,0"
    assert rf.format_value(2.7565328177356214e-15, "sci1") == "2,8 × 10⁻¹⁵"
    assert rf.format_value(1500, "int", tdk=True) == "1.500"


def test_table_cells_escape_pipe_labels_and_ints(tmp_path):
    import pandas as pd

    pd.DataFrame({"yontem": ["Heckman (E[y*|X])"], "net_type": ["fixed"], "cc": ["TR"], "n": [81.0],
                  "v": [-0.25]}).to_csv(tmp_path / "t.csv", index=False)
    out = rf.render_tables("<!-- TABLE: t.csv | yontem,net_type,cc,n,v | nd=2;labels=net_type,cc;int=n -->",
                           tmp_path, tdk=True, extra_labels={"TR": "Türkiye"})
    row = out.splitlines()[2]
    assert row == "| Heckman (E[y*∣X]) | Sabit | Türkiye | 81 | −0,25 |"
    assert row.count("|") == 6                                 # 5 columns, no split cell
    assert rf.label("ookla/mobile/2026Q3") == "Ookla mobil 2026Q3"
    assert rf.label("lag_log_ntl") == "Komşu yapılaşma (log, GHSL)"


def test_table_p_value_columns(tmp_path):
    import pandas as pd

    pd.DataFrame({"g": ["a", "b"], "p": [0.00002, 0.437], "r": [0.0001, 0.5]}).to_csv(tmp_path / "t.csv", index=False)
    out = rf.render_tables("<!-- TABLE: t.csv | g,p,r | nd=3;p=p -->", tmp_path, tdk=True)
    assert "| a | < 0,001 | 0,000 |" in out              # only the p column is rewritten
    assert "| b | 0,437 | 0,500 |" in out


def test_number_captions():
    text = ("**Tablo @TABLO@.** A\n\n![Harita](a.png)\n\n**Tablo @TABLO@.** B\n\n"
            "![Grafik](b.png)\n`![not a figure](x.png)`")
    out = rf.number_captions(text)
    assert "**Tablo 1.** A" in out and "**Tablo 2.** B" in out and "@TABLO@" not in out
    assert "![Şekil 1. Harita](a.png)" in out and "![Şekil 2. Grafik](b.png)" in out
    assert "`![not a figure](x.png)`" in out                   # only figures at line start are numbered
    assert rf.label("HH") == "Yüksek–Yüksek"


def test_english_formats_and_tokens():
    assert rf.format_value(0.3092, "en2") == "0.31"
    assert rf.format_value(0.0966, "enpct1") == "9.7%"
    assert rf.format_value(25_135_344, "enm1") == "25.1"
    assert rf.format_value(3.2818, "enx2") == "×3.28"
    assert rf.format_value(0.0001, "enp") == "< 0.001"
    assert rf.format_value(-8.1698, "en1", tdk=True) == "−8.2"   # typographic minus in the report
    assert rf.format_value(-8.1698, "en1") == "-8.2"
    s = {"run": {"quarters_cross_section": ["2024Q1", "2026Q3"], "join_quarter": "2024Q1",
                 "panel_quarters": ["2019Q1", "2026Q3"]}}
    assert rf.expand_tokens("@CS0@ @LATEST@ @FIRST@", s) == "2024Q1 2026Q3 2019Q1"
