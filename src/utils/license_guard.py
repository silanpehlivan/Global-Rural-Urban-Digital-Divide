"""License guard: CC BY-NC-SA 4.0 compliance for every derived output.

Ookla Open Data is licensed CC BY-NC-SA 4.0. Any map, merged dataset or prediction derived
from it must (i) attribute Ookla, (ii) be non-commercial, (iii) be shared under the same
license. This module stamps that notice into the *metadata or footer* of each output type
and can audit a directory for unstamped files.

    python -m src.utils.license_guard --audit outputs deliverables/canva_assets
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

LICENSE_ID = "CC BY-NC-SA 4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
STAMP_KEY = "grudd_license"
ATTRIBUTION = (
    "Speedtest(R) by Ookla(R) Global Fixed and Mobile Network Performance Maps "
    "(Ookla Open Data, CC BY-NC-SA 4.0); Measurement Lab NDT; WorldPop; GADM; "
    "Natural Earth; Mapzen/AWS Terrain Tiles"
)
NOTICE = (
    f"Derived work - {LICENSE_ID} ({LICENSE_URL}). Non-commercial use only; "
    f"share alike. Sources: {ATTRIBUTION}."
)
FOOTER_SHORT = f"Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: {LICENSE_ID} - ticari olmayan, aynı lisansla paylaşım"

STAMPABLE = {".parquet", ".png", ".svg", ".html", ".json", ".csv", ".md", ".docx"}


def license_metadata() -> dict[str, str]:
    return {
        STAMP_KEY: LICENSE_ID,
        "license_url": LICENSE_URL,
        "attribution": ATTRIBUTION,
        "commercial_use": "prohibited",
        "share_alike": "required",
    }


# --------------------------------------------------------------------------- writers
def stamp_arrow_table(table):
    """Return a pyarrow Table whose schema metadata carries the license notice."""
    meta = dict(table.schema.metadata or {})
    meta.update({k.encode(): v.encode() for k, v in license_metadata().items()})
    return table.replace_schema_metadata(meta)


def write_parquet(df: pd.DataFrame, path: str | Path, compression: str = "zstd") -> Path:
    """Write a DataFrame to Parquet with license metadata."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    table = stamp_arrow_table(pa.Table.from_pandas(df, preserve_index=False))
    pq.write_table(table, path, compression=compression)
    return path


def write_csv(df: pd.DataFrame, path: str | Path, **kwargs: Any) -> Path:
    """CSV cannot hold metadata without breaking parsers -> sidecar ``<name>.LICENSE.txt``."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=kwargs.pop("index", False), encoding="utf-8", **kwargs)
    stamp_file(path)
    return path


def write_json(obj: Any, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(obj) if isinstance(obj, dict) else {"data": obj}
    payload["_license"] = license_metadata()
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=_json_default), encoding="utf-8")
    return path


def _json_default(o: Any) -> Any:
    import numpy as np

    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (pd.Timestamp, Path)):
        return str(o)
    raise TypeError(f"Not JSON serialisable: {type(o)}")


def add_figure_footer(fig, text: str = FOOTER_SHORT, fontsize: float = 6.0) -> None:
    """Draw the license footer inside a matplotlib figure (visible stamp)."""
    # anchored just below the drawn content (tight bbox), so it never overlaps axes and adds no empty band
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    w, h = fig.get_figwidth(), fig.get_figheight()
    fig.text(min(bb.x1 / w, 1.0), bb.y0 / h - 0.01, text, ha="right", va="top", fontsize=fontsize,
             color="#555555", alpha=0.9)


def save_figure(fig, path: str | Path, dpi: int = 300, formats: Iterable[str] = ("png", "svg")) -> list[Path]:
    """Save a matplotlib figure at ``dpi`` in several formats, with footer + metadata stamps."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    add_figure_footer(fig)
    out: list[Path] = []
    for fmt in formats:
        p = path.with_suffix(f".{fmt}")
        meta = {"png": {"Copyright": NOTICE, "Description": NOTICE},
                "svg": {"Rights": NOTICE, "Description": NOTICE}}.get(fmt)
        fig.savefig(p, dpi=dpi, bbox_inches="tight", metadata=meta)
        stamp_file(p)
        out.append(p)
    return out


# --------------------------------------------------------------------------- stamping
def _stamp_png(path: Path) -> None:
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo

    with Image.open(path) as im:
        info = PngInfo()
        for k, v in (im.info or {}).items():
            if isinstance(v, str) and k not in (STAMP_KEY, "License"):
                info.add_text(k, v)
        info.add_text(STAMP_KEY, LICENSE_ID)
        info.add_text("License", NOTICE)
        dpi = im.info.get("dpi", (300, 300))
        im.load()
        im.save(path, pnginfo=info, dpi=dpi)


def _stamp_svg(path: Path) -> None:
    txt = path.read_text(encoding="utf-8")
    if STAMP_KEY in txt:
        return
    comment = f"<!-- {STAMP_KEY}: {NOTICE} -->"
    txt = re.sub(r"(<svg\b[^>]*>)", r"\1" + comment.replace("\\", "\\\\"), txt, count=1)
    path.write_text(txt, encoding="utf-8")


def _stamp_html(path: Path) -> None:
    txt = path.read_text(encoding="utf-8")
    if STAMP_KEY in txt:
        return
    footer = (f'<div class="{STAMP_KEY}" style="position:fixed;bottom:0;right:0;z-index:9999;'
              f'background:rgba(255,255,255,.85);font:11px sans-serif;padding:2px 6px;">'
              f'{FOOTER_SHORT} &middot; <a href="{LICENSE_URL}">{LICENSE_ID}</a></div>')
    meta = f'<meta name="{STAMP_KEY}" content="{NOTICE}">'
    if "</head>" in txt:
        txt = txt.replace("</head>", meta + "</head>", 1)
    txt = txt.replace("</body>", footer + "</body>", 1) if "</body>" in txt else txt + footer
    path.write_text(txt, encoding="utf-8")


def _stamp_json(path: Path) -> None:
    obj = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(obj, dict) and "_license" in obj:
        return
    write_json(obj if isinstance(obj, dict) else {"data": obj}, path)


def _stamp_parquet(path: Path) -> None:
    import pyarrow.parquet as pq

    table = pq.read_table(path)
    if table.schema.metadata and STAMP_KEY.encode() in table.schema.metadata:
        return
    pq.write_table(stamp_arrow_table(table), path, compression="zstd")


def _stamp_sidecar(path: Path) -> None:
    side = path.with_name(path.name + ".LICENSE.txt")
    side.write_text(f"{STAMP_KEY}: {LICENSE_ID}\n{NOTICE}\n", encoding="utf-8")


def _stamp_md(path: Path) -> None:
    txt = path.read_text(encoding="utf-8")
    if STAMP_KEY in txt:
        return
    path.write_text(txt.rstrip() + f"\n\n<!-- {STAMP_KEY}: {LICENSE_ID} -->\n---\n*{FOOTER_SHORT}*\n",
                    encoding="utf-8")


def _stamp_docx(path: Path) -> None:
    import docx

    d = docx.Document(str(path))
    cp = d.core_properties
    cp.comments = f"{STAMP_KEY}: {LICENSE_ID} - non-commercial, share-alike. {LICENSE_URL}"[:255]
    cp.subject = ("Derived from Ookla Open Data; M-Lab NDT; WorldPop; GADM; Natural Earth; BTK")[:255]
    cp.keywords = f"{LICENSE_ID}; non-commercial; share-alike"
    d.save(str(path))


_DISPATCH = {".png": _stamp_png, ".svg": _stamp_svg, ".html": _stamp_html, ".json": _stamp_json,
             ".parquet": _stamp_parquet, ".csv": _stamp_sidecar, ".md": _stamp_md, ".docx": _stamp_docx}


def stamp_file(path: str | Path) -> Path:
    path = Path(path)
    fn = _DISPATCH.get(path.suffix.lower())
    if fn is None:
        raise ValueError(f"No license stamper for {path.suffix}")
    fn(path)
    return path


def verify_stamp(path: str | Path) -> bool:
    path = Path(path)
    suf = path.suffix.lower()
    if suf == ".png":
        from PIL import Image

        with Image.open(path) as im:
            return im.info.get(STAMP_KEY) == LICENSE_ID
    if suf in (".svg", ".html", ".md"):
        return STAMP_KEY in path.read_text(encoding="utf-8", errors="ignore")
    if suf == ".json":
        try:
            return "_license" in json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, TypeError):
            return False
    if suf == ".parquet":
        import pyarrow.parquet as pq

        meta = pq.read_schema(path).metadata or {}
        return meta.get(STAMP_KEY.encode()) == LICENSE_ID.encode()
    if suf == ".csv":
        return path.with_name(path.name + ".LICENSE.txt").exists()
    if suf == ".docx":
        import docx

        return STAMP_KEY in (docx.Document(str(path)).core_properties.comments or "")
    return True


def iter_outputs(roots: Iterable[str | Path]) -> Iterable[Path]:
    for root in roots:
        root = Path(root)
        if root.is_file():
            yield root
            continue
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() in STAMPABLE and not p.name.endswith(".LICENSE.txt"):
                yield p


def audit(roots: Iterable[str | Path]) -> pd.DataFrame:
    rows = [{"file": str(p), "stamped": verify_stamp(p)} for p in iter_outputs(roots)]
    return pd.DataFrame(rows, columns=["file", "stamped"])


def stamp_tree(roots: Iterable[str | Path]) -> int:
    n = 0
    for p in iter_outputs(roots):
        if not verify_stamp(p):
            stamp_file(p)
            n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="CC BY-NC-SA 4.0 license guard")
    ap.add_argument("--audit", nargs="+", metavar="DIR", help="report unstamped outputs")
    ap.add_argument("--stamp", nargs="+", metavar="DIR", help="stamp every unstamped output")
    args = ap.parse_args(argv)
    if args.stamp:
        print(f"Stamped {stamp_tree(args.stamp)} file(s).")
    if args.audit:
        rep = audit(args.audit)
        bad = rep[~rep["stamped"]]
        print(f"{len(rep)} output file(s) checked, {len(bad)} unstamped.")
        for f in bad["file"]:
            print("  UNSTAMPED:", f)
        return 1 if len(bad) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
