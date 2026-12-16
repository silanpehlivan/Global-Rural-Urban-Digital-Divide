"""Interactive review panel - İnternet Hızında Kırsal-Kentsel Uçurum.

    streamlit run app/dashboard.py

Reads only pipeline outputs (``results/metrics_summary.json``, ``results/data_manifest.json``,
``outputs/tables``, ``data/processed``) except the *Canlı S3* tab, which queries ``s3://ookla-open-data``
anonymously in real time. Every number shown comes from those files; nothing is typed in by hand.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RESULTS, TABLES, PROCESSED = ROOT / "results", ROOT / "outputs" / "tables", ROOT / "data" / "processed"
BLUE, ORANGE, AQUA, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#898781"
SEQ = ["#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]
SEQ_OR = ["#fde7dc", "#f7b394", "#eb6834", "#b8461b", "#7a2c0e"]
LICENSE = "Kaynak: Ookla Open Data (CC BY-NC-SA 4.0), M-Lab NDT, WorldPop, GADM, BTK · Ticari olmayan kullanım, aynı lisansla paylaşım"

st.set_page_config(page_title="Kırsal-Kentsel Dijital Uçurum", page_icon="🌍", layout="wide")


# ------------------------------------------------------------------------------------------ loaders
@st.cache_data(show_spinner=False)
def load_json(path: str) -> dict:
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


@st.cache_data(show_spinner=False)
def load_csv(name: str) -> pd.DataFrame:
    p = TABLES / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_parquet(name: str) -> pd.DataFrame:
    p = PROCESSED / name
    return pd.read_parquet(p) if p.exists() else pd.DataFrame()


MINUS = "\u2212"
NET_TR = {"fixed": "sabit", "mobile": "mobil"}   # labels only; the values stay as in the data


def fmt(v, nd: int = 2, pct: bool = False) -> str:
    """Turkish (TDK) number format, as in the report: 0,31 · 4.381.320 · %9,7 · −8,2."""
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "–"
    if pct:
        return "%" + fmt(v * 100, 1)
    s = f"{v:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if s.startswith("-"):
        s = s[1:] if not any(ch in "123456789" for ch in s) else MINUS + s[1:]   # no "−0,0"
    return s


def fmt_sig3(v: float) -> str:
    """Three significant digits without an exponent: 1778.3 -> '1.780', 17.78 -> '17,8'."""
    if not v:
        return "0"
    nd = 2 - int(np.floor(np.log10(abs(v))))
    return fmt(round(v, nd), max(nd, 0))


def fmt_sci(v, nd: int = 1) -> str:
    """2.7565e-15 -> '2,8 × 10⁻¹⁵'."""
    if v is None or not np.isfinite(v):
        return "–"
    from src.utils.report_fill import tr_sci

    return tr_sci(float(v), nd)


def plotly_layout(fig: go.Figure, height: int = 420) -> go.Figure:
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=40, b=10),   # Streamlit theme (light/dark)
                      font=dict(family="Segoe UI, sans-serif", size=12), legend=dict(orientation="h", y=-0.15),
                      separators=",.")   # axis ticks and hover numbers: decimal comma, thousands dot
    return fig


summary = load_json(str(RESULTS / "metrics_summary.json"))
manifest = load_json(str(RESULTS / "data_manifest.json"))
KF = {k["id"]: k["value"] for k in summary.get("key_findings", [])}
run = summary.get("run", {})

# ------------------------------------------------------------------------------------------ header
st.title("🌍 İnternet Hızında Kırsal-Kentsel Uçurum (Dünya ve Türkiye)")
st.caption(f"Büyük Veri ve Açık Veri Analitiği · çalıştırma: `{run.get('mode', '–')}` · commit `{run.get('git_commit', '–')}` · "
           f"çeyrekler: {', '.join(run.get('quarters_cross_section', []) or ['–'])} · {LICENSE}")
if not summary:
    st.error("results/metrics_summary.json bulunamadı. Önce `python -m src.pipeline --mode sample` çalıştırın.")
c = st.columns(5)
c[0].metric("Türkiye kır/kent hız oranı (sabit)", fmt(KF.get("rq1_tr_fixed_ratio_latest")),
            help="Nüfus ağırlıklı, Empirical Bayes ile stabilize; 1 = uçurum yok")
c[1].metric("Ookla / M-Lab NDT", f"×{fmt(KF.get('rq2_ookla_over_ndt_ratio'))}", help="Bland-Altman ortalama oranı (iller)")
c[2].metric("Testli kırsal hücre payı", fmt(KF.get("sel_observed_share_rural"), pct=True),
            f"kent {fmt(KF.get('sel_observed_share_urban'), pct=True)}", delta_color="off", delta_arrow="off")
c[3].metric("Hiç ölçülmeyen nüfus", f"{fmt((KF.get('blindspot_population') or 0) / 1e6, 1)} milyon",
            f"{fmt(KF.get('blindspot_pop_share'), pct=True)} nüfus", delta_color="off", delta_arrow="off")
_p = KF.get("panel_tr_fixed_trend_p")
c[4].metric("Oran eğilimi (sabit, %/yıl)", fmt(KF.get("panel_tr_fixed_ratio_trend_pct_yr"), 1),
            "p < 0,001" if isinstance(_p, (int, float)) and _p < 0.001 else f"p = {fmt(_p, 3)}", delta_color="off",
            delta_arrow="off")

tabs = st.tabs(["🛰️ Canlı S3 ve Soyağacı", "🌍 Küresel ve Yöntem Farkı", "⚖️ Seçim Yanlılığı Laboratuvarı",
                "🗺️ Türkiye Köprüsü (81 il)", "🧠 Modeller ve XAI"])   # flag emoji renders as "TR" on Windows

# ------------------------------------------------------------------------------------------ 1 live
with tabs[0]:
    st.subheader("s3://ookla-open-data: anonim, kimlik bilgisiz canlı bağlantı")
    bbox = manifest.get("run", {}).get("bbox") or [25.5, 35.7, 45.0, 42.3]
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔎 En güncel çeyreği şimdi sorgula", key="live_status"):
            from src.etl.live_s3 import live_status

            try:
                with st.spinner("Kova listeleniyor, nesne üst verisi alınıyor…"):
                    stt = live_status(bbox)
                st.session_state["live_status_result"] = stt
            except Exception as err:  # noqa: BLE001 - shown to the reviewer
                st.error(f"Canlı bağlantı kurulamadı: {err}")
        stt = st.session_state.get("live_status_result")
        if stt:
            st.success(f"En güncel çeyrek: **{stt['latest_quarter']}** · kovada {stt['n_quarters_fixed']} sabit çeyrek · "
                       f"{fmt(stt['seconds'], 1)} sn · {stt['checked_at_utc']}")
            st.dataframe(pd.DataFrame(stt["objects"]).T[["s3_uri", "size", "etag", "last_modified"]], use_container_width=True)
    with col2:
        nt = st.radio("Ağ türü", ["fixed", "mobile"], horizontal=True, key="live_nt", format_func=NET_TR.get)
        if st.button("⚡ Türkiye kutusunu canlı çek (predicate push-down)", key="live_fetch"):
            from src.etl.live_s3 import LiveOoklaClient, latest_quarter
            from src.etl.provenance import DataManifest

            try:
                with st.spinner("Yalnızca kutu içindeki satırlar S3'ten okunuyor (~10–20 sn)…"):
                    q = latest_quarter()
                    man = DataManifest.open(RESULTS / "data_manifest.json")
                    raw = LiveOoklaClient(ROOT / "data" / "raw" / "ookla").fetch_bbox(nt, q, bbox, man, force=True)
                    man.save()
                    load_json.clear()
                st.session_state["live_fetch_result"] = (nt, q, raw)
            except Exception as err:  # noqa: BLE001
                st.error(f"Canlı çekim başarısız: {err}")
        lf = st.session_state.get("live_fetch_result")
        if lf:
            nt_, q_, raw = lf
            mb = raw["avg_d_kbps"] / 1000
            st.success(f"{NET_TR.get(nt_, nt_)} {q_}: **{fmt(len(raw), 0)}** karo, {fmt(int(raw['tests'].sum()), 0)} test · medyan "
                       f"{fmt(mb.median(), 1)} Mbps · manifest güncellendi")
            st.plotly_chart(plotly_layout(px.histogram(np.log10(mb[mb > 0]), nbins=60,
                                                       labels={"value": "log10 Mbps"}, color_discrete_sequence=[BLUE]), 260),
                            use_container_width=True)
    st.markdown("#### Veri soyağacı: `results/data_manifest.json`")
    man = load_json(str(RESULTS / "data_manifest.json"))
    if man:
        s_ = man.get("summary", {})
        st.caption(f"Oluşturulma: {man.get('generated_at_utc')} · {s_.get('n_datasets')} veri seti · "
                   f"{s_.get('n_live_fetches')} canlı çekim · ham satır {fmt(s_.get('total_rows_raw', 0), 0)} · "
                   f"temiz satır {fmt(s_.get('total_rows_clean', 0), 0)}")
        mdf = pd.DataFrame(man["datasets"])
        show = ["dataset_id", "uri", "fetched_at_utc", "fingerprint_type", "fingerprint", "rows_raw", "rows_clean",
                "cleaned_share", "live", "license"]
        kind = st.multiselect("Kaynak", sorted({d.split("/")[0] for d in mdf["dataset_id"]}),
                              default=sorted({d.split("/")[0] for d in mdf["dataset_id"]}))
        st.dataframe(mdf[mdf["dataset_id"].str.split("/").str[0].isin(kind)][show], use_container_width=True, height=360)
        st.caption("Doğrulama: `aws s3api head-object --no-sign-request --bucket ookla-open-data --key <key>` aynı ETag'i "
                   "döndürür; dosyalar için `certutil -hashfile <dosya> SHA256`.")
    ma = summary.get("mlab_access", {})
    if ma:
        mode = {"statistics_api_fallback": "anahtarsız Statistics API, BigQuery yerine yedek yol",
                "bigquery": "BigQuery"}.get(ma.get("mode"), ma.get("mode"))
        reason = str(ma.get("reason", "")).replace("no GCP credentials", "GCP kimlik bilgisi bulunamadı")
        st.info(f"M-Lab erişim modu: **{mode}** ({reason})")

# ------------------------------------------------------------------------------------------ 2 global + method
with tabs[1]:
    rq1 = load_csv("rq1_country_rural_urban_gap.csv")
    panel = load_csv("panel_country_rural_urban_ratio.csv")
    st.subheader("AS-1 · Ülkelere göre nüfus ağırlıklı kırsal-kentsel uçurum")
    if len(rq1):
        f1, f2 = st.columns(2)
        nt = f1.selectbox("Ağ türü", ["fixed", "mobile"], key="g_nt", format_func=NET_TR.get)
        qs = sorted(rq1["year_quarter"].unique())
        q = f2.selectbox("Çeyrek", qs, index=len(qs) - 1, key="g_q")
        d = rq1[(rq1["net_type"] == nt) & (rq1["year_quarter"] == q)].sort_values("oran")
        fig = go.Figure()
        for _, r in d.iterrows():
            fig.add_trace(go.Scatter(x=[r["kirsal_mbps"], r["kentsel_mbps"]], y=[r["country_name"]] * 2, mode="lines",
                                     line=dict(color="#c3c2b7", width=3), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=d["kirsal_mbps"], y=d["country_name"], mode="markers", name="Kırsal",
                                 marker=dict(color=ORANGE, size=12, line=dict(color="white", width=1.5)),
                                 customdata=d[["oran", "oran_ci_low", "oran_ci_high"]],
                                 hovertemplate="%{y}<br>Kırsal %{x:.1f} Mbps<br>oran %{customdata[0]:.2f} "
                                               "[%{customdata[1]:.2f}–%{customdata[2]:.2f}]<extra></extra>"))
        fig.add_trace(go.Scatter(x=d["kentsel_mbps"], y=d["country_name"], mode="markers", name="Kentsel",
                                 marker=dict(color=BLUE, size=12, line=dict(color="white", width=1.5)),
                                 hovertemplate="%{y}<br>Kentsel %{x:.1f} Mbps<extra></extra>"))
        fig.update_xaxes(type="log", title="İndirme, Mbps (nüfus ağırlıklı, EB; log)")
        st.plotly_chart(plotly_layout(fig, 360), use_container_width=True)
        st.dataframe(d[["country_name", "kirsal_mbps", "kentsel_mbps", "oran", "oran_ci_low", "oran_ci_high",
                        "naif_test_agirlikli_oran", "n_tiles", "tests"]].round(3), use_container_width=True)
    if len(panel):
        st.subheader("Boylamsal katman · 2019Q1 → bugün kır/kent oranı")
        nt2 = st.radio("Ağ türü (panel)", ["fixed", "mobile"], horizontal=True, key="p_nt", format_func=NET_TR.get)
        cc = st.multiselect("Ülkeler", sorted(panel["country_code"].unique()), default=sorted(panel["country_code"].unique()))
        dp = panel[(panel["net_type"] == nt2) & panel["country_code"].isin(cc)].copy()
        from src.spatial.convergence import quarter_time
        dp["t"] = dp["year_quarter"].map(quarter_time)
        fig = px.line(dp.sort_values("t"), x="t", y="oran", color="country_code",
                      color_discrete_sequence=[BLUE, ORANGE, AQUA, "#eda100", "#e87ba4", "#008300"],
                      labels={"t": "Yıl", "oran": "Kırsal / kentsel oran"}, hover_data=["year_quarter", "oran_ci_low", "oran_ci_high"])
        fig.add_hline(y=1, line_dash="dash", line_color=MUTED)
        st.plotly_chart(plotly_layout(fig, 380), use_container_width=True)
        conv = load_csv("panel_convergence_tests.csv")
        if len(conv):
            st.dataframe(conv[["country_code", "net_type", "first_quarter", "last_quarter", "ratio_first", "ratio_last",
                               "ratio_trend_pct_per_year", "trend_p", "rural_cagr_pct", "urban_cagr_pct", "verdict"]].round(3),
                         use_container_width=True)
    st.subheader("AS-2 · Ookla ve M-Lab NDT aynı sonucu veriyor mu?")
    jp = load_csv("rq2_ookla_vs_ndt_provinces_fixed.csv")
    ba = summary.get("rq2", {}).get("fixed", {}).get("bland_altman_province", {})
    if len(jp) and ba:
        a, b = np.log(jp["median_mbps_ookla"]), np.log(jp["median_mbps_ndt"])
        dd = pd.DataFrame({"mean": np.exp((a + b) / 2), "ratio": np.exp(a - b), "il": jp["region_code"]})
        fig = px.scatter(dd, x="mean", y="ratio", hover_name="il", log_x=True, log_y=True, color_discrete_sequence=[BLUE],
                         labels={"mean": "İki yöntemin geometrik ortalaması (Mbps)", "ratio": "Ookla / NDT"})
        for v, ls in ((ba["bias"], "solid"), (ba["loa_low"], "dash"), (ba["loa_high"], "dash")):
            fig.add_hline(y=float(np.exp(v)), line_dash=ls, line_color=MUTED)
        col1, col2 = st.columns([3, 2])
        col1.plotly_chart(plotly_layout(fig, 380), use_container_width=True)
        hist_o = jp[[f"hist_{i}_ookla" for i in range(8)]].sum().to_numpy()
        hist_n = jp[[f"hist_{i}_ndt" for i in range(8)]].sum().to_numpy()
        from src.etl.mlab_bq_extractor import HIST_EDGES
        labels = [f"{fmt_sig3(HIST_EDGES[i])}–{fmt_sig3(HIST_EDGES[i + 1])}" for i in range(8)]
        hd = pd.DataFrame({"aralık": labels * 2, "pay": np.r_[hist_o / hist_o.sum(), hist_n / hist_n.sum()] * 100,
                           "yöntem": ["Ookla"] * 8 + ["M-Lab NDT"] * 8})
        col2.plotly_chart(plotly_layout(px.bar(hd, x="aralık", y="pay", color="yöntem", barmode="group",
                                               color_discrete_map={"Ookla": BLUE, "M-Lab NDT": AQUA},
                                               labels={"pay": "Test payı (%)", "aralık": "Mbps"}), 380),
                          use_container_width=True)
        eco = summary.get("rq2", {}).get("rural_urban_ratio_by_method", {})
        st.markdown(f"Bland-Altman: ortalama oran **×{fmt(np.exp(ba['bias']))}** (%95 GA ×{fmt(np.exp(ba['bias_ci_low']))}"
                    f"–×{fmt(np.exp(ba['bias_ci_high']))}), uyum sınırları ×{fmt(np.exp(ba['loa_low']))}–×{fmt(np.exp(ba['loa_high']))}, "
                    f"n = {ba['n']} il. Kır/kent oranı yönteme göre: Ookla **{fmt(eco.get('ookla_ecological', {}).get('ratio_rural_urban'))}**, "
                    f"NDT **{fmt(eco.get('ndt_ecological', {}).get('ratio_rural_urban'))}** "
                    f"(GA {fmt(eco.get('ndt_ecological', {}).get('ratio_ci_low'))}–{fmt(eco.get('ndt_ecological', {}).get('ratio_ci_high'))}).")

# ------------------------------------------------------------------------------------------ 3 selection lab
with tabs[2]:
    st.subheader("“Kırsalda internet yavaş”: seçim yanlılığı laboratuvarı")
    sel = summary.get("selection_bias", {})
    if sel:
        scope = st.selectbox("Kapsam", list(sel.keys()))
        s_ = sel[scope]
        tb = pd.DataFrame(s_["table"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=tb["oran_kirsal_kentsel"], y=tb["yontem"], mode="markers",
                                 marker=dict(size=13, color=[MUTED] + [BLUE] * (len(tb) - 1), line=dict(color="white", width=1.5)),
                                 error_x=dict(type="data", symmetric=False, array=tb["oran_ci_high"] - tb["oran_kirsal_kentsel"],
                                              arrayminus=tb["oran_kirsal_kentsel"] - tb["oran_ci_low"], color="#c3c2b7", thickness=2),
                                 hovertemplate="%{y}<br>oran %{x:.3f}<extra></extra>"))
        fig.add_vline(x=1, line_dash="dash", line_color=MUTED)
        fig.update_xaxes(title="Kırsal / kentsel hız oranı (1 = uçurum yok)")
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(plotly_layout(fig, 330), use_container_width=True)
        st.dataframe(tb.drop(columns=["kapsam"], errors="ignore").round(3), use_container_width=True)
        h, fr = s_.get("heckman", {}), s_.get("frustration", {})
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Heckman ρ", fmt(h.get("rho"), 3), f"p = {fmt(h.get('lambda_p_bootstrap'), 3)}", delta_color="off",
                  delta_arrow="off")
        m2.metric("Propensity AUC", fmt(s_.get("propensity_auc"), 3))
        m3.metric("AIPW çapraz-uydurma R²", fmt(s_.get("aipw", {}).get("outcome_r2_oof"), 3))
        m4.metric("Hayal kırıklığı β", fmt(fr.get("beta_speed_resid"), 3), f"p = {fmt_sci(fr.get('p_value'))}",
                  delta_color="off", delta_arrow="off")
        st.markdown("#### Duyarlılık analizi: gözlenmeyen karıştırıcılar ne kadar güçlü olmalı?")
        preds = load_parquet("selection_cell_predictions_tr.parquet")
        if len(preds) and "aipw_m" in preds and scope.startswith("TR"):
            dl = st.slider("δ: testsiz kırsal hücrelerin, benzer testli hücrelere göre log-hız farkı", -1.0, 3.0, 0.0, 0.1)
            obs = preds["observed"].to_numpy() == 1
            urban = preds["urban"].to_numpy()
            full = np.where(obs, preds["log_speed"].to_numpy(), preds["aipw_m"].to_numpy() + np.where(urban == 0, dl, 0))
            w = preds["population"].to_numpy()
            r = np.exp(np.sum(full[urban == 0] * w[urban == 0]) / w[urban == 0].sum())
            u = np.exp(np.sum(full[urban == 1] * w[urban == 1]) / w[urban == 1].sum())
            k1, k2, k3 = st.columns(3)
            k1.metric("Varsayılan çarpan e^δ", f"×{fmt(np.exp(dl))}")
            k2.metric("Kırsal / kentsel oran (tüm nüfus)", fmt(r / u, 3))
            tip = s_.get("sensitivity", {}).get("tipping_multiplier")
            k3.metric("Uçurumun kapandığı çarpan", f"×{fmt(tip, 1)}" if tip else "ızgarada kapanmıyor")
            dtab = load_csv(f"sensitivity_delta_TR_{scope.split()[-1]}.csv")
            if len(dtab):
                fig = px.line(dtab, x="carpan_exp_delta", y="ratio", log_x=True, color_discrete_sequence=[ORANGE],
                              labels={"carpan_exp_delta": "e^δ", "ratio": "Kır/kent oranı"})
                fig.add_hline(y=1, line_dash="dash", line_color=MUTED)
                fig.add_trace(go.Scatter(x=[np.exp(dl)], y=[r / u], mode="markers", marker=dict(size=12, color=BLUE),
                                         name="seçili δ"))
                st.plotly_chart(plotly_layout(fig, 300), use_container_width=True)
        rtab = load_csv(f"sensitivity_rho_{scope.split()[0]}_{scope.split()[-1]}.csv")
        if len(rtab):
            fig = px.line(rtab, x="rho", y="ratio", color_discrete_sequence=[BLUE],
                          labels={"rho": "Varsayılan ρ", "ratio": "Kır/kent oranı"})
            fig.add_hline(y=1, line_dash="dash", line_color=MUTED)
            st.plotly_chart(plotly_layout(fig, 280), use_container_width=True)

# ------------------------------------------------------------------------------------------ 4 Türkiye
with tabs[3]:
    st.subheader("81 il · TR-DDI, BTK tutarlılığı ve LISA darboğazları")
    gj = ROOT / "outputs" / "maps" / "turkey_provinces_tr_ddi.geojson"
    tr = load_csv("turkey_province_master_tr_ddi.csv")
    if gj.exists() and len(tr):
        geo = json.loads(gj.read_text(encoding="utf-8"))
        for f in geo["features"]:
            f["id"] = int(f["properties"]["il_kodu"])
        var = st.selectbox("Harita değişkeni", ["tr_ddi", "fixed_pop_w_mbps", "fixed_kir_kent_orani", "kor_nokta_nufus_payi",
                                                "sabit_genisbant_100", "fiber_payi", "lisa"],
                           format_func=lambda v: {"tr_ddi": "TR-DDI (0–100)", "fixed_pop_w_mbps": "Sabit hız (Mbps)",
                                                  "fixed_kir_kent_orani": "Kır/kent oranı", "kor_nokta_nufus_payi": "Kör nokta nüfus payı",
                                                  "sabit_genisbant_100": "BTK sabit GB / 100 kişi", "fiber_payi": "BTK fiber payı",
                                                  "lisa": "LISA kümesi"}[v])
        if var == "lisa":
            fig = px.choropleth(tr, geojson=geo, locations="il_kodu", color="lisa", hover_name="il_adi",
                                color_discrete_map={"HH": "#e34948", "LL": BLUE, "HL": "#f2a3a2", "LH": "#9ec5f4", "Anlamsız": "#e1e0d9"})
        else:
            scale = SEQ_OR if var in ("tr_ddi", "kor_nokta_nufus_payi") else SEQ
            fig = px.choropleth(tr, geojson=geo, locations="il_kodu", color=var, hover_name="il_adi", color_continuous_scale=scale,
                                hover_data={"tr_ddi": ":.1f", "fixed_pop_w_mbps": ":.1f", "fixed_kir_kent_orani": ":.2f",
                                            "sabit_genisbant_100": ":.1f", "fiber_payi": ":.2f", "il_kodu": False})
        fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(plotly_layout(fig, 460), use_container_width=True)
        col1, col2 = st.columns([3, 2])
        tr["durum"] = np.where(tr["son_km_darbogazi"], "Son km darboğazı adayı", "İl")
        fig = px.scatter(tr, x="btk_altyapi_endeksi", y="tr_ddi", color="durum", hover_name="il_adi", trendline="ols",
                         trendline_scope="overall", color_discrete_map={"İl": BLUE, "Son km darboğazı adayı": ORANGE},
                         labels={"btk_altyapi_endeksi": "BTK altyapı endeksi (z)", "tr_ddi": "TR-DDI"})
        col1.plotly_chart(plotly_layout(fig, 420), use_container_width=True)
        corr = load_csv("turkey_btk_consistency_correlations.csv")
        col2.markdown("**BTK göstergeleri ile TR-DDI (Spearman / Pearson)**")
        col2.dataframe(corr.round(4), use_container_width=True)
        T = summary.get("turkey", {})
        mo = T.get("moran_tr_ddi", {})
        col2.markdown(f"Global Moran's I = **{fmt(mo.get('I'), 3)}** (p = {fmt(mo.get('p_sim'), 4)}; 9.999 permütasyon)")
        col2.markdown("**Son kilometre darboğazı adayları:** " + ", ".join(T.get("last_mile_provinces", [])))
        st.dataframe(tr[["il_adi", "tr_ddi", "tr_ddi_rank", "fixed_pop_w_mbps", "fixed_kir_kent_orani", "kor_nokta_nufus_payi",
                         "sabit_genisbant_100", "fiber_payi", "btk_altyapi_endeksi", "lisa", "son_km_darbogazi"]]
                     .sort_values("tr_ddi", ascending=False).round(3), use_container_width=True, height=360)
    else:
        st.info("İl sınırları GADM verisinden türetilir ve GADM lisansı yeniden dağıtıma izin vermez; bu yüzden "
                "`outputs/maps/turkey_provinces_tr_ddi.geojson` depoda yoktur. `make run-sample` bu dosyayı üretince "
                "sekme açılır.")

# ------------------------------------------------------------------------------------------ 5 models & XAI
with tabs[4]:
    st.subheader("Kör nokta modelleri, açıklanabilirlik ve model kartı")
    ml, cnn, x = summary.get("mllib", {}), summary.get("cnn", {}), summary.get("xai", {})
    rows = []
    if ml:
        rows += [{"model": "Ortalama (taban)", **ml.get("baseline_mean", {})},
                 {"model": "MLlib GBT (uzamsal ayrık)", **ml.get("GBTRegressor", {}).get("metrics", {})},
                 {"model": "MLlib RF (uzamsal ayrık)", **ml.get("RandomForestRegressor", {}).get("metrics", {})}]
    if cnn:
        rows += [{"model": "CNN (uzamsal blok CV)", **cnn.get("spatial_cv", {}).get("overall", {})},
                 {"model": "CNN (rastgele CV, sızıntılı)", **cnn.get("random_cv", {}).get("overall", {})}]
    if rows:
        st.dataframe(pd.DataFrame(rows).round(3), use_container_width=True)
    col1, col2 = st.columns(2)
    if x.get("shap_GBT"):
        s = pd.Series(x["shap_GBT"]["mean_abs"]).head(10)[::-1]
        col1.plotly_chart(plotly_layout(px.bar(s, orientation="h", color_discrete_sequence=[BLUE],
                                               labels={"value": "ortalama |SHAP| (log hız)", "index": ""}), 380),
                          use_container_width=True)
        col1.caption(f"TreeSHAP toplanabilirlik hatası: {fmt_sci(x['shap_GBT']['additivity_max_abs_err'], 2)}")
    if x.get("cnn"):
        a = pd.DataFrame(x["cnn"]["channel_attribution"])
        col2.plotly_chart(plotly_layout(px.bar(a[["Kırsal", "Kentsel"]] * 100, barmode="group",
                                               color_discrete_map={"Kırsal": ORANGE, "Kentsel": BLUE},
                                               labels={"value": "atıf payı (%)", "index": "kanal"}), 380),
                          use_container_width=True)
        col2.caption(f"Grad-CAM merkez odağı: kırsal {fmt(x['cnn']['gradcam_centre_focus_rural'], pct=True)}, "
                     f"kentsel {fmt(x['cnn']['gradcam_centre_focus_urban'], pct=True)}")
    for name in ("model_card_error_slices_CNN.csv", "model_card_error_slices_GBTRegressor.csv"):
        es = load_csv(name)
        if len(es):
            st.markdown(f"**Model kartı hata dilimleri: {name.split('_')[-1].replace('.csv', '')}**")
            st.dataframe(es.round(3), use_container_width=True)
    for fig_name in ("19_cnn_saliency_gradcam.png", "22_yakinsama_sigma_beta.png"):
        p = ROOT / "outputs" / "figures" / fig_name
        if p.exists():
            st.image(str(p), use_container_width=True)

st.divider()
st.caption(LICENSE + " · Tüm sayılar results/metrics_summary.json dosyasından okunur.")
