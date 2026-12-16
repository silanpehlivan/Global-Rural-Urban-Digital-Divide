"""Build the submission package BMU1417_<student no>_<project no>.zip with 1-Kod, 2-Rapor and 3-Sunum.

1-Kod   every file git tracks or would track (``.gitignore`` respected) except the raw and processed data
        (``data/``) and the local Claude Code settings (``.claude/``), plus the trained CNN weights
        (``outputs/models/``), which ``.gitignore`` keeps out of the repository; they get a licence note.
        The GADM-derived province boundaries are also kept out of the public repository (the GADM licence
        allows no redistribution) but go into the package, which is academic use.
2-Rapor the report in the instructor's template (docx, and the PDF when it exists) from the delivery folder
        next to the repository: the copy handed in, which stays out of the public repository.
3-Sunum the deck (pptx and/or pdf) from the delivery folder next to the repository.

The package name comes from the ``teslim_paketi`` field of the report's KAPAK comment. The zip is not
written when a file holds an address at a personal mail provider or when the package exceeds 250 MB.

    python scripts/make_package.py [--out PATH] [--report-dir DIR] [--deck-dir DIR] [--list]
"""
from __future__ import annotations

import argparse
import hashlib
import io
import os
import re
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.utils import license_guard as lg  # noqa: E402

TEMPLATE = ROOT / "deliverables" / "templates" / "Akademik_Proje_Raporu.tmpl.md"
LIMIT_BYTES = 250 * 10**6
EXCLUDED_DIRS = ("data/", ".claude/")
EXTRA_DIRS = ("outputs/models",)                      # ignored by git, but the K3 threshold asks for the model
# ignored by git because the GADM licence allows no redistribution; the course package still needs them
EXTRA_FILES = ("outputs/maps/turkey_provinces_tr_ddi.geojson", "outputs/maps/turkiye_dijital_ucurum_panosu.html")
# personal mail providers; an address at one of them (name@provider.tld) must not leave in the zip
MAIL_PROVIDERS = ("gmail", "hotmail", "outlook", "yahoo", "icloud", "yandex")
MAIL_RE = re.compile(rb"[\w.+-]+@(" + b"|".join(p.encode() for p in MAIL_PROVIDERS) + rb")\.[a-z]{2,}", re.I)
CONTAINERS = {".docx", ".pptx", ".xlsx"}               # zip files whose members must be searched as well


def package_name() -> str:
    m = re.search(r"teslim_paketi:\s*([^;\s]+\.zip)", TEMPLATE.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit(f"no teslim_paketi in the KAPAK comment of {TEMPLATE}")
    return m.group(1)


def code_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                         cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
    names = {n for n in out.split("\0") if n and not n.startswith(EXCLUDED_DIRS) and (ROOT / n).is_file()}
    for d in EXTRA_DIRS:
        names |= {p.relative_to(ROOT).as_posix() for p in (ROOT / d).rglob("*") if p.is_file()}
    names |= {f for f in EXTRA_FILES if (ROOT / f).is_file()}
    return sorted(names)


def mail_hits(name: str, data: bytes) -> list[str]:
    """Where an address of a personal mail provider occurs; only the provider is reported, never the address."""
    hits = [f"{name}: @{m.group(1).decode().lower()}" for m in MAIL_RE.finditer(data)]
    if Path(name).suffix.lower() in CONTAINERS:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for member in z.namelist():
                hits += [f"{name}!{member}: @{m.group(1).decode().lower()}" for m in MAIL_RE.finditer(z.read(member))]
    return hits


def plan(report_dir: Path, deck_dir: Path) -> list[tuple[str, Path | bytes]]:
    """(name in zip, file or bytes) in zip order."""
    stem = package_name()[:-len(".zip")]
    entries: list[tuple[str, Path | bytes]] = [(f"1-Kod/{n}", ROOT / n) for n in code_files()]
    note = f"{lg.STAMP_KEY}: {lg.LICENSE_ID}\n{lg.NOTICE}\n".encode("utf-8")
    for d in EXTRA_DIRS:                              # same text as the sidecar license_guard writes for CSV
        entries += [(f"1-Kod/{p.relative_to(ROOT).as_posix()}.LICENSE.txt", note)
                    for p in sorted((ROOT / d).rglob("*")) if p.is_file() and not p.name.endswith(".LICENSE.txt")]
    report = report_dir / f"{stem}_Rapor.docx"
    if not report.is_file():
        raise SystemExit(f"report missing: {report}")
    entries += [(f"2-Rapor/{p.name}", p) for p in (report, report.with_suffix(".pdf")) if p.is_file()]
    decks = [p for p in (deck_dir / f"{stem}_Sunum.pptx", deck_dir / f"{stem}_Sunum.pdf") if p.is_file()]
    if not decks:
        raise SystemExit(f"deck missing: {deck_dir / (stem + '_Sunum.pptx')} or .pdf")
    entries += [(f"3-Sunum/{p.name}", p) for p in decks]
    return entries


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=Path.home() / "Desktop" / package_name())
    ap.add_argument("--report-dir", type=Path, default=ROOT.parent / f"{ROOT.name}_Rapor")
    ap.add_argument("--deck-dir", type=Path, default=ROOT.parent / f"{ROOT.name}_Sunum")
    ap.add_argument("--list", action="store_true", help="only list the entries and sizes")
    a = ap.parse_args(argv)

    entries = plan(a.report_dir, a.deck_dir)
    raw_total, by_folder, hits = 0, Counter(), []
    for name, src in entries:
        data = src if isinstance(src, bytes) else src.read_bytes()
        raw_total += len(data)
        by_folder[name.split("/")[0]] += 1
        hits += mail_hits(name, data)
        if a.list:
            print(f"{len(data):>12,}  {name}")
    print(f"{len(entries)} files ({dict(by_folder)}), {raw_total / 1e6:.1f} MB before compression")
    if hits:
        print("personal mail address found, zip not written:\n  " + "\n  ".join(hits))
        return 1
    if a.list:
        return 0

    tmp = a.out.with_name(a.out.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, src in entries:
            if isinstance(src, bytes):
                z.writestr(name, src)
            else:
                z.write(src, name)
    with zipfile.ZipFile(tmp) as z:
        bad = z.testzip()
    size = tmp.stat().st_size
    if bad or size > LIMIT_BYTES:
        tmp.unlink()
        print(f"zip not written: {'corrupt member ' + bad if bad else f'{size / 1e6:.1f} MB > 250 MB'}")
        return 1
    os.replace(tmp, a.out)
    digest = hashlib.sha256(a.out.read_bytes()).hexdigest()
    print(f"wrote {a.out} ({size / 1e6:.1f} MB, SHA-256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
