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
            add_math(par, part[1:-1])
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = par.add_run(part[1:-1].replace("\\*", "*"))
            run.italic = True
        else:
            par.add_run(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", part).replace("\\*", "*"))


TABLE_FONT = Pt(9.5)
TABLE_TEXT = RGBColor(0x26, 0x26, 0x26)
NUMERIC = re.compile(r"^[−\-+–]?[%]?\s?[\d.,]+(\s?[%x×])?(\s?\[[^\]]*\])?$|^[\d.,]+\s?[–-]\s?[\d.,]+$|^—$|^-$")


def _set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def _insert_ordered(parent, el) -> None:
    """Insert before the elements that must follow it in w:tblPr / w:tcPr (Word rejects out-of-order XML)."""
    later = {"w:tblBorders": ("w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"),
             "w:tblCellMar": ("w:tblLook", "w:tblCaption", "w:tblDescription"),
             "w:tcBorders": ("w:shd", "w:noWrap", "w:tcMar", "w:textDirection", "w:tcFitText", "w:vAlign", "w:hideMark")}
    tag = "w:" + el.tag.split("}")[1]
    for child in parent:
        if "w:" + child.tag.split("}")[1] in later.get(tag, ()):
            child.addprevious(el)
            return
    parent.append(el)


def _set_borders(el_pr, tag: str, **edges: tuple[int, str]) -> None:
    """``edges`` maps top/bottom/left/right/insideH/insideV to (size in 1/8 pt, hex colour); size 0 = none."""
    borders = OxmlElement(tag)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if edge not in edges:
            continue
        size, color = edges[edge]
        b = OxmlElement(f"w:{edge}")
        b.set(qn("w:val"), "single" if size else "nil")
        if size:
            b.set(qn("w:sz"), str(size))
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), color)
        borders.append(b)
    _insert_ordered(el_pr, borders)


def _style_cell_paragraph(par, align_right: bool) -> None:
    pf = par.paragraph_format
    pf.space_before = pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT if align_right else WD_ALIGN_PARAGRAPH.LEFT


TABLE_WIDTH_CM = 16.4   # A4 width minus the 2.3 cm side margins
KEEP_TOGETHER_ROWS = 30
CHAR_CM = 0.18          # mean glyph width of 9.5 pt Calibri; floors add ~2 characters for the cell padding


def _plain(s: str) -> str:
    return re.sub(r"[*`$]|\[([^\]]+)\]\([^)]+\)", lambda m: m.group(1) or "", s)


def column_widths(header: list[str], cells: list[list[str]], total: float = TABLE_WIDTH_CM) -> list[float]:
    """Widths (cm) from content: every column gets at least its longest unbreakable token (capped so a hash
    cannot take the page), the rest of the width goes to the columns with the most text."""
    ncol = len(header)
    floor, want = [], []
    for j in range(ncol):
        col = [_plain(header[j])] + [_plain(r[j]) for r in cells]
        tokens = [w for c in col for w in c.split()] or [""]
        floor.append(min(max(len(w) for w in tokens), 22) + 2.2)
        body = [len(_plain(r[j])) for r in cells] or [0]
        want.append(max(floor[-1], min(max(body), 60), sum(body) / len(body) * 1.4))
    if sum(want) <= sum(floor) or sum(floor) >= total / CHAR_CM:   # nothing to share, or the floors alone overflow
        return [total * f / sum(floor) for f in floor]
    # characters -> cm: share what is left after the floors in proportion to the extra text each column has
    scale = total / sum(want)
    if all(w * scale >= f * CHAR_CM for w, f in zip(want, floor)):
        return [w * scale for w in want]
    spare = total - sum(f * CHAR_CM for f in floor)
    extra = [w - f for w, f in zip(want, floor)]
    return [f * CHAR_CM + spare * e / sum(extra) for f, e in zip(floor, extra)]


MATH_SYMBOLS = {r"\theta": "θ", r"\sigma": "σ", r"\mu": "μ", r"\tau": "τ", r"\delta": "δ", r"\rho": "ρ",
                r"\lambda": "λ", r"\gamma": "γ", r"\beta": "β", r"\epsilon": "ε", r"\phi": "φ", r"\Phi": "Φ",
                r"\psi": "ψ", r"\sim": "∼", r"\ln": "ln", r"\cdot": "·", r"\times": "×", r"\le": "≤", r"\ge": "≥"}
MATH_ACCENTS = {"hat": "\u0302", "tilde": "\u0303", "bar": "\u0304"}


def add_math(par, tex: str) -> None:
    """Inline LaTeX ($...$) as italic text with Unicode symbols and real sub/superscripts, e.g. y_i -> y + subscript i."""
    import unicodedata

    s = re.sub(r"\\(hat|tilde|bar)\{(\w)\}",
               lambda m: unicodedata.normalize("NFC", m.group(2) + MATH_ACCENTS[m.group(1)]), tex)
    for cmd in sorted(MATH_SYMBOLS, key=len, reverse=True):
        s = re.sub(re.escape(cmd) + r"(?![A-Za-z])", MATH_SYMBOLS[cmd], s)
    s = re.sub(r"\s*<\s*", " < ", s)

    def emit(text: str, sub: bool = False, sup: bool = False) -> None:
        if text:
            run = par.add_run(text)
            run.italic = True
            if sub:   # set only one: clearing superscript would also drop a subscript (same w:vertAlign)
                run.font.subscript = True
            elif sup:
                run.font.superscript = True

    buf, i = "", 0
    while i < len(s):
        c = s[i]
        if c in "_^" and i + 1 < len(s):
            emit(buf)
            buf = ""
            if s[i + 1] == "{":
                j = s.index("}", i + 2)
                group, i = s[i + 2:j], j + 1
            else:
                group, i = s[i + 1], i + 2
            emit(group, sub=c == "_", sup=c == "^")
        else:
            buf += c
            i += 1
    emit(buf)


def add_table(doc: Document, rows: list[list[str]]) -> None:
    """Quiet academic table: horizontal rules only, light header band, soft zebra rows, numbers right-aligned."""
    header, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in r)]
    ncol = len(header)
    cells = [[(row[j].strip() if j < len(row) else "") for j in range(ncol)] for row in body]
    # a column is numeric when every non-empty body cell looks like a number
    numeric = [bool(col) and all(NUMERIC.match(c.replace("*", "")) for c in col)
               for col in ([r[j] for r in cells if r[j]] for j in range(ncol))]
    prev = doc.paragraphs[-1] if doc.paragraphs else None
    t = doc.add_table(rows=1 + len(body), cols=ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    widths = column_widths(header, cells)
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
        for cell in t.columns[j].cells:
            cell.width = Cm(w)
    tbl_pr = t._tbl.tblPr
    _set_borders(tbl_pr, "w:tblBorders", top=(12, "404040"), bottom=(12, "404040"), left=(0, ""), right=(0, ""),
                 insideH=(4, "D9D9D9"), insideV=(0, ""))
    margins = OxmlElement("w:tblCellMar")
    for edge, w in (("top", 45), ("bottom", 45), ("left", 90), ("right", 90)):
        m = OxmlElement(f"w:{edge}")
        m.set(qn("w:w"), str(w))
        m.set(qn("w:type"), "dxa")
        margins.append(m)
    _insert_ordered(tbl_pr, margins)
    # header row repeats on every page and never splits
    tr_pr = t.rows[0]._tr.get_or_add_trPr()
    for tag in ("w:cantSplit", "w:tblHeader"):   # schema order inside w:trPr
        tr_pr.append(OxmlElement(tag))
    for j, h in enumerate(header):
        cell = t.rows[0].cells[j]
        cell.text = ""
        _set_borders(cell._tc.get_or_add_tcPr(), "w:tcBorders", bottom=(8, "404040"))
        _set_cell_shading(cell, "EEF1F4")
        par = cell.paragraphs[0]
        _style_cell_paragraph(par, numeric[j])
        add_inline(par, h.strip())
        for r in par.runs:
            r.bold = True
            r.font.size = TABLE_FONT
            r.font.color.rgb = RGBColor(0x1F, 0x1F, 0x1F)
    for i, row in enumerate(cells, start=1):
        t.rows[i]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j in range(ncol):
            cell = t.rows[i].cells[j]
            cell.text = ""
            if i % 2 == 0:
                _set_cell_shading(cell, "F8F9FA")
            par = cell.paragraphs[0]
            _style_cell_paragraph(par, numeric[j])
            add_inline(par, row[j])
            for r in par.runs:
                r.font.size = TABLE_FONT
                r.font.color.rgb = TABLE_TEXT
    # short tables stay on one page together with their "Tablo N." caption; long ones break with a repeated header
    if len(cells) <= KEEP_TOGETHER_ROWS:
        if prev is not None and prev.text.startswith("Tablo"):
            prev.paragraph_format.keep_with_next = True
        for row in t.rows[:-1]:
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.keep_with_next = True
    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(4)


NOTE_FONT = Pt(10)


def style_note(par) -> None:
    """Notes under tables and figures (<sub> lines): upright 10 pt in the table text colour, one step below the
    11 pt body text. The older 8.5 pt italics were hard to read; italics written in the text are kept."""
    for r in par.runs:
        r.font.size = Pt(9) if r.font.name == "Consolas" else NOTE_FONT
        r.font.color.rgb = TABLE_TEXT


def justify(par) -> None:
    """Body text is justified (iki yana yaslı); headings, captions, tables and code keep their own alignment."""
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def set_language(r_pr, lang: str) -> None:
    """Set the proofing language of a style or run (w:lang)."""
    el = r_pr.find(qn("w:lang"))
    if el is None:
        el = OxmlElement("w:lang")
        r_pr.append(el)
    el.set(qn("w:val"), lang)


def add_page_number(par) -> None:
    """Centred PAGE field in the footer."""
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        run = par.add_run()
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)


def add_toc(doc: Document) -> None:
    """Word table of contents field (headings 1-3) on a page of its own; Word fills it on open / before PDF export.

    The title is a styled paragraph, not a Heading, so the table of contents does not list itself."""
    doc.add_page_break()
    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(12)
    run = title.add_run("İçindekiler")
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x2E, 0x54, 0x8C)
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
    set_language(st.element.get_or_add_rPr(), "tr-TR")   # Turkish proofing in Word; the Abstract is marked en-US
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.3)
        s.top_margin = s.bottom_margin = Cm(2.0)
        # footer: page number only (the license is stated in the report text and the docx properties)
        add_page_number(s.footer.paragraphs[0])
    lines = md_path.read_text(encoding="utf-8").splitlines()
    i, eq_idx = 0, 0
    table_buf: list[list[str]] = []
    in_code, code_buf = False, []
    english = False   # inside the Abstract section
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
        p = None
        if h:
            level = len(h.group(1))
            english = h.group(2).strip() == "Abstract"
            if level == 1:
                doc.add_heading(h.group(2), level=0)
            else:
                doc.add_heading(h.group(2), level=level - 1)
        elif re.match(r"^\s*[-*]\s+", line):
            p = doc.add_paragraph(style="List Bullet")
            add_inline(p, re.sub(r"^\s*[-*]\s+", "", line))
            justify(p)
        elif re.match(r"^\s*\d+\.\s+", line):
            # keep the Markdown number: Word's "List Number" style would continue numbering across separate lists
            num = re.match(r"^\s*(\d+)\.\s+", line).group(1)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.75)
            p.add_run(f"{num}.\t")
            add_inline(p, re.sub(r"^\s*\d+\.\s+", "", line))
            justify(p)
        elif line.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.8)
            add_inline(p, line.lstrip("> "))
            for r in p.runs:
                r.italic = True
            justify(p)
        elif line.strip() == "<!-- TOC -->":
            add_toc(doc)
        elif line.strip() == "<!-- PAGEBREAK -->":
            doc.add_page_break()
        elif line.strip() in ("---", "***") or line.strip().startswith("<!--"):
            pass
        elif line.strip():
            text = re.sub(r"</?(sub|sup|br)\s*/?>", "", line.strip())
            p = doc.add_paragraph()
            note = line.strip().startswith("<sub>")
            if note and text.startswith("Not:"):
                p.add_run("Not:").bold = True
                text = text[len("Not:"):]
            add_inline(p, text)
            if note:
                style_note(p)
            if not text.startswith("**Tablo "):   # table captions stay left-aligned
                justify(p)
        if p is not None and english:
            for r in p.runs:
                set_language(r._r.get_or_add_rPr(), "en-US")
        i += 1
    cp = doc.core_properties
    cp.title = "İnternet Hızında Kırsal-Kentsel Uçurum (Dünya ve Türkiye)"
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
