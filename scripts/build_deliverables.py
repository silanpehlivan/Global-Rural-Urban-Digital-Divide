"""Build final deliverables: Markdown report -> Word (.docx) with figures, tables and rendered equations;
copy 300-DPI figures and screenshots of the interactive outputs to ``deliverables/canva_assets``; stamp CC BY-NC-SA 4.0 on everything.

    python scripts/build_deliverables.py
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

from src.utils import license_guard as lg  # noqa: E402

DELIV = ROOT / "deliverables"
REPORT_MD = DELIV / "Akademik_Proje_Raporu.md"
REPORT_DOCX = DELIV / "Akademik_Proje_Raporu.docx"
EQ_DIR = ROOT / "outputs" / "equations"
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\$[^$]+\$)")


def render_equation(tex: str, idx: int) -> Path:
    EQ_DIR.mkdir(parents=True, exist_ok=True)
    path = EQ_DIR / f"eq_{idx:02d}.png"
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f"${tex}$", fontsize=15)
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.06, transparent=False, facecolor="white")
    plt.close(fig)
    lg.stamp_file(path)
    return path


def tex_to_mathtext(tex: str) -> str:
    """Strip LaTeX that matplotlib mathtext does not support."""
    t = tex.replace(r"\text", r"\mathrm").replace(r"\,", " ").replace(r"\left", "").replace(r"\right", "")
    t = t.replace(r"\tilde{v}", r"\tilde{v}").replace(r"\operatorname", r"\mathrm")
    return t.strip()


ESC_STAR = "\x00"   # placeholder for a Markdown-escaped asterisk ("FAT\\* '19") so it is not read as italics


def add_inline(par, text: str) -> None:
    text = text.replace("\\*", ESC_STAR)
    for part in INLINE.split(text):
        if not part:
            continue
        part = part.replace(ESC_STAR, "\\*")
        if part.startswith("**") and part.endswith("**"):
            run = par.add_run(part[2:-2].replace("\\*", "*"))
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = par.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        elif part.startswith("$") and part.endswith("$") and len(part) > 2:
            run = par.add_run(part[1:-1].replace("\\", ""))
            run.italic = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = par.add_run(part[1:-1].replace("\\*", "*"))
            run.italic = True
        else:
            par.add_run(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", part).replace("\\*", "*"))


def add_table(doc: Document, rows: list[list[str]]) -> None:
    header, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in r)]
    t = doc.add_table(rows=1 + len(body), cols=len(header))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        cell = t.rows[0].cells[j]
        cell.text = ""
        add_inline(cell.paragraphs[0], h.strip())
        for r in cell.paragraphs[0].runs:
            r.bold = True
            r.font.size = Pt(9)
    for i, row in enumerate(body, start=1):
        for j in range(len(header)):
            cell = t.rows[i].cells[j]
            cell.text = ""
            add_inline(cell.paragraphs[0], row[j].strip() if j < len(row) else "")
            for r in cell.paragraphs[0].runs:
                r.font.size = Pt(9)
    doc.add_paragraph()


def add_toc(doc: Document) -> None:
    """Word table of contents field (headings 1-3); Word fills it on open / before PDF export."""
    doc.add_heading("İçindekiler", level=1)
    p = doc.add_paragraph()
    for kind, text in (("begin", None), (None, 'TOC \\o "1-3" \\h \\z \\u'), ("separate", None),
                       (None, None), ("end", None)):
        run = p.add_run()
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
            run._r.append(el)
        elif text:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
            run._r.append(el)
        else:
            run.text = "İçindekiler tablosu Word'de alan güncellenince (F9) dolar."
    doc.add_page_break()


def build_docx(md_path: Path, out: Path) -> Path:
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.3)
        s.top_margin = s.bottom_margin = Cm(2.0)
        fp = s.footer.paragraphs[0]
        fp.text = lg.FOOTER_SHORT
        fp.runs[0].font.size = Pt(7.5)
        fp.runs[0].font.color.rgb = RGBColor(0x52, 0x51, 0x4E)
    lines = md_path.read_text(encoding="utf-8").splitlines()
    i, eq_idx = 0, 0
    table_buf: list[list[str]] = []
    in_code, code_buf = False, []
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            if in_code:
                p = doc.add_paragraph()
                run = p.add_run("\n".join(code_buf))
                run.font.name = "Consolas"
                run.font.size = Pt(8.5)
                code_buf, in_code = [], False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue
        if line.strip().startswith("|"):
            table_buf.append([c for c in line.strip().strip("|").split("|")])
            i += 1
            if i >= len(lines) or not lines[i].strip().startswith("|"):
                add_table(doc, table_buf)
                table_buf = []
            continue
        if line.strip().startswith("$$"):
            tex = line.strip().strip("$")
            while not line.strip().endswith("$$") or line.strip() == "$$" and not tex:
                i += 1
                line = lines[i]
                tex += " " + line.strip().strip("$")
            eq_idx += 1
            try:
                img = render_equation(tex_to_mathtext(tex), eq_idx)
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(img), height=Cm(1.3))
            except Exception:  # noqa: BLE001 - fall back to plain text if mathtext cannot parse
                doc.add_paragraph(tex).italic = True
            i += 1
            continue
        m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
        if m:
            img = (md_path.parent / m.group(2)).resolve()
            if img.exists():
                doc.add_picture(str(img), width=Cm(16))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = cap.add_run(m.group(1))
                r.italic = True
                r.font.size = Pt(9)
            i += 1
            continue
        h = re.match(r"^(#{1,4})\s+(.*)", line)
        if h:
            level = len(h.group(1))
            if level == 1:
                doc.add_heading(h.group(2), level=0)
            else:
                doc.add_heading(h.group(2), level=level - 1)
        elif re.match(r"^\s*[-*]\s+", line):
            p = doc.add_paragraph(style="List Bullet")
            add_inline(p, re.sub(r"^\s*[-*]\s+", "", line))
        elif re.match(r"^\s*\d+\.\s+", line):
            # keep the Markdown number: Word's "List Number" style would continue numbering across separate lists
            num = re.match(r"^\s*(\d+)\.\s+", line).group(1)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.75)
            p.add_run(f"{num}.\t")
            add_inline(p, re.sub(r"^\s*\d+\.\s+", "", line))
        elif line.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.8)
            add_inline(p, line.lstrip("> "))
            for r in p.runs:
                r.italic = True
        elif line.strip() == "<!-- TOC -->":
            add_toc(doc)
        elif line.strip() == "<!-- PAGEBREAK -->":
            doc.add_page_break()
        elif line.strip() in ("---", "***") or line.strip().startswith("<!--"):
            pass
        elif line.strip():
            text = re.sub(r"</?(sub|sup|br)\s*/?>", "", line.strip())
            p = doc.add_paragraph()
            add_inline(p, text)
            if line.strip().startswith("<sub>"):
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    r.italic = True
        i += 1
    cp = doc.core_properties
    cp.title = "İnternet Hızında Kırsal-Kentsel Uçurum (Dünya & Türkiye)"
    cp.author = "Şilan Pehlivan"
    doc.save(str(out))
    lg.stamp_file(out)
    return out


TDK_OUTPUTS = {REPORT_MD, DELIV / "Canva_Sunum_Plani.md"}   # deliverables rendered with TDK number typography

TEMPLATES = [  # (template, rendered output) - every number comes from results/metrics_summary.json
    (ROOT / "docs" / "templates" / "README.tmpl.md", ROOT / "README.md"),
    (ROOT / "docs" / "templates" / "PROJECT_GUIDE.tmpl.md", ROOT / "PROJECT_GUIDE.md"),
    (ROOT / "docs" / "templates" / "DATASHEET.tmpl.md", ROOT / "docs" / "DATASHEET.md"),
    (ROOT / "docs" / "templates" / "MODEL_CARD.tmpl.md", ROOT / "docs" / "MODEL_CARD.md"),
    (ROOT / "deliverables" / "templates" / "Akademik_Proje_Raporu.tmpl.md", REPORT_MD),
    (ROOT / "deliverables" / "templates" / "Canva_Sunum_Plani.tmpl.md", DELIV / "Canva_Sunum_Plani.md"),
]


def render_templates() -> dict[str, int]:
    from src.utils.report_fill import render_document

    used: dict[str, int] = {}
    for tmpl, out in TEMPLATES:
        if tmpl.exists():
            n = render_document(tmpl, out, tdk=out in TDK_OUTPUTS, captions=out == REPORT_MD)
            used[str(out.relative_to(ROOT))] = len(n)
            print(f"rendered {out.relative_to(ROOT)} ({len(n)} values from results/metrics_summary.json)")
    return used


def main() -> int:
    canva = DELIV / "canva_assets"
    canva.mkdir(parents=True, exist_ok=True)
    # pipeline figures + screenshots of the interactive outputs (scripts/capture_screenshots.py)
    for p in sorted((ROOT / "outputs" / "figures").glob("*.png")) + sorted((ROOT / "outputs" / "screenshots").glob("*.png")):
        shutil.copy2(p, canva / p.name)
    render_templates()
    if REPORT_MD.exists():
        build_docx(REPORT_MD, REPORT_DOCX)
        print("wrote", REPORT_DOCX.relative_to(ROOT))
    for md in (REPORT_MD, DELIV / "Canva_Sunum_Plani.md", ROOT / "docs" / "DATASHEET.md", ROOT / "docs" / "MODEL_CARD.md"):
        if md.exists():
            lg.stamp_file(md)
    n = lg.stamp_tree([canva, DELIV, ROOT / "results"])
    rep = lg.audit([canva, DELIV, ROOT / "outputs", ROOT / "results", ROOT / "docs" / "DATASHEET.md",
                    ROOT / "docs" / "MODEL_CARD.md"])
    print(f"license audit: {len(rep)} files, {int((~rep['stamped']).sum())} unstamped (stamped now: {n})")
    return 0 if rep["stamped"].all() else 1


if __name__ == "__main__":
    sys.exit(main())
