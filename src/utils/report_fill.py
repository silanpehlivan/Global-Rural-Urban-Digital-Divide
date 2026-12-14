"""Fill ``{{ ... }}`` placeholders in Markdown templates from ``results/metrics_summary.json``.

Every number in the report, Canva plan, DATASHEET and MODEL_CARD is resolved here, so documents cannot drift
from the pipeline's real outputs. An unresolved placeholder raises - the build fails instead of printing a guess.

Syntax ``{{ <path> | <format> }}``

* path: ``kf.<finding_id>`` (key_findings), or a dotted path into the summary. List elements are selected
  with ``[key=value,key2=value2]``, e.g. ``rq1.tr[net_type=fixed,year_quarter=2026Q3].oran``;
  ``csv:<table>.csv[col=value].column`` reads ``outputs/tables``.
* format: ``2`` (decimals), ``pct1`` (x100, %), ``pc1`` (value already in percent, %), ``x2`` (multiplier ×),
  ``int`` (thousands), ``m1`` (millions), ``sci1`` (scientific: 2,8 × 10⁻¹⁵), ``p`` (p-value: <0,001 style), ``raw``;
  an ``en`` prefix (``en2``, ``enpct1``, ``enm1``, ``enx2``, ``enp``) prints English decimals for an abstract.
  Turkish decimal comma and thousands dot are used.

``tdk=True`` (used for the report and the Canva plan) also follows TDK typography: the minus sign is U+2212 and the
percent sign precedes the signed number (``%−8,2``). Table cells never contain a raw ``|`` (it would split a Markdown
cell), and ``labels=`` / ``int=`` / ``p=`` table options map codes to Turkish labels, print counts without decimals
and print p values as ``< 0,001`` below 0.001.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import pandas as pd

from src.utils.config import PROJECT_ROOT

PLACEHOLDER = re.compile(r"\{\{\s*([^|}]+?)\s*(?:\|\s*([a-z0-9]+)\s*)?\}\}")
SELECTOR = re.compile(r"^(?P<name>[^\[]*)\[(?P<sel>[^\]]+)\]$")


class UnresolvedPlaceholder(KeyError):
    pass


MINUS = "\u2212"   # typographic minus sign (TDK)
SUPERSCRIPT = str.maketrans("-0123456789", "\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")


def _tr_num(x: float, nd: int, tdk: bool = False) -> str:
    s = f"{x:,.{nd}f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    if s.startswith("-") and float(s.lstrip("-").replace(".", "").replace(",", ".")) == 0:
        s = s[1:]            # no "-0,0"
    return s.replace("-", MINUS) if tdk else s


def tr_sci(x: float, nd: int = 1, tdk: bool = True) -> str:
    """2.7565e-15 -> '2,8 × 10⁻¹⁵' (Turkish decimal comma, superscript exponent)."""
    if x == 0:
        return "0"
    mant, exp = f"{x:.{nd}e}".split("e")
    return f"{_tr_num(float(mant), nd, tdk)} × 10{str(int(exp)).translate(SUPERSCRIPT)}"


def format_value(v: Any, fmt: str | None, tdk: bool = False) -> str:
    if isinstance(v, (list, tuple)):
        return ", ".join(str(x) for x in v)
    if fmt in (None, "raw") or isinstance(v, str):
        if isinstance(v, float) and fmt is None:
            return _tr_num(v, 2, tdk)
        return str(v)
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        raise UnresolvedPlaceholder(f"value is {v}")
    v = float(v)
    if fmt.startswith("en"):                       # English abstract: decimal point, "%" after the number
        f = fmt[2:]
        if f.startswith("pct"):
            s = f"{v * 100:.{int(f[3:] or 1)}f}%"
        elif f.startswith("m"):
            s = f"{v / 1e6:.{int(f[1:] or 1)}f}"
        elif f.startswith("x"):
            s = f"×{v:.{int(f[1:] or 2)}f}"
        elif f == "p":
            s = "< 0.001" if v < 0.001 else f"{v:.3f}"
        else:
            s = f"{v:,.{int(f or 2)}f}"
        return s.replace("-", MINUS) if tdk else s   # same typographic minus as the Turkish text
    if fmt == "int":
        return _tr_num(v, 0, tdk)
    if fmt.startswith("pct"):
        return "%" + _tr_num(v * 100, int(fmt[3:] or 1), tdk)
    if fmt.startswith("pc"):
        return "%" + _tr_num(v, int(fmt[2:] or 1), tdk)
    if fmt.startswith("sci"):
        return tr_sci(v, int(fmt[3:] or 1), tdk)
    if fmt.startswith("x"):
        return "×" + _tr_num(v, int(fmt[1:] or 2), tdk)
    if fmt.startswith("m"):
        return _tr_num(v / 1e6, int(fmt[1:] or 1), tdk)
    if fmt == "p":
        return "< 0,001" if v < 0.001 else _tr_num(v, 3, tdk)
    if fmt.isdigit():
        return _tr_num(v, int(fmt), tdk)
    raise ValueError(f"unknown format {fmt}")


def _select(obj: Any, part: str) -> Any:
    m = SELECTOR.match(part)
    name, sel = (m.group("name"), m.group("sel")) if m else (part, None)
    if name:
        if isinstance(obj, dict) and name in obj:
            obj = obj[name]
        elif isinstance(obj, list) and name.isdigit():
            obj = obj[int(name)]
        else:
            raise UnresolvedPlaceholder(name)
    if sel:
        conds = dict(c.split("=", 1) for c in sel.split(","))
        hits = [r for r in obj if all(str(r.get(k)) == v for k, v in conds.items())]
        if not hits:
            raise UnresolvedPlaceholder(f"no row with {conds}")
        obj = hits[0]
    return obj


def _split_path(path: str) -> list[str]:
    parts, depth, cur = [], 0, ""
    for ch in path:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        if ch == "." and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def resolve(path: str, summary: dict, tables_dir: Path) -> Any:
    path = path.strip()
    if path.startswith("kf."):
        fid = path[3:]
        for k in summary.get("key_findings", []):
            if k["id"] == fid:
                return k["value"]
        raise UnresolvedPlaceholder(path)
    if path.startswith("csv:"):
        m = re.match(r"csv:([^\[]+)\[([^\]]+)\]\.(.+)$", path)
        if not m:
            raise UnresolvedPlaceholder(path)
        df = pd.read_csv(tables_dir / m.group(1))
        for cond in m.group(2).split(","):
            k, v = cond.split("=", 1)
            df = df[df[k].astype(str) == v]
        if df.empty:
            raise UnresolvedPlaceholder(path)
        return df.iloc[0][m.group(3)].item() if hasattr(df.iloc[0][m.group(3)], "item") else df.iloc[0][m.group(3)]
    obj: Any = summary
    for part in _split_path(path):
        obj = _select(obj, part)
    return obj


def fill(template: str, summary: dict, tables_dir: Path | None = None, tdk: bool = False) -> tuple[str, list[str]]:
    """Return (filled text, list of resolved paths). Raises on the first unresolved placeholder."""
    tables_dir = tables_dir or PROJECT_ROOT / "outputs" / "tables"
    used: list[str] = []

    def sub(m: re.Match) -> str:
        path, fmt = m.group(1), m.group(2)
        try:
            v = resolve(path, summary, tables_dir)
            out = format_value(v, fmt, tdk)
        except (UnresolvedPlaceholder, KeyError, IndexError, ValueError) as err:
            raise UnresolvedPlaceholder(f"{{{{ {path} | {fmt} }}}}: {err}") from err
        used.append(path)
        return out

    return PLACEHOLDER.sub(sub, template), used


def render_file(template_path: Path, out_path: Path, summary_path: Path | None = None) -> list[str]:
    summary = json.loads((summary_path or PROJECT_ROOT / "results" / "metrics_summary.json").read_text(encoding="utf-8"))
    text, used = fill(template_path.read_text(encoding="utf-8"), summary)
    out_path.write_text(text, encoding="utf-8")
    return used


TABLE_DIRECTIVE = re.compile(r"<!--\s*TABLE:\s*(?P<src>[^|]+?)\s*\|\s*(?P<cols>[^|]+?)\s*(?:\|\s*(?P<opts>[^>]*?))?\s*-->")


# Turkish display labels for codes and variable names that appear as table values (data files stay unchanged).
LABELS: dict[str, str] = {
    # network type
    "fixed": "Sabit", "mobile": "Mobil",
    # MLlib features (ntl = GHSL built-up surface, not night lights)
    "urban": "Kentsel sınıf (DEGURBA)", "lag_urban": "Komşu kentsel pay",
    "log_ntl": "Yapılaşma (log, GHSL)", "lag_log_ntl": "Komşu yapılaşma (log, GHSL)",
    "log_pop_density": "Nüfus yoğunluğu (log)", "lag_log_pop_density": "Komşu nüfus yoğunluğu (log)",
    "log_road": "Yol yoğunluğu (log)", "lag_log_road": "Komşu yol yoğunluğu (log)",
    "elev_km": "Yükseklik (km)", "lag_elev_km": "Komşu yükseklik (km)",
    "slope": "Eğim", "lag_slope": "Komşu eğim",
    "lag_target": "Komşu hız (blok dışı hedef gecikmesi)", "has_lag_target": "Komşu hız var mı",
    # CNN channels
    "pop": "Nüfus", "ntl": "Yapılaşma (GHSL)", "road": "Yol yoğunluğu", "elev": "Yükseklik",
    # BTK indicators
    "sabit_genisbant_100": "Sabit genişbant abone / 100 kişi", "fiber_abone_100": "Fiber abone / 100 kişi",
    "mobil_genisbant_100": "Mobil genişbant abone / 100 kişi", "fiber_payi": "Fiber payı", "xdsl_payi": "xDSL payı",
    "fiber_km_10bin_kisi": "Fiber km / 10.000 kişi", "fiber_km_100km2": "Fiber km / 100 km²",
    # manifest dataset ids
    "mlab/ndt/statistics_api": "M-Lab NDT (Statistics API)", "turkey/btk_il_bulteni": "BTK il bülteni",
    "worldpop/TUR": "WorldPop Türkiye",
    # local Moran (LISA) cluster codes
    "HH": "Yüksek–Yüksek", "LL": "Düşük–Düşük", "LH": "Düşük–Yüksek", "HL": "Yüksek–Düşük",
}


def label(v: Any, extra: dict[str, str] | None = None) -> Any:
    """Turkish label for a code; ``ookla/fixed/2026Q3`` -> ``Ookla sabit 2026Q3``. Unknown values pass through."""
    if not isinstance(v, str):
        return v
    table = {**LABELS, **(extra or {})}
    if v in table:
        return table[v]
    m = re.fullmatch(r"ookla/(fixed|mobile)/(\d{4}Q\d)", v)
    if m:
        return f"Ookla {table[m.group(1)].lower()} {m.group(2)}"
    return v


def _cell(v: Any, nd: int = 3, tdk: bool = False, as_int: bool = False, as_p: bool = False) -> str:
    if isinstance(v, (bool,)) or (hasattr(v, "dtype") and str(getattr(v, "dtype", "")) == "bool"):
        return "evet" if v else "hayır"
    if isinstance(v, (int,)) and not isinstance(v, bool):
        return _tr_num(v, 0, tdk)
    if isinstance(v, float):
        if not math.isfinite(v):
            return "–"
        if as_p:                                   # APA: never "0,000"
            return "< 0,001" if v < 0.001 else _tr_num(v, 3, tdk)
        if as_int or (float(v).is_integer() and abs(v) >= 100):
            return _tr_num(v, 0, tdk)
        return _tr_num(v, nd, tdk)
    return str(v).replace("|", "\u2223")     # a raw "|" would split the Markdown cell (e.g. Heckman E[y*|X])


def markdown_table(df: pd.DataFrame, cols: list[str], nd: int = 3, headers: list[str] | None = None,
                   tdk: bool = False, int_cols: set[str] | None = None, p_cols: set[str] | None = None) -> str:
    hdr = headers or cols
    int_cols, p_cols = int_cols or set(), p_cols or set()
    lines = ["| " + " | ".join(hdr) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(_cell(r[c].item() if hasattr(r[c], "item") else r[c], nd, tdk, c in int_cols,
                                             c in p_cols) for c in cols) + " |")
    return "\n".join(lines)


def render_tables(text: str, tables_dir: Path | None = None, results_dir: Path | None = None, tdk: bool = False,
                  extra_labels: dict[str, str] | None = None) -> str:
    """Replace ``<!-- TABLE: file.csv | col1,col2 | nd=2;filter=col:val;sort=-col;head=10;headers=A,B -->``.

    Extra options: ``labels=col1,col2`` (Turkish labels via :func:`label`), ``int=col1,col2`` (no decimals),
    ``p=col1,col2`` (p values: ``< 0,001`` below 0.001, otherwise three decimals)."""
    tables_dir = tables_dir or PROJECT_ROOT / "outputs" / "tables"
    results_dir = results_dir or PROJECT_ROOT / "results"

    def sub(m: re.Match) -> str:
        src = m.group("src").strip()
        cols = [c.strip() for c in m.group("cols").split(",")]
        opts = dict(o.split("=", 1) for o in (m.group("opts") or "").split(";") if "=" in o)
        if src == "manifest":
            man = json.loads((results_dir / "data_manifest.json").read_text(encoding="utf-8"))
            df = pd.DataFrame(man["datasets"])
        else:
            p = tables_dir / src
            if not p.exists():
                raise UnresolvedPlaceholder(f"table {src} missing")
            df = pd.read_csv(p)
        for f in filter(None, opts.get("filter", "").split("&")):
            k, v = f.split(":", 1)
            df = df[df[k].astype(str).isin(v.split("|"))]
        if "sort" in opts:
            key = opts["sort"]
            df = df.sort_values(key.lstrip("-"), ascending=not key.startswith("-"))
        if "head" in opts:
            df = df.head(int(opts["head"]))
        missing = [c for c in cols if c not in df.columns]
        if missing or df.empty:
            raise UnresolvedPlaceholder(f"table {src}: missing columns {missing} or no rows")
        headers = opts["headers"].split(",") if "headers" in opts else None
        for c in filter(None, opts.get("labels", "").split(",")):
            df = df.assign(**{c: df[c].map(lambda v: label(v, extra_labels))})
        int_cols = set(filter(None, opts.get("int", "").split(",")))
        p_cols = set(filter(None, opts.get("p", "").split(",")))
        return markdown_table(df, cols, int(opts.get("nd", 3)), headers, tdk, int_cols, p_cols)

    return TABLE_DIRECTIVE.sub(sub, text)


def expand_tokens(text: str, summary: dict) -> str:
    """@LATEST@ / @CS0@ / @JOIN@ / @FIRST@ -> quarters resolved by the run (lets table filters follow the live quarter).

    @CS0@ is the first cross-section quarter, @FIRST@ the first panel quarter."""
    run = summary.get("run", {})
    qs = run.get("quarters_cross_section") or ["?"]
    pq = run.get("panel_quarters") or [qs[0], qs[-1]]
    return text.replace("@LATEST@", qs[-1]).replace("@CS0@", qs[0]).replace("@JOIN@", run.get("join_quarter", "?")).replace("@FIRST@", pq[0])


TABLE_NO = "@TABLO@"
FIGURE = re.compile(r"^!\[(?P<alt>[^\]]*)\]\((?P<src>[^)]+)\)", re.M)


def number_captions(text: str) -> str:
    """Number figures and tables in reading order: ``![alt](f.png)`` -> ``![Şekil 3. alt](f.png)``;
    every ``@TABLO@`` token -> the next table number (written by hand in the caption line above a table)."""
    n_fig = 0

    def fig(m: re.Match) -> str:
        nonlocal n_fig
        n_fig += 1
        return f"![Şekil {n_fig}. {m.group('alt')}]({m.group('src')})"

    text = FIGURE.sub(fig, text)
    parts = text.split(TABLE_NO)
    return "".join(p + (str(i + 1) if i < len(parts) - 1 else "") for i, p in enumerate(parts))


def render_document(template_path: Path, out_path: Path, summary_path: Path | None = None, tdk: bool = False,
                    captions: bool = False) -> list[str]:
    """Tables first, then scalar placeholders; writes ``out_path`` and returns the resolved paths.

    ``tdk=True`` applies TDK number typography (see module docstring); country codes in ``labels=`` columns are
    shown with the Turkish names from ``summary["country_names"]``."""
    summary = json.loads((summary_path or PROJECT_ROOT / "results" / "metrics_summary.json").read_text(encoding="utf-8"))
    text = expand_tokens(template_path.read_text(encoding="utf-8"), summary)
    text = render_tables(text, tdk=tdk, extra_labels=summary.get("country_names", {}))
    text, used = fill(text, summary, tdk=tdk)
    text = text.replace("p = < ", "p < ")      # "p = < 0,001" -> "p < 0,001"
    if captions:
        text = number_captions(text)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return used
