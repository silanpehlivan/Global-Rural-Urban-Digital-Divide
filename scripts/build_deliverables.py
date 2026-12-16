"""Build final deliverables: render every Markdown template from the result files, fill the instructor's report
template (Word) with the rendered report, copy 300-DPI figures and screenshots to ``deliverables/canva_assets`` and
stamp CC BY-NC-SA 4.0 on everything.

    python scripts/build_deliverables.py

The Word report is the instructor's template (``docs/templates/PROJE-RAPOR-SABLONU.docx``) filled by
``scripts/template_report.py``; Word computes its table of contents and page references on export
(``scripts/word_export.ps1`` writes the final .docx and .pdf).
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import report_claims  # noqa: E402
import template_report  # noqa: E402

from src.utils import license_guard as lg  # noqa: E402

DELIV = ROOT / "deliverables"
REPORT_MD = DELIV / "Akademik_Proje_Raporu.md"
REPORT_TEMPLATE = ROOT / "docs" / "templates" / "PROJE-RAPOR-SABLONU.docx"
REPORT_DOCX = DELIV / "BMU1417_23080410017_92_Rapor.docx"

PROPOSAL = ROOT / "docs" / "ONERI_HEILMEIER.md"     # task 1c: Heilmeier questions and numeric success criteria
PLAN = ROOT / "docs" / "PLAN_RISK_KVKK.md"          # task 1d: plan against the milestones, risks, KVKK
TDK_OUTPUTS = {REPORT_MD, DELIV / "Canva_Sunum_Plani.md", PROPOSAL, PLAN}   # rendered with TDK number typography

TEMPLATES = [  # (template, rendered output) - every number comes from the files in results/ and outputs/tables/
    (ROOT / "docs" / "templates" / "README.tmpl.md", ROOT / "README.md"),
    (ROOT / "docs" / "templates" / "PROJECT_GUIDE.tmpl.md", ROOT / "PROJECT_GUIDE.md"),
    (ROOT / "docs" / "templates" / "DATASHEET.tmpl.md", ROOT / "docs" / "DATASHEET.md"),
    (ROOT / "docs" / "templates" / "MODEL_CARD.tmpl.md", ROOT / "docs" / "MODEL_CARD.md"),
    (ROOT / "docs" / "templates" / "ONERI_HEILMEIER.tmpl.md", PROPOSAL),
    (ROOT / "docs" / "templates" / "PLAN_RISK_KVKK.tmpl.md", PLAN),
    (ROOT / "deliverables" / "templates" / "Akademik_Proje_Raporu.tmpl.md", REPORT_MD),
    (ROOT / "deliverables" / "templates" / "Canva_Sunum_Plani.tmpl.md", DELIV / "Canva_Sunum_Plani.md"),
]


def render_templates() -> dict[str, int]:
    from src.utils.report_fill import render_document

    used: dict[str, int] = {}
    for tmpl, out in TEMPLATES:
        if tmpl.exists():
            report = out == REPORT_MD     # the report numbers its figures/tables and uses IEEE citations
            n = render_document(tmpl, out, tdk=out in TDK_OUTPUTS, captions=report, ieee=report)
            used[str(out.relative_to(ROOT))] = len(n)
            print(f"rendered {out.relative_to(ROOT)} ({len(n)} values from the result files)")
    return used


def main() -> int:
    canva = DELIV / "canva_assets"
    canva.mkdir(parents=True, exist_ok=True)
    # pipeline figures + screenshots of the interactive outputs (scripts/capture_screenshots.py)
    for p in sorted((ROOT / "outputs" / "figures").glob("*.png")) + sorted((ROOT / "outputs" / "screenshots").glob("*.png")):
        shutil.copy2(p, canva / p.name)
    bad = report_claims.failures()     # directions stated in the text must still hold for the measured numbers
    if bad:
        print("report claims no longer supported by the results:\n  " + "\n  ".join(bad))
        return 1
    render_templates()
    if REPORT_MD.exists():
        info = template_report.build(REPORT_MD, REPORT_TEMPLATE, REPORT_DOCX)
        print("wrote", REPORT_DOCX.relative_to(ROOT), info)
    for md in (REPORT_MD, DELIV / "Canva_Sunum_Plani.md", ROOT / "docs" / "DATASHEET.md", ROOT / "docs" / "MODEL_CARD.md",
               PROPOSAL, PLAN):
        if md.exists():
            lg.stamp_file(md)
    n = lg.stamp_tree([canva, DELIV, ROOT / "results"])
    rep = lg.audit([canva, DELIV, ROOT / "outputs", ROOT / "results", ROOT / "docs" / "DATASHEET.md",
                    ROOT / "docs" / "MODEL_CARD.md", PROPOSAL, PLAN])
    print(f"license audit: {len(rep)} files, {int((~rep['stamped']).sum())} unstamped (stamped now: {n})")
    return 0 if rep["stamped"].all() else 1


if __name__ == "__main__":
    sys.exit(main())
