"""The report builder fills the instructor's Word template without leaving its guidance behind."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from docx import Document
from docx.oxml.ns import qn
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import template_report as tr  # noqa: E402

TEMPLATE = ROOT / "docs" / "templates" / "PROJE-RAPOR-SABLONU.docx"
CODES = ["1a", "1b", "1c", "1d"] + [f"2{c}" for c in "abcdefghij"] + [f"4{c}" for c in "abcdefghijklmnopq"]
EK_A = ["Kod klasörü", "Ortam", "Tek komut", "Veri indirme", "Donanım ve süre", "Gösterge paneli"]


def _report(tmp_path: Path, drop: str | None = None) -> Path:
    Image.new("RGB", (400, 200), "white").save(tmp_path / "fig.png")
    abstract = " ".join(["Kırsal ve kentsel internet hızı farkı ölçülmüştür."] * 30)      # 180 words
    out = ["<!-- KAPAK proje_adi: Deneme Projesi; proje_no: 92; ogrenci: Ad SOYAD; yazar: Ad Soyad; "
           "ogrenci_no: 123; teslim_tarihi: 21.12.2026; sunum_tarihi: 22.12.2026; teslim_paketi: BMU1417_123_92.zip -->",
           "", "# Deneme Projesi", ""]
    for h in tr.TEMPLATE_HEADINGS:
        if h == drop:
            continue
        out += [("### " if h[:3].count(".") == 1 and h[0].isdigit() and h[2].isdigit() else "## ") + h, ""]
        if h == "Özet":
            out += [abstract, "", "Anahtar Kelimeler: dijital uçurum, internet hızı, büyük veri", ""]
        elif h == "4.1 Sistem Mimarisi":
            out += ["Mimari Şekil 1'dedir [1].", "", "![Şekil 1. Sistem mimarisi](fig.png)", ""]
        elif h == "5. Uygulama":
            out += ["Sonuçlar Tablo 1'dedir.", "", "**Tablo 1.** Deneme sonuçları", "",
                    "| Yöntem | Değer |", "|---|---|", "| A | 1,5 |", "| B | %2,0 |", "",
                    "<sub>Not: Deneme notu.</sub>", "", "```python", "print('merhaba')", "```", "",
                    "- madde bir", "- madde iki", "", "### 5.1 Eklenen Alt Başlık", "", "Alt başlık metni.", ""]
        elif h == "Kaynaklar":
            out += ["[1] A. Yazar, “Başlık,” 2020. [Çevrimiçi]. Erişim: https://example.org.", ""]
        elif h == "Ek A. Kurulum ve Çalıştırma":
            out += ["| Alan | İçerik |", "|---|---|"] + [f"| {k} | {k} içeriği |" for k in EK_A] + [""]
        elif h == "Ek B. Yapay Zekâ Kullanım Beyanı":
            out += ["Beyan metni.", "", "| Araç | Nerede | Ne için | Nasıl |", "|---|---|---|---|",
                    "| Araç 1 | `src/` | Kod | Test |", "| Araç 2 | Rapor | Metin | Okuma |", ""]
        elif h == "Ek C. Görev ve Kanıt Tablosu":
            out += ["Kanıtlar aşağıdadır.", "", "| Kod | Görev | Durum | Kanıtın yeri |", "|---|---|---|---|"]
            out += [f"| {c} | görev | {'Kısmi' if c in ('1c', '4q') else 'Tam'} | `dosya_{c}` |" for c in CODES]
            out += [""]
        elif h == "Ek D. Plan ve Gerçekleşme":
            out += ["Plan karşılaştırması.", "", "| Kilometre taşı | Planlanan | Gerçekleşen | Sapma |",
                    "|---|---|---|---|"] + [f"| K{i} · 0{i}.12.2026 | plan {i} | oldu {i} | yok |" for i in range(1, 5)]
            out += ["", "Riskler", "", "| Risk | B planı | Ne oldu |", "|---|---|---|"]
            out += [f"| risk {i} | önlem {i} | sonuç {i} |" for i in range(1, 6)] + [""]
        elif h == "Ek E. Program Çıktıları":
            out += ["Şablondaki metin korunur.", ""]
        else:
            out += [f"{h} bölümünün metni.", ""]
    md = tmp_path / "rapor.md"
    md.write_text("\n".join(out), encoding="utf-8")
    return md


def test_template_is_filled_without_guidance(tmp_path):
    out = tmp_path / "rapor.docx"
    info = tr.build(_report(tmp_path), TEMPLATE, out)
    assert info["ek_c"] == {"Tam": 29, "Kısmi": 2, "Yok": 0}
    assert (info["figures"], info["tables"]) == (1, 1)
    assert 150 <= info["words_abstract"] <= 250

    doc = Document(str(out))
    texts = [p.text for p in doc.paragraphs]
    assert "DENEME PROJESİ" in texts and "Proje No: 92" in texts
    assert doc.tables[0].rows[0].cells[1].text == "Ad SOYAD"
    assert doc.tables[1].rows[1].cells[1].text == "92"
    assert any(t.startswith("Tarih: 21.12.2026") for t in texts)
    instr = [e.text for e in doc.element.body.iter(qn("w:instrText"))]
    assert sum("TOC \\o" in i for i in instr) == 1
    assert sum("PAGEREF" in i for i in instr) == 13                    # P1-P9 rows of the inner cover
    marks = {e.get(qn("w:name")) for e in doc.element.body.iter(qn("w:bookmarkStart"))}
    assert {"b1", "b3", "b6e", "b9e", "bk", "bekd", "bozet", "bson"} <= marks
    assert not any(t.cell(0, 0).text.startswith("Şablonun kullanımı") for t in doc.tables)
    assert all(row.cells[0].text == "X" for row in doc.tables[2].rows[1:])
    # appendix tables take as many rows as the report has
    ek_b = next(t for t in doc.tables if t.rows[0].cells[0].text.startswith("Araç ve sürüm"))
    assert [r.cells[0].text for r in ek_b.rows[1:]] == ["Araç 1", "Araç 2"]
    risks = next(t for t in doc.tables if t.rows[0].cells[0].text.startswith("Risk"))
    assert len(risks.rows) == 6
    plan = next(t for t in doc.tables if t.rows[0].cells[0].text.startswith("Kilometre"))
    assert [r.cells[0].text for r in plan.rows[1:]] == [f"K{i} · 0{i}.12.2026" for i in range(1, 5)]
    # body: inserted under the template's headings, new sub-heading as Heading 2, caption styles
    heads = [p.text for p in doc.paragraphs if p.style.name in ("Heading 1", "Heading 2")]
    assert heads.index("5. Uygulama") < heads.index("5.1 Eklenen Alt Başlık") < heads.index("6. Test, Deney ve Bulgular")
    caps = [p.text for p in doc.paragraphs if p.style.name == "Caption"]
    assert caps == ["Şekil 1. Sistem mimarisi", "Tablo 1. Deneme sonuçları"]
    assert "[1]\tA. Yazar, “Başlık,” 2020. [Çevrimiçi]. Erişim: https://example.org." in texts
    cp = doc.core_properties
    assert cp.author == cp.last_modified_by == "Ad Soyad"


def test_missing_template_heading_is_refused(tmp_path):
    with pytest.raises(ValueError, match="template headings"):
        tr.build(_report(tmp_path, drop="7. Tartışma ve Sınırlılıklar"), TEMPLATE, tmp_path / "x.docx")


def test_column_widths_fill_the_text_width():
    w = tr.column_widths(["Kod", "Açıklama"], [["1a", "uzun bir açıklama metni burada yer alır"]])
    assert sum(w) == tr.TEXT_WIDTH_DXA and w[0] < w[1]
