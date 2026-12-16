"""Fill the instructor's report template (``docs/templates/PROJE-RAPOR-SABLONU.docx``) with the rendered report.

The template is not rebuilt: its cover, inner cover, program-outcome table, declaration, headings, appendix tables and
styles stay as they are. The builder only

* replaces the bracketed guidance (``[...]``) with the student's text,
* puts a Word table of contents field where the template has a static list,
* deletes the usage box ("bu kutuyu teslimden önce silin"),
* inserts the body of each section (paragraphs, tables, figures, code) under the template's own headings,
* fills the appendix tables (Ek A–D) from the Markdown tables of the same appendices, and
* points the "Rapordaki yeri" column of the program-outcome table at the sections with PAGEREF fields.

Word fills the fields (table of contents, page numbers) when the document is opened or exported
(``scripts/word_export.ps1``). :func:`check` enforces the template's rules on the result.
"""
from __future__ import annotations

import copy
import re
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

TEXT_WIDTH_DXA = 9071                      # A4 minus the template's 2.5 cm side margins
BORDER = "A6ADB7"
HEAD_FILL = "E8ECF1"
INK = RGBColor(0x1F, 0x29, 0x37)
TABLE_PT = Pt(9.5)
FIG_MAX_W, FIG_MAX_H = Cm(15.0), Cm(7.6)
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
NUMERIC = re.compile(r"^[−\-+]?%?[\d.,]+( ?[%×])?$|^[\d.,]+ – [\d.,]+$|^–$|^< ?0,001$")
FIGURE = re.compile(r"^!\[(?P<cap>[^\]]*)\]\((?P<src>[^)]+)\)\s*$")
TABLE_CAPTION = re.compile(r"^\*\*(?P<label>Tablo \d+)\.\*\*\s*(?P<text>.+)$")
# headings of the template, in order; the report's Markdown must use exactly these (sub-headings may be added)
TEMPLATE_HEADINGS = ["Özet", "1. Giriş", "1.1 Problem ve Motivasyon", "1.2 Amaç ve Araştırma Sorusu",
                     "1.3 Kapsam ve Başarı Ölçütü", "2. Arka Plan ve İlgili Çalışmalar",
                     "3. Veri, Gereksinimler ve Kaynaklar", "4. Yöntem ve Tasarım", "4.1 Sistem Mimarisi",
                     "4.2 Yöntem ve Araç Seçimi", "5. Uygulama", "6. Test, Deney ve Bulgular",
                     "7. Tartışma ve Sınırlılıklar", "8. Etik, Hukuki ve Toplumsal Etki",
                     "9. Sonuç ve Gelecek Çalışmalar", "Kaynaklar", "Ek A. Kurulum ve Çalıştırma",
                     "Ek B. Yapay Zekâ Kullanım Beyanı", "Ek C. Görev ve Kanıt Tablosu", "Ek D. Plan ve Gerçekleşme",
                     "Ek E. Program Çıktıları"]
BODY_FIRST, BODY_END = "1. Giriş", "Ek A. Kurulum ve Çalıştırma"   # body sections are [first, end)
# program outcome -> sections that hold its evidence (bookmarks set on the headings)
PC_REFS = {"P1": ["b4", "b6"], "P3": ["b4", "b5"], "P4": [("b3", "b6e")], "P5": ["b6", "b7"], "P6": ["b8"],
           "P7": ["b8"], "P8": ["bekd"], "P9": [("bozet", "bson")]}


# ----------------------------------------------------------------------------------------------- Markdown model
def parse_markdown(text: str) -> tuple[dict[str, str], list[dict]]:
    """Cover fields from the ``<!-- KAPAK k: v; ... -->`` comment and the sections (``##`` = Heading 1,
    ``###`` = Heading 2) with their raw lines."""
    m = re.search(r"<!--\s*KAPAK\s+(.+?)-->", text, re.S)
    if not m:
        raise ValueError("KAPAK comment missing")
    cover = dict((k.strip(), v.strip()) for k, v in (kv.split(":", 1) for kv in m.group(1).split(";")))
    sections: list[dict] = []
    for line in text.splitlines():
        h = re.match(r"^(#{2,3})\s+(.+?)\s*$", line)
        if h:
            sections.append({"level": len(h.group(1)) - 1, "title": h.group(2), "lines": []})
        elif sections:
            sections[-1]["lines"].append(line)
    return cover, sections


def blocks(lines: list[str]) -> list[tuple[str, object]]:
    """Group Markdown lines into blocks: para, bullet, number, code, table, figure, caption, note."""
    out: list[tuple[str, object]] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if s.startswith("```"):
            j = i + 1
            while not lines[j].strip().startswith("```"):
                j += 1
            out.append(("code", lines[i + 1:j]))
            i = j + 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            out.append(("table", rows))
            continue
        if not s or s.startswith("<!--") or s in ("---", "***"):
            i += 1
            continue
        if FIGURE.match(s):
            out.append(("figure", FIGURE.match(s)))
        elif TABLE_CAPTION.match(s):
            out.append(("caption", TABLE_CAPTION.match(s)))
        elif s.startswith("<sub>"):
            out.append(("note", re.sub(r"</?sub>", "", s)))
        elif re.match(r"^[-*]\s+", s):
            out.append(("bullet", re.sub(r"^[-*]\s+", "", s)))
        elif re.match(r"^\d+\.\s+", s):
            n = re.match(r"^(\d+)\.\s+", s).group(1)
            out.append(("number", (n, re.sub(r"^\d+\.\s+", "", s))))
        else:
            out.append(("para", s))
        i += 1
    return out


# -------------------------------------------------------------------------------------------------- XML helpers
def _el(tag: str, **attrs: str):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def _clean_rpr(run) -> None:
    """Drop the template's guidance look (grey, italic) from a run."""
    rpr = run._r.rPr
    if rpr is None:
        return
    for tag in ("w:i", "w:iCs", "w:color"):
        for e in rpr.findall(qn(tag)):
            rpr.remove(e)


def add_inline(par, text: str, size: Pt | None = None, bold: bool | None = None) -> None:
    """**bold**, *italic* and `code`; Markdown links keep their text; ``\\*`` is a literal star."""
    esc = "\ue000"                                      # private-use stand-in for an escaped star
    text = text.replace("\\*", esc)
    for part in INLINE.split(text):
        if not part:
            continue
        code = part.startswith("`") and part.endswith("`") and len(part) > 2
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = par.add_run(part[2:-2].replace(esc, "*"))
            run.bold = True
        elif code:
            run = par.add_run(part[1:-1].replace(esc, "*"))
            run.font.name = "Consolas"
            run.font.size = Pt((size.pt if size else 12) - 2)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = par.add_run(part[1:-1].replace(esc, "*"))
            run.italic = True
        else:
            run = par.add_run(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", part).replace(esc, "*"))
        if size and not code:
            run.font.size = size
        if bold is not None and not run.bold:
            run.bold = bold


def set_text(par, text: str, keep_first_run_format: bool = True) -> None:
    """Replace a paragraph's text, keeping the first run's font but not the guidance look."""
    runs = par.runs
    proto = copy.deepcopy(runs[0]._r.rPr) if runs and runs[0]._r.rPr is not None and keep_first_run_format else None
    for r in runs:
        r._r.getparent().remove(r._r)
    run = par.add_run(text)
    if proto is not None:
        run._r.insert(0, proto)
        _clean_rpr(run)


def fill_cell(cell, text: str, bold: bool | None = None, align=None) -> None:
    """Write text into a template cell: the cell's first run keeps its font, the guidance look goes."""
    for p in cell.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    par = cell.paragraphs[0]
    proto = None
    for r in par.runs:
        if r._r.rPr is not None:
            proto = copy.deepcopy(r._r.rPr)
            break
    for r in list(par.runs):
        r._r.getparent().remove(r._r)
    size = None
    if proto is not None:
        sz = proto.find(qn("w:sz"))
        size = Pt(int(sz.get(qn("w:val"))) / 2) if sz is not None else None
    add_inline(par, text, size=size)
    for r in par.runs:
        if proto is not None and r.font.name != "Consolas":
            r._r.insert(0, copy.deepcopy(proto))
            _clean_rpr(r)
            if bold is not None:
                r.bold = bold
    if align is not None:
        par.alignment = align


def field_runs(par, instr: str, placeholder: str = "?") -> None:
    """Append a complex field (PAGEREF, TOC, ...) to a paragraph; Word computes its result."""
    for kind, text in (("begin", None), ("instr", instr), ("separate", None), ("text", placeholder), ("end", None)):
        run = par.add_run()
        if kind == "instr":
            it = _el("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {text} "
            run._r.append(it)
        elif kind == "text":
            run.text = text
        else:
            run._r.append(_el("w:fldChar", **{"w:fldCharType": kind}))


# children of w:pPr that must follow w:shd (ECMA-376 order); Word refuses files that break it
_AFTER_SHD = ("w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
              "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
              "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection",
              "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr",
              "w:sectPr", "w:pPrChange")


def _insert_shd(ppr, fill: str) -> None:
    shd = _el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": fill})
    for child in ppr:
        if child.tag in {qn(t) for t in _AFTER_SHD}:
            child.addprevious(shd)
            return
    ppr.append(shd)


_BM_ID = [900]


def bookmark(par_el, name: str) -> None:
    """Bookmark a whole paragraph (target of PAGEREF)."""
    _BM_ID[0] += 1
    start = _el("w:bookmarkStart", **{"w:id": str(_BM_ID[0]), "w:name": name})
    end = _el("w:bookmarkEnd", **{"w:id": str(_BM_ID[0])})
    ppr = par_el.find(qn("w:pPr"))
    if ppr is not None:
        ppr.addnext(start)
    else:
        par_el.insert(0, start)
    par_el.append(end)


# ---------------------------------------------------------------------------------------------- body emitter
class Emitter:
    """Creates elements at the end of the body and moves each one right after the cursor."""

    def __init__(self, doc, md_dir: Path):
        self.doc, self.md_dir = doc, md_dir
        self.cursor = None

    def _place(self, el):
        self.cursor.addnext(el)
        self.cursor = el
        return el

    def para(self, text: str, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size: Pt | None = None, keep_next: bool = False):
        p = self.doc.add_paragraph()
        add_inline(p, text, size=size)
        p.alignment = align
        if keep_next:
            p.paragraph_format.keep_with_next = True
        self._place(p._p)
        return p

    def heading(self, text: str, level: int):
        p = self.doc.add_paragraph(text, style=f"Heading {level}")
        self._place(p._p)
        return p

    def listed(self, mark: str, text: str, indent: Cm = Cm(0.63), align=WD_ALIGN_PARAGRAPH.JUSTIFY):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent, pf.first_line_indent = indent, -indent
        pf.tab_stops.add_tab_stop(indent)
        pf.space_after = Pt(3)
        p.add_run(f"{mark}\t")
        add_inline(p, text)
        p.alignment = align
        self._place(p._p)

    def code(self, lines: list[str]):
        for k, line in enumerate(lines):
            p = self.doc.add_paragraph()
            run = p.add_run(line if line else " ")
            run.font.name = "Consolas"
            run.font.size = Pt(8.5)
            pf = p.paragraph_format
            pf.space_before, pf.space_after = Pt(0), Pt(0)
            pf.line_spacing = 1.0
            pf.left_indent = Cm(0.3)
            pf.keep_with_next = k < len(lines) - 1
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _insert_shd(p._p.get_or_add_pPr(), "F3F5F8")
            self._place(p._p)
        last = self.cursor.find(qn("w:pPr"))
        sp = last.find(qn("w:spacing"))
        sp.set(qn("w:after"), "120")                      # air below the code block

    def caption(self, label: str, text: str, keep_next: bool):
        p = self.doc.add_paragraph(style="Caption")
        r = p.add_run(f"{label}. ")
        r.bold = True
        add_inline(p, text)
        p.paragraph_format.keep_with_next = keep_next
        self._place(p._p)

    def note(self, text: str):
        p = self.doc.add_paragraph()
        if text.startswith("Not:"):
            p.add_run("Not:").bold = True
            text = text[len("Not:"):]
        add_inline(p, text, size=Pt(10))
        for r in p.runs:
            r.font.size = Pt(10) if r.font.name != "Consolas" else Pt(9)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(8)
        self._place(p._p)

    def figure(self, m: re.Match):
        from PIL import Image

        src = (self.md_dir / m.group("src")).resolve()
        if not src.exists():
            raise FileNotFoundError(src)
        with Image.open(src) as im:
            w, h = im.size
        width = min(FIG_MAX_W, int(FIG_MAX_H * w / h))
        p = self.doc.add_paragraph()
        p.add_run().add_picture(str(src), width=width)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(0)
        self._place(p._p)
        cap = re.match(r"^(Şekil \d+)\.\s*(.*)$", m.group("cap"))
        if not cap:
            raise ValueError(f"figure without a number: {m.group('cap')}")
        self.caption(cap.group(1), cap.group(2), keep_next=False)

    def table(self, rows: list[list[str]], keep_together: bool = True, gap: bool = True):
        header, body = rows[0], rows[1:]
        ncol = len(header)
        t = self.doc.add_table(rows=len(rows), cols=ncol)
        style_table(t, header, body)
        if keep_together and len(body) <= 30:
            for row in t.rows[:-1]:
                for cell in row.cells:
                    for par in cell.paragraphs:
                        par.paragraph_format.keep_with_next = True
        self._place(t._tbl)
        g = self.doc.add_paragraph()                     # the template leaves an empty line under a table
        g.paragraph_format.space_after = Pt(0)
        g.paragraph_format.line_spacing = 1.0
        rpr = _el("w:rPr")
        rpr.append(_el("w:sz", **{"w:val": "12" if gap else "4"}))
        g._p.get_or_add_pPr().append(rpr)
        self._place(g._p)


def _plain(s: str) -> str:
    return re.sub(r"[*`]", "", s)


def column_widths(header: list[str], body: list[list[str]], total: int = TEXT_WIDTH_DXA) -> list[int]:
    """Widths proportional to the longest word and the typical cell length of each column."""
    ncol = len(header)
    need = []
    for j in range(ncol):
        col = [_plain(r[j]) for r in body if j < len(r)] + [_plain(header[j])]
        longest_word = max((len(w) for c in col for w in c.split()), default=4)
        typical = sorted(len(c) for c in col)[int(0.8 * (len(col) - 1))]
        need.append(max(longest_word + 2, min(typical, 60) * 0.55 + 4))
    scale = total / sum(need)
    widths = [int(n * scale) for n in need]
    widths[-1] += total - sum(widths)
    return widths


def style_table(t, header: list[str], body: list[list[str]]) -> None:
    """The template's table look: full grid in A6ADB7, light header band, 9.5 pt text, numbers right-aligned."""
    ncol = len(header)
    tbl_pr = t._tbl.tblPr
    for e in list(tbl_pr):                              # rebuilt in schema order below
        tbl_pr.remove(e)
    tbl_pr.append(_el("w:tblW", **{"w:w": str(TEXT_WIDTH_DXA), "w:type": "dxa"}))
    tbl_pr.append(_el("w:jc", **{"w:val": "center"}))
    tbl_pr.append(_el("w:tblLayout", **{"w:type": "fixed"}))
    mar = _el("w:tblCellMar")
    for edge, w in (("top", "45"), ("left", "100"), ("bottom", "45"), ("right", "100")):
        mar.append(_el(f"w:{edge}", **{"w:w": w, "w:type": "dxa"}))
    tbl_pr.append(mar)
    widths = column_widths(header, body)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(w))
    numeric = [bool([r[j] for r in body if j < len(r) and r[j]]) and
               all(NUMERIC.match(_plain(r[j])) for r in body if j < len(r) and r[j]) for j in range(ncol)]
    for i, row in enumerate([header] + body):
        tr_pr = t.rows[i]._tr.get_or_add_trPr()
        tr_pr.append(_el("w:cantSplit"))
        if i == 0:
            tr_pr.append(_el("w:tblHeader"))
        for j in range(ncol):
            cell = t.rows[i].cells[j]
            tc_pr = cell._tc.get_or_add_tcPr()
            for e in list(tc_pr):
                tc_pr.remove(e)
            tc_pr.append(_el("w:tcW", **{"w:w": str(widths[j]), "w:type": "dxa"}))
            borders = _el("w:tcBorders")
            for edge in ("top", "left", "bottom", "right"):
                borders.append(_el(f"w:{edge}", **{"w:val": "single", "w:sz": "4", "w:space": "0", "w:color": BORDER}))
            tc_pr.append(borders)
            if i == 0:
                tc_pr.append(_el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": HEAD_FILL}))
            tc_pr.append(_el("w:vAlign", **{"w:val": "center"}))
            par = cell.paragraphs[0]
            pf = par.paragraph_format
            pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(0), 1.0
            par.alignment = WD_ALIGN_PARAGRAPH.RIGHT if (numeric[j] and i > 0) else WD_ALIGN_PARAGRAPH.LEFT
            add_inline(par, row[j] if j < len(row) else "", size=TABLE_PT)
            for r in par.runs:
                if r.font.name != "Consolas":
                    r.font.size = TABLE_PT
                else:
                    r.font.size = Pt(8.5)
                if i == 0:
                    r.bold = True
                    r.font.color.rgb = INK


# --------------------------------------------------------------------------------------------- template filling
def _body_children(doc) -> list:
    return [el for el in doc.element.body.iterchildren() if el.tag in (qn("w:p"), qn("w:tbl"))]


def _text(el) -> str:
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _style(el) -> str:
    ps = el.find(f"{qn('w:pPr')}/{qn('w:pStyle')}")
    return ps.get(qn("w:val")) if ps is not None else ""


def _is_heading(el) -> bool:
    return el.tag == qn("w:p") and _style(el).lower().replace(" ", "") in ("heading1", "heading2", "başlık1", "başlık2")


def find_heading(doc, title: str):
    for el in _body_children(doc):
        if _is_heading(el) and _text(el).strip() == title:
            return el
    raise KeyError(f"template heading not found: {title}")


def _table_after(el):
    nxt = el.getnext()
    while nxt is not None and nxt.tag != qn("w:tbl"):
        nxt = nxt.getnext()
    return nxt


def _guidance_after(heading_el) -> list:
    """Bracketed guidance paragraphs directly under a heading (up to the next table or heading)."""
    out, nxt = [], heading_el.getnext()
    while nxt is not None and nxt.tag == qn("w:p") and not _is_heading(nxt):
        if _text(nxt).strip().startswith("["):
            out.append(nxt)
        nxt = nxt.getnext()
    return out


def _md_tables(lines: list[str]) -> list[list[list[str]]]:
    return [b for kind, b in blocks(lines) if kind == "table"]


def _md_paras(lines: list[str]) -> list[str]:
    return [b for kind, b in blocks(lines) if kind == "para"]


def fill_cover(doc, cover: dict[str, str]) -> None:
    title = cover["proje_adi"]
    for p in doc.paragraphs:
        t = p.text.strip()
        if t == "[PROJE ADI]":
            set_text(p, title.replace("i", "İ").replace("ı", "I").upper())
        elif t == "Proje No: [katalog numarası]":
            set_text(p, f"Proje No: {cover['proje_no']}")
        elif t == "[Proje Adı]":
            set_text(p, title)
    values = {"[Adı SOYADI]": cover["ogrenci"], "[Öğrenci numarası]": cover["ogrenci_no"],
              "[BMU1417_ÖğrenciNo_ProjeNo.zip]": cover["teslim_paketi"]}
    t0, t1 = doc.tables[0], doc.tables[1]
    for row in t0.rows:
        label, cell = row.cells[0].text.strip(), row.cells[1]
        if cell.text.strip() in values:
            fill_cell(cell, values[cell.text.strip()])
        elif label.startswith("Teslim Tarihi"):
            fill_cell(cell, cover["teslim_tarihi"])
    inner = {(0, 1): cover["ogrenci"], (0, 3): cover["ogrenci_no"], (1, 1): cover["proje_no"],
             (1, 3): cover["teslim_tarihi"], (2, 1): cover["teslim_paketi"], (2, 3): cover["sunum_tarihi"]}
    for (r, c), v in inner.items():
        fill_cell(t1.rows[r].cells[c], v)
    # declaration: the date is the delivery date; the signature line stays for the student's own signature
    beyan = next(p for p in doc.paragraphs if p.text.startswith("Tarih: ") and "İmza:" in p.text)
    date_run = beyan.runs[1]
    date_run.text = cover["teslim_tarihi"]
    _clean_rpr(date_run)


def fill_outcomes(doc) -> None:
    """X in every program outcome the project serves; page numbers as PAGEREF fields."""
    t = doc.tables[2]
    for row in t.rows[1:]:
        code = row.cells[1].text.strip().split()[0]
        fill_cell(row.cells[0], "X", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell = row.cells[3]
        prefix = cell.text.split("s.")[0].strip()
        fill_cell(cell, f"{prefix} s. ")
        par = cell.paragraphs[0]
        for k, ref in enumerate(PC_REFS[code]):
            if k:
                par.add_run(", ")
            if isinstance(ref, tuple):
                field_runs(par, f"PAGEREF {ref[0]} \\h")
                par.add_run("–")
                field_runs(par, f"PAGEREF {ref[1]} \\h")
            else:
                field_runs(par, f"PAGEREF {ref} \\h")
        proto = par.runs[0]._r.rPr
        for r in par.runs[1:]:
            if proto is not None and r._r.rPr is None:
                r._r.insert(0, copy.deepcopy(proto))


def fill_abstract(doc, lines: list[str]) -> None:
    paras = _md_paras(lines)
    abstract = [p for p in paras if not p.startswith("Anahtar Kelimeler:")]
    keywords = [p for p in paras if p.startswith("Anahtar Kelimeler:")]
    if len(abstract) != 1 or len(keywords) != 1:
        raise ValueError("Özet: one paragraph and one 'Anahtar Kelimeler:' line expected")
    for p in doc.paragraphs:
        if p.text.startswith("[150–250 kelime"):
            set_text(p, abstract[0])
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            for r in p.runs:
                r.font.size = Pt(12)
        elif p.text.startswith("Anahtar Kelimeler: ["):
            p.runs[-1].text = keywords[0].split(":", 1)[1].strip()
            _clean_rpr(p.runs[-1])


def fill_toc(doc) -> None:
    """The template's table of contents is already a TOC field (\\o "1-2"); Word rebuilds it on export
    (scripts/word_export.ps1). Only the usage box ("bu kutuyu teslimden önce silin") goes."""
    instr = [e.text for e in doc.element.body.iter(qn("w:instrText")) if e.text and "TOC" in e.text]
    if len(instr) != 1:
        raise ValueError(f"template TOC field not found ({len(instr)})")
    for tb in doc.tables:
        if tb.cell(0, 0).text.startswith("Şablonun kullanımı"):
            tb._tbl.getparent().remove(tb._tbl)
            return
    raise ValueError("usage box not found in the template")


def clear_body(doc) -> None:
    """Delete everything between '1. Giriş' and 'Ek A' except the template headings."""
    start, end = find_heading(doc, BODY_FIRST), find_heading(doc, BODY_END)
    el = start.getnext()
    while el is not None and el is not end:
        nxt = el.getnext()
        if not _is_heading(el) and el.tag in (qn("w:p"), qn("w:tbl")):
            el.getparent().remove(el)
        el = nxt


def emit_section(em: Emitter, lines: list[str], bibliography: bool = False) -> list[str]:
    """Write one section's blocks after the cursor; returns the figure/table labels written."""
    items = blocks(lines)
    labels = []
    for k, (kind, b) in enumerate(items):
        nxt = items[k + 1][0] if k + 1 < len(items) else None
        ref = re.match(r"^\[(\d+)\]\s+(.+)$", b) if kind == "para" and bibliography else None
        if ref:
            em.listed(f"[{ref.group(1)}]", ref.group(2), indent=Cm(0.9), align=WD_ALIGN_PARAGRAPH.LEFT)
        elif kind == "para":
            em.para(b)
        elif kind == "bullet":
            em.listed("•", b)
        elif kind == "number":
            em.listed(f"{b[0]}.", b[1])
        elif kind == "code":
            em.code(b)
        elif kind == "caption":
            em.caption(b.group("label"), b.group("text"), keep_next=True)
            labels.append(b.group("label"))
        elif kind == "table":
            em.table(b, gap=nxt != "note")
        elif kind == "note":
            em.note(b)
        elif kind == "figure":
            em.figure(b)
            labels.append(b.group("cap").split(".")[0])
    return labels


def fill_body(doc, sections: list[dict], md_dir: Path) -> None:
    em = Emitter(doc, md_dir)
    in_body = False
    for sec in sections:
        title = sec["title"]
        if title == BODY_FIRST:
            in_body = True
        if title == BODY_END:
            break
        if not in_body:
            continue
        if title in TEMPLATE_HEADINGS:
            em.cursor = find_heading(doc, title)
        else:
            em.heading(title, sec["level"])
        emit_section(em, sec["lines"], bibliography=title == "Kaynaklar")
    # bookmarks for the program-outcome page references
    marks = {"b3": "3. Veri, Gereksinimler ve Kaynaklar", "b4": "4. Yöntem ve Tasarım", "b5": "5. Uygulama",
             "b6": "6. Test, Deney ve Bulgular", "b7": "7. Tartışma ve Sınırlılıklar",
             "b8": "8. Etik, Hukuki ve Toplumsal Etki", "bozet": "Özet", "bekd": "Ek D. Plan ve Gerçekleşme",
             "bk": "Kaynaklar", "b1": BODY_FIRST}
    for name, title in marks.items():
        bookmark(find_heading(doc, title), name)
    seven = find_heading(doc, "7. Tartışma ve Sınırlılıklar")
    prev = seven.getprevious()
    while prev is not None and prev.tag != qn("w:p"):
        prev = prev.getprevious()
    bookmark(prev, "b6e")
    ref = find_heading(doc, "Kaynaklar")
    prev = ref.getprevious()
    while prev is not None and prev.tag != qn("w:p"):
        prev = prev.getprevious()
    bookmark(prev, "b9e")                              # last paragraph of the main text (Bölüm 9)
    last = [el for el in _body_children(doc) if el.tag == qn("w:p")][-1]
    bookmark(last, "bson")


def _section(sections: list[dict], title: str) -> dict:
    for s in sections:
        if s["title"] == title:
            return s
    raise KeyError(title)


def fill_appendices(doc, sections: list[dict]) -> None:
    # Ek A: second column by the first column's label
    ek_a = _md_tables(_section(sections, "Ek A. Kurulum ve Çalıştırma")["lines"])[0]
    values = {r[0]: r[1] for r in ek_a[1:]}
    t = _table_after(find_heading(doc, "Ek A. Kurulum ve Çalıştırma"))
    for row in t.findall(qn("w:tr")):
        cells = row.findall(qn("w:tc"))
        label = _text(cells[0]).strip()
        if label not in values:
            raise KeyError(f"Ek A row missing in the report: {label}")
        _fill_tc(cells[1], values[label])
    # Ek B: guidance -> text; rows -> table (rows added as needed)
    sec = _section(sections, "Ek B. Yapay Zekâ Kullanım Beyanı")
    h = find_heading(doc, sec["title"])
    _replace_guidance(doc, h, _md_paras(sec["lines"]))
    _fill_rows(_table_after(h), _md_tables(sec["lines"])[0][1:])
    # Ek C: X in Tam / Kısmi / Yok and the evidence
    sec = _section(sections, "Ek C. Görev ve Kanıt Tablosu")
    h = find_heading(doc, sec["title"])
    _replace_guidance(doc, h, _md_paras(sec["lines"]))
    status = {r[0]: (r[2], r[3]) for r in _md_tables(sec["lines"])[0][1:]}
    col = {"Tam": 2, "Kısmi": 3, "Yok": 4}
    t = _table_after(h)
    seen = set()
    for row in t.findall(qn("w:tr"))[1:]:
        cells = row.findall(qn("w:tc"))
        if len(cells) < 6:
            continue                                     # group rows (merged)
        code = _text(cells[0]).strip()
        st, where = status[code]
        _fill_tc(cells[col[st]], "X", center=True, bold=True)
        _fill_tc(cells[5], where)
        seen.add(code)
    missing = set(status) - seen
    if missing:
        raise KeyError(f"Ek C codes not in the template: {missing}")
    # Ek D: milestone table and risk table
    sec = _section(sections, "Ek D. Plan ve Gerçekleşme")
    h = find_heading(doc, sec["title"])
    _replace_guidance(doc, h, _md_paras(sec["lines"])[:1])
    plan, risks = _md_tables(sec["lines"])[:2]
    t = _table_after(h)
    rows = t.findall(qn("w:tr"))[1:]
    by_key = {r[0].split()[0]: r for r in plan[1:]}          # "K1 · 15.11.2026" -> K1
    for row in rows:
        cells = row.findall(qn("w:tc"))
        r = by_key[_text(cells[0]).strip().split()[0]]
        for j in (0, 1, 2, 3):                                  # the milestone label too: its date is filled
            _fill_tc(cells[j], r[j])
    risk_t = _table_after(t)
    _fill_rows(risk_t, risks[1:])


def _fill_tc(tc, text: str, center: bool = False, bold: bool | None = None) -> None:
    from docx.table import _Cell

    fill_cell(_Cell(tc, None), text, bold=bold, align=WD_ALIGN_PARAGRAPH.CENTER if center else None)


def _fill_rows(tbl, rows: list[list[str]]) -> None:
    """Write rows into a template table's body rows, cloning the last body row when more are needed."""
    trs = tbl.findall(qn("w:tr"))
    body = trs[1:]
    while len(body) < len(rows):
        clone = copy.deepcopy(body[-1])
        body[-1].addnext(clone)
        body.append(clone)
    for tr, r in zip(body, rows):
        for tc, text in zip(tr.findall(qn("w:tc")), r):
            _fill_tc(tc, text)
    for tr in body[len(rows):]:
        tr.getparent().remove(tr)


def _replace_guidance(doc, heading_el, paras: list[str]) -> None:
    guide = _guidance_after(heading_el)
    if not guide:
        raise ValueError(f"no guidance under {_text(heading_el)}")
    from docx.text.paragraph import Paragraph

    first = Paragraph(guide[0], doc.element.body)
    set_text(first, "")
    for r in list(first.runs):
        r._r.getparent().remove(r._r)
    add_inline(first, paras[0])
    for r in first.runs:
        r.font.size = Pt(12)
    first.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    cursor = guide[0]
    for extra in paras[1:]:
        p = doc.add_paragraph()
        add_inline(p, extra)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        cursor.addnext(p._p)
        cursor = p._p
    for g in guide[1:]:
        g.getparent().remove(g)


# ------------------------------------------------------------------------------------------------------ checks
def _all_paragraphs(doc):
    yield from doc.paragraphs
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                yield from c.paragraphs


def check(docx_path: Path) -> dict:
    """The template's rules on the built document; raises on the first violation."""
    doc = Document(str(docx_path))
    text = "\n".join(p.text for p in doc.paragraphs)
    cells = "\n".join(c.text for t in doc.tables for row in t.rows for c in row.cells)
    # guidance = bracketed words; IEEE numbers, "[Çevrimiçi]", intervals and code like local[*] are not
    leftover = [x for x in re.findall(r"\[[^\]\n]+\]", text + "\n" + cells)
                if x != "[Çevrimiçi]" and re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]{2}", x)
                and not re.fullmatch(r"\[[\d,;.\s−–-]+\]", x)]
    grey = [r.text for p in _all_paragraphs(doc) for r in p.runs
            if r.font.color is not None and r.font.color.type is not None and str(r.font.color.rgb) == "8A8F98"
            and r.text.strip() and set(r.text.strip()) - set("…./ ")]
    if leftover or grey:
        raise ValueError(f"template guidance left: {(leftover + grey)[:5]}")
    if any(c.text.startswith("Şablonun kullanımı") for t in doc.tables for c in t.rows[0].cells):
        raise ValueError("usage box still in the document")
    heads = [p.text.strip() for p in doc.paragraphs if p.style.name in ("Heading 1", "Heading 2")]
    pos = [heads.index(h) for h in TEMPLATE_HEADINGS]
    if pos != sorted(pos):
        raise ValueError("template headings out of order")
    abstract = next(p.text for p in doc.paragraphs if p.style.name == "Normal" and len(p.text.split()) > 100)
    n_words = len(abstract.split())
    if not 150 <= n_words <= 250:
        raise ValueError(f"Özet has {n_words} words (150–250 required)")
    figs = [p.text for p in doc.paragraphs if p.style.name == "Caption" and p.text.startswith("Şekil")]
    tabs = [p.text for p in doc.paragraphs if p.style.name == "Caption" and p.text.startswith("Tablo")]
    for i, cap in enumerate(figs, 1):
        if not cap.startswith(f"Şekil {i}."):
            raise ValueError(f"figure numbering: {cap}")
    for i, cap in enumerate(tabs, 1):
        if not cap.startswith(f"Tablo {i}."):
            raise ValueError(f"table numbering: {cap}")
    ek_c = next(t for t in doc.tables if t.rows[0].cells[0].text.strip() == "Kod")
    marks = {"Tam": 0, "Kısmi": 0, "Yok": 0}
    for row in ek_c.rows[1:]:
        if len({id(c._tc) for c in row.cells}) == 6:
            for j, k in ((2, "Tam"), (3, "Kısmi"), (4, "Yok")):
                marks[k] += row.cells[j].text.strip() == "X"
    if sum(marks.values()) != 31:
        raise ValueError(f"Ek C has {sum(marks.values())} marked tasks (31 expected)")
    return {"words_abstract": n_words, "figures": len(figs), "tables": len(tabs), "ek_c": marks,
            "headings": len(heads)}


def build(md_path: Path, template: Path, out: Path) -> dict:
    text = md_path.read_text(encoding="utf-8")
    cover, sections = parse_markdown(text)
    titles = [s["title"] for s in sections]
    missing = [h for h in TEMPLATE_HEADINGS if h not in titles]
    if missing:
        raise ValueError(f"report misses template headings: {missing}")
    doc = Document(str(template))
    fill_cover(doc, cover)
    fill_outcomes(doc)
    fill_abstract(doc, _section(sections, "Özet")["lines"])
    fill_toc(doc)
    clear_body(doc)
    fill_body(doc, sections, md_path.parent)
    fill_appendices(doc, sections)
    # the student's document, not the instructor's template: own author and dates; the licence stamp
    # (comments, subject, keywords) is written by license_guard.stamp_tree after the build
    cp = doc.core_properties
    cp.title = cover["proje_adi"]
    cp.author = cp.last_modified_by = cover["yazar"]
    cp.created = cp.modified = datetime.now(timezone.utc).replace(microsecond=0)
    cp.revision = 1
    cp.subject = cp.keywords = cp.comments = ""
    pkg = doc.part.package                      # the template's page-1 thumbnail shows the empty template
    for rid, rel in list(pkg.rels.items()):
        if rel.reltype.endswith("/thumbnail"):
            del pkg.rels[rid]
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return check(out)
