import pandas as pd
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


def test_labels_refs_and_citation_check():
    text = ("Mimari @REF:mimari@ ve sonuçlar (@REF:sonuc@).\n\n![@SEKIL:mimari@ Akış](a.png)\n\n"
            "**Tablo @TABLO:sonuc@.** Sonuçlar\n\n**Tablo @TABLO:ek@.** Ek")
    with pytest.raises(ValueError, match="Tablo 2"):          # Tablo 2 is never cited in the text
        rf.number_captions(text, require_refs=True)
    out = rf.number_captions(text + "\n\nAyrıca @REF:ek@.", require_refs=True)
    assert out.startswith("Mimari Şekil 1 ve sonuçlar (Tablo 1).")
    assert "![Şekil 1. Akış](a.png)" in out and "**Tablo 2.** Ek" in out and "Ayrıca Tablo 2." in out
    with pytest.raises(rf.UnresolvedPlaceholder):
        rf.number_captions("@REF:yok@")
    with pytest.raises(ValueError, match="Şekil 1"):           # unlabeled figures cannot be cited
        rf.number_captions("![Harita](a.png)", require_refs=True)


def test_ieee_citations():
    text = ("Giriş [@b] ve [@a, @c, @b, @d].\n\n## Kaynaklar\n\n- [@a] A. Yazar, “A,” 2020.\n"
            "- [@b] B. Yazar, “B,” 2021.\n- [@c] C.\n- [@d] D.\n\n## Ek A\n\nEk metin [@a].")
    out = rf.cite_ieee(text)
    assert out.startswith("Giriş [1] ve [1]–[4].")             # numbered by first appearance, range compacted
    assert "[1] B. Yazar, “B,” 2021.\n\n[2] A. Yazar, “A,” 2020.\n\n[3] C.\n\n[4] D." in out
    assert out.rstrip().endswith("Ek metin [2].") and "- [@" not in out
    assert rf._cite_group([5, 2]) == "[2], [5]"
    with pytest.raises(rf.UnresolvedPlaceholder):
        rf.cite_ieee("x [@yok]\n\n- [@a] A.")
    with pytest.raises(ValueError, match="never cited"):
        rf.cite_ieee("x [@a]\n\n- [@a] A.\n- [@b] B.")


def test_manifest_paths_and_unit_formats(tmp_path):
    import json

    man = {"datasets": [{"dataset_id": "ookla/fixed/2026Q3", "fetched_at_utc": "2026-12-07T10:41:02Z",
                         "bytes_source": 3_000_000_000, "rows_raw": 10},
                        {"dataset_id": "worldpop/TUR", "fetched_at_utc": "2026-11-30T16:00:00Z",
                         "bytes_source": 500_000_000, "rows_raw": None}]}
    (tmp_path / "data_manifest.json").write_text(json.dumps(man), encoding="utf-8")
    t, _ = rf.fill("{{manifest:datasets[dataset_id=ookla/fixed/2026Q3].fetched_at_utc|date}} · "
                   "{{manifest:totals.bytes_source|gb1}} GB · {{manifest:totals.ookla_objects|int}} · "
                   "{{manifest:datasets[dataset_id=worldpop/TUR].bytes_source|mb0}} MB", S, results_dir=tmp_path)
    assert t == "07.12.2026 · 3,5 GB · 1 · 500 MB"
    with pytest.raises(rf.UnresolvedPlaceholder):
        rf.fill("{{manifest:datasets[dataset_id=yok].bytes_source|gb1}}", S, results_dir=tmp_path)
    out = rf.render_tables("<!-- TABLE: manifest | dataset_id,fetched_at_utc,bytes_source | "
                           "date=fetched_at_utc;trunc=dataset_id:8;int=bytes_source -->", results_dir=tmp_path)
    assert "| ookla/fi… | 07.12.2026 | 3.000.000.000 |" in out
    assert rf.format_value({"a": 1.26, "b": 2}, "sum1") == "3,3" and rf.format_value([1, 2], "sum0") == "3"
    pd.DataFrame({"kural": ["U01", "Q01"], "oran": [0.3339, float("nan")]}).to_csv(tmp_path / "k.csv", index=False)
    out = rf.render_tables("<!-- TABLE: k.csv | kural,oran | pct=oran -->", tables_dir=tmp_path, tdk=True)
    assert "| U01 | %33,4 |" in out and "| Q01 | – |" in out
    pd.DataFrame({"m": ["CNN"], "lo": [0.2412], "hi": [0.2956]}).to_csv(tmp_path / "ci.csv", index=False)
    out = rf.render_tables("<!-- TABLE: ci.csv | m,ga | nd=3;range=ga:lo:hi -->", tables_dir=tmp_path, tdk=True)
    assert "| CNN | [0,241; 0,296] |" in out


def test_engineering_and_machine_prefixes(tmp_path):
    import json

    (tmp_path / "engineering_summary.json").write_text(json.dumps(
        {"quality": {"n_rules": 20, "quarantine_rate": 0.0},
         "bench": {"ladder": {"spark": {"100": 12.345}}}}), encoding="utf-8")
    (tmp_path / "machine_spec.json").write_text(json.dumps({"logical_cores": 16, "ram_gib": 31.7}), encoding="utf-8")
    t, used = rf.fill("{{eng:quality.n_rules|int}} kural, karantina {{eng:quality.quarantine_rate|pct1}}, "
                      "Spark {{eng:bench.ladder.spark.100|1}} sn, {{machine:logical_cores|int}} çekirdek, "
                      "{{machine:ram_gib|1}} GiB", S, tdk=True, results_dir=tmp_path)
    assert t == "20 kural, karantina %0,0, Spark 12,3 sn, 16 çekirdek, 31,7 GiB"
    assert "eng:quality.n_rules" in used
    with pytest.raises(rf.UnresolvedPlaceholder):
        rf.fill("{{eng:quality.yok|int}}", S, results_dir=tmp_path)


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


def test_number_suffixes_follow_the_number_as_read_aloud():
    from src.utils.report_fill import fix_number_suffixes, tr_last_word, tr_number_word
    assert [tr_last_word(n) for n in (0, 1, 14, 30, 150, 2019, 2000, 1_000_000)] == \
        ["sıfır", "bir", "dört", "otuz", "elli", "dokuz", "bin", "milyon"]
    assert tr_number_word("3.858.348") == "sekiz" and tr_number_word("0,150") == "elli"
    assert tr_number_word("6.4") == "dört" and tr_number_word("17.00") == "yedi" and tr_number_word("0,05") == "beş"
    text = ("Tablo 14'de, Şekil 6'de, oran 0,150'tür, 2019'den, %100'a, 1'in, 3'ın, 2'e, 40'ye, "
            "6.4'deki, 9'üncü, 2'ler, `kod 14'de`, **0,31**'tır ve 21.12.2026'de")
    fixed, changes = fix_number_suffixes(text)
    assert fixed == ("Tablo 14'te, Şekil 6'da, oran 0,150'dir, 2019'dan, %100'e, 1'in, 3'ün, 2'ye, 40'a, "
                     "6.4'teki, 9'uncu, 2'ler, `kod 14'de`, **0,31**'dir ve 21.12.2026'da")
    assert len(changes) == 12
