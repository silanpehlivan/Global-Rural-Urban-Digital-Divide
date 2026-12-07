"""Fill ``{{ ... }}`` placeholders in Markdown templates from ``results/metrics_summary.json``.

Every number in the report, Canva plan, DATASHEET and MODEL_CARD is resolved here, so documents cannot drift
from the pipeline's real outputs. An unresolved placeholder raises - the build fails instead of printing a guess.

Syntax ``{{ <path> | <format> }}``

* path: ``kf.<finding_id>`` (key_findings), or a dotted path into the summary. List elements are selected
  with ``[key=value,key2=value2]``, e.g. ``rq1.tr[net_type=fixed,year_quarter=2026Q3].oran``;
  ``csv:<table>.csv[col=value].column`` reads ``outputs/tables``.
* format: ``2`` (decimals), ``pct1`` (x100, %), ``x2`` (multiplier ×), ``int`` (thousands), ``m1`` (millions),
  ``p`` (p-value: <0,001 style), ``raw``. Turkish decimal comma is used.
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


def _tr_num(x: float, nd: int) -> str:
    s = f"{x:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def format_value(v: Any, fmt: str | None) -> str:
    if isinstance(v, (list, tuple)):
        return ", ".join(str(x) for x in v)
    if fmt in (None, "raw") or isinstance(v, str):
        if isinstance(v, float) and fmt is None:
            return _tr_num(v, 2)
        return str(v)
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        raise UnresolvedPlaceholder(f"value is {v}")
    v = float(v)
    if fmt == "int":
        return _tr_num(v, 0)
    if fmt.startswith("pct"):
        return "%" + _tr_num(v * 100, int(fmt[3:] or 1))
    if fmt.startswith("x"):
        return "×" + _tr_num(v, int(fmt[1:] or 2))
    if fmt.startswith("m"):
        return _tr_num(v / 1e6, int(fmt[1:] or 1))
    if fmt == "p":
        return "< 0,001" if v < 0.001 else _tr_num(v, 3)
    if fmt.isdigit():
        return _tr_num(v, int(fmt))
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


def fill(template: str, summary: dict, tables_dir: Path | None = None) -> tuple[str, list[str]]:
    """Return (filled text, list of resolved paths). Raises on the first unresolved placeholder."""
    tables_dir = tables_dir or PROJECT_ROOT / "outputs" / "tables"
    used: list[str] = []

    def sub(m: re.Match) -> str:
        path, fmt = m.group(1), m.group(2)
        try:
            v = resolve(path, summary, tables_dir)
            out = format_value(v, fmt)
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


def _cell(v: Any, nd: int = 3) -> str:
    if isinstance(v, (bool,)) or (hasattr(v, "dtype") and str(getattr(v, "dtype", "")) == "bool"):
        return "evet" if v else "hayır"
    if isinstance(v, (int,)) and not isinstance(v, bool):
        return _tr_num(v, 0)
    if isinstance(v, float):
        if not math.isfinite(v):
            return "–"
        if float(v).is_integer() and abs(v) >= 100:
            return _tr_num(v, 0)
        return _tr_num(v, nd)
    return str(v)


def markdown_table(df: pd.DataFrame, cols: list[str], nd: int = 3, headers: list[str] | None = None) -> str:
    hdr = headers or cols
    lines = ["| " + " | ".join(hdr) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(_cell(r[c].item() if hasattr(r[c], "item") else r[c], nd) for c in cols) + " |")
    return "\n".join(lines)


def render_tables(text: str, tables_dir: Path | None = None, results_dir: Path | None = None) -> str:
    """Replace ``<!-- TABLE: file.csv | col1,col2 | nd=2;filter=col:val;sort=-col;head=10;headers=A,B -->``."""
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
        return markdown_table(df, cols, int(opts.get("nd", 3)), headers)

    return TABLE_DIRECTIVE.sub(sub, text)


def expand_tokens(text: str, summary: dict) -> str:
    """@LATEST@ / @JOIN@ / @FIRST@ -> quarters resolved by the run (lets table filters follow the live quarter)."""
    run = summary.get("run", {})
    qs = run.get("quarters_cross_section") or ["?"]
    pq = run.get("panel_quarters") or [qs[0], qs[-1]]
    return text.replace("@LATEST@", qs[-1]).replace("@JOIN@", run.get("join_quarter", "?")).replace("@FIRST@", pq[0])


def render_document(template_path: Path, out_path: Path, summary_path: Path | None = None) -> list[str]:
    """Tables first, then scalar placeholders; writes ``out_path`` and returns the resolved paths."""
    summary = json.loads((summary_path or PROJECT_ROOT / "results" / "metrics_summary.json").read_text(encoding="utf-8"))
    text = expand_tokens(template_path.read_text(encoding="utf-8"), summary)
    text = render_tables(text)
    text, used = fill(text, summary)
    text = text.replace("p = < ", "p < ")      # "p = < 0,001" -> "p < 0,001"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return used
