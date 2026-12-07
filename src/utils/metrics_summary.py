"""``results/metrics_summary.json`` - the single source of truth for every number quoted in the report,
the Canva deck, the README and the Streamlit dashboard.

It is *built* from the pipeline's own metrics dictionary (no number is typed by hand); every block points to
the table or file it came from. ``key_findings`` is a flat list of (id, value, unit, source) records that the
report generator and the dashboard read verbatim.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from src.utils.config import PROJECT_ROOT


def _git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=PROJECT_ROOT, capture_output=True,
                              text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _exp(v: Any) -> Any:
    import math

    return math.exp(v) if isinstance(v, (int, float)) else None


def _find(rows: list[dict], **kw: Any) -> dict:
    for r in rows:
        if all(r.get(k) == v for k, v in kw.items()):
            return r
    return {}


def build_summary(m: dict[str, Any], manifest_path: Path, mode: str, quarters: list[str], join_q: str) -> dict:
    latest = quarters[-1]
    rq1 = m.get("rq1", {}).get("tr", [])
    tr_fixed = _find(rq1, net_type="fixed", year_quarter=latest)
    tr_fixed_join = _find(rq1, net_type="fixed", year_quarter=join_q)
    sel = m.get("selection_bias", {})
    sel_tr = sel.get(f"TR {latest}", {})
    sel_tr_j = sel.get(f"TR {join_q}", {})
    rq2 = m.get("rq2", {})
    ba = rq2.get("fixed", {}).get("bland_altman_province", {})
    eco = rq2.get("rural_urban_ratio_by_method", {})
    cnn = m.get("cnn", {})
    tur = m.get("turkey", {})
    panel = m.get("panel", {})
    conv_tr_f = _find(panel.get("convergence", []), country_code="TR", net_type="fixed")
    conv_tr_m = _find(panel.get("convergence", []), country_code="TR", net_type="mobile")
    xai = m.get("xai", {})

    def table_row(rows: list[dict], start: str) -> dict:
        return next((r for r in rows if r.get("yontem", "").startswith(start)), {})

    t = sel_tr.get("table", [])
    findings = [
        ("rq1_tr_fixed_ratio_latest", tr_fixed.get("oran"), "rural/urban", "outputs/tables/rq1_country_rural_urban_gap.csv"),
        ("rq1_tr_fixed_ratio_ci_low", tr_fixed.get("oran_ci_low"), "rural/urban", "rq1 table"),
        ("rq1_tr_fixed_ratio_ci_high", tr_fixed.get("oran_ci_high"), "rural/urban", "rq1 table"),
        ("rq1_tr_fixed_rural_mbps_latest", tr_fixed.get("kirsal_mbps"), "Mbps", "rq1 table"),
        ("rq1_tr_fixed_urban_mbps_latest", tr_fixed.get("kentsel_mbps"), "Mbps", "rq1 table"),
        ("rq1_tr_fixed_ratio_join_quarter", tr_fixed_join.get("oran"), "rural/urban", "rq1 table"),
        ("rq2_ookla_over_ndt_ratio", ba.get("ratio"), "x", "outputs/tables/rq2_ookla_vs_ndt_provinces_fixed.csv"),
        ("rq2_n_provinces", ba.get("n"), "provinces", "rq2 table"),
        ("rq2_ba_ci_low", _exp(ba.get("bias_ci_low")), "x", "rq2"),
        ("rq2_ba_ci_high", _exp(ba.get("bias_ci_high")), "x", "rq2"),
        ("rq2_loa_low", _exp(ba.get("loa_low")), "x", "rq2"),
        ("rq2_loa_high", _exp(ba.get("loa_high")), "x", "rq2"),
        ("rq2_prop_bias_p", ba.get("prop_p"), "p", "rq2"),
        ("rq2_ks_d_tr", rq2.get("fixed", {}).get("ks_tr_pooled", {}).get("ks_d"), "D", "rq2"),
        ("rq2_w1_tr", rq2.get("fixed", {}).get("wasserstein_tr_pooled_log10"), "decades", "rq2"),
        ("rq2_ndt_ratio_ci_low", eco.get("ndt_ecological", {}).get("ratio_ci_low"), "rural/urban", "rq2"),
        ("rq2_ndt_ratio_ci_high", eco.get("ndt_ecological", {}).get("ratio_ci_high"), "rural/urban", "rq2"),
        ("rq2_ookla_ratio_ci_low", eco.get("ookla_ecological", {}).get("ratio_ci_low"), "rural/urban", "rq2"),
        ("rq2_ookla_ratio_ci_high", eco.get("ookla_ecological", {}).get("ratio_ci_high"), "rural/urban", "rq2"),
        ("rq2_ratio_ookla_ecological", eco.get("ookla_ecological", {}).get("ratio_rural_urban"), "rural/urban", "rq2"),
        ("rq2_ratio_ndt_ecological", eco.get("ndt_ecological", {}).get("ratio_rural_urban"), "rural/urban", "rq2"),
        ("sel_observed_share_rural", sel_tr.get("observed_share_rural"), "share", "selection"),
        ("sel_observed_share_urban", sel_tr.get("observed_share_urban"), "share", "selection"),
        ("sel_naive_ratio", table_row(t, "Naif").get("oran_kirsal_kentsel"), "rural/urban", "selection table"),
        ("sel_ipw_ratio", table_row(t, "IPW").get("oran_kirsal_kentsel"), "rural/urban", "selection table"),
        ("sel_aipw_ratio", table_row(t, "AIPW").get("oran_kirsal_kentsel"), "rural/urban", "selection table"),
        ("sel_heckman_ratio", table_row(t, "Heckman").get("oran_kirsal_kentsel"), "rural/urban", "selection table"),
        ("sel_heckman_rho", sel_tr.get("heckman", {}).get("rho"), "rho", "selection"),
        ("sel_heckman_p", sel_tr.get("heckman", {}).get("lambda_p_bootstrap"), "p", "selection"),
        ("sel_heckman_rho_join_quarter", sel_tr_j.get("heckman", {}).get("rho"), "rho", "selection"),
        ("sel_heckman_p_join_quarter", sel_tr_j.get("heckman", {}).get("lambda_p_bootstrap"), "p", "selection"),
        ("sens_tipping_multiplier", sel_tr.get("sensitivity", {}).get("tipping_multiplier"), "x", "sensitivity_delta"),
        ("frustration_beta", sel_tr.get("frustration", {}).get("beta_speed_resid"), "beta", "selection"),
        ("cnn_spatial_r2", cnn.get("spatial_cv", {}).get("overall", {}).get("r2_log"), "R2", "cnn"),
        ("cnn_random_r2", cnn.get("random_cv", {}).get("overall", {}).get("r2_log"), "R2", "cnn"),
        ("blindspot_population", cnn.get("blindspot_summary", {}).get("zero_test_population"), "people", "cnn"),
        ("blindspot_pop_share", cnn.get("blindspot_summary", {}).get("zero_test_pop_share"), "share", "cnn"),
        ("panel_tr_fixed_ratio_trend_pct_yr", conv_tr_f.get("ratio_trend_pct_per_year"), "%/yr", "panel_convergence_tests.csv"),
        ("panel_tr_fixed_trend_p", conv_tr_f.get("trend_p"), "p", "panel"),
        ("panel_tr_mobile_ratio_trend_pct_yr", conv_tr_m.get("ratio_trend_pct_per_year"), "%/yr", "panel"),
        ("panel_tr_fixed_rural_cagr_pct", conv_tr_f.get("rural_cagr_pct"), "%/yr", "panel"),
        ("panel_tr_fixed_urban_cagr_pct", conv_tr_f.get("urban_cagr_pct"), "%/yr", "panel"),
        ("tr_ddi_moran_I", tur.get("moran_tr_ddi", {}).get("I"), "I", "turkey"),
        ("tr_ddi_moran_p", tur.get("moran_tr_ddi", {}).get("p_sim"), "p", "turkey"),
    ]
    data = {}
    if manifest_path.exists():
        import json

        man = json.loads(manifest_path.read_text(encoding="utf-8"))
        data = {"manifest": str(manifest_path.relative_to(PROJECT_ROOT)).replace("\\", "/"), **man.get("summary", {}),
                "ookla_objects": [d["uri"] for d in man["datasets"] if d["dataset_id"].startswith("ookla/")][:5],
                "mlab_access": m.get("mlab_access", {}).get("mode")}
    return {
        "run": {"mode": mode, "git_commit": _git_commit(), "quarters_cross_section": quarters, "join_quarter": join_q,
                "panel_quarters": panel.get("quarters"), "timings_s": m.get("timings_s", {})},
        "data": data,
        "key_findings": [{"id": i, "value": v, "unit": u, "source": s} for i, v, u, s in findings],
        "country_names": m.get("country_names", {}),
        "rq1": m.get("rq1", {}),
        "rq2": rq2,
        "mlab_access": m.get("mlab_access", {}),
        "selection_bias": sel,
        "panel": panel,
        "mllib": {k: v for k, v in m.get("mllib", {}).items() if not k.startswith("_")},
        "cnn": cnn,
        "xai": xai,
        "turkey": tur,
        "ookla": m.get("ookla", {}),
        "aggregation": m.get("aggregation", {}),
        "covariate_sources": m.get("covariate_sources", {}),
        "license_audit": m.get("license_audit", {}),
    }
