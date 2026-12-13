"""Türkiye figures: TR-DDI choropleth, LISA clusters, DDI vs BTK infrastructure, blind-spot map, Plotly dashboard."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.colors import LogNorm, Normalize
from matplotlib.patches import Patch

from src.utils.license_guard import FOOTER_SHORT, stamp_file
from src.visualization.global_maps import _hex_collection
from src.visualization.style import (AXIS, BLUE, INK, INK_2, LISA_COLORS, MUTED, ORANGE, SEQ_BLUE, SEQ_ORANGE, map_axes,
                                     plt, save_figure)


def ddi_choropleth(gdf, out: Path, col: str = "tr_ddi", title: str = "İl bazında Dijital Uçurum Endeksi (TR-DDI, 0–100)",
                   label_top: int = 8) -> list[Path]:
    fig, ax = plt.subplots(figsize=(11, 4.4))
    gdf.plot(column=col, cmap=SEQ_ORANGE, linewidth=0.4, edgecolor="white", ax=ax, legend=True,
             legend_kwds={"shrink": 0.6, "label": "TR-DDI (yüksek = derin uçurum)"})
    top = gdf.nlargest(label_top, col)
    for _, r in top.iterrows():
        p = r.geometry.representative_point()
        ax.annotate(r["il_adi"], (p.x, p.y), ha="center", fontsize=7, color=INK)
    map_axes(ax)
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def lisa_map(gdf, out: Path, title: str) -> list[Path]:
    fig, ax = plt.subplots(figsize=(11, 4.6))
    colors = gdf["lisa"].map(LISA_COLORS).fillna(LISA_COLORS["Anlamsız"])
    gdf.plot(color=colors, linewidth=0.4, edgecolor="white", ax=ax)
    names = {"HH": "Yüksek–Yüksek (uçurum kümesi)", "LL": "Düşük–Düşük", "HL": "Yüksek–Düşük", "LH": "Düşük–Yüksek",
             "Anlamsız": "Anlamlı değil (p ≥ 0,05)"}
    handles = [Patch(color=LISA_COLORS[k], label=f"{v} ({int((gdf['lisa'] == k).sum())})") for k, v in names.items()]
    ax.legend(handles=handles, loc="lower left", fontsize=7.5)
    for _, r in gdf[gdf["lisa"].isin(["HH", "LL"])].iterrows():
        p = r.geometry.representative_point()
        ax.annotate(r["il_adi"], (p.x, p.y), ha="center", fontsize=6.5, color=INK)
    map_axes(ax)
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def ddi_vs_btk_scatter(df: pd.DataFrame, out: Path, rho: float, p: float) -> list[Path]:
    fig, ax = plt.subplots(figsize=(7.5, 5))
    flag = df["son_km_darbogazi"].fillna(False).astype(bool)
    ax.scatter(df.loc[~flag, "btk_altyapi_endeksi"], df.loc[~flag, "tr_ddi"], s=36, color=BLUE, edgecolors="white",
               linewidths=1, label="İl", zorder=3)
    ax.scatter(df.loc[flag, "btk_altyapi_endeksi"], df.loc[flag, "tr_ddi"], s=60, color=ORANGE, edgecolors="white",
               linewidths=1.5, label="Son km darboğazı adayı", zorder=4)
    for _, r in df[flag | (df["tr_ddi"] >= df["tr_ddi"].quantile(0.95)) | (df["btk_altyapi_endeksi"] >= df["btk_altyapi_endeksi"].quantile(0.97))].iterrows():
        ax.annotate(r["il_adi"], (r["btk_altyapi_endeksi"], r["tr_ddi"]), xytext=(4, 3), textcoords="offset points",
                    fontsize=7, color=INK_2)
    m, b = np.polyfit(df["btk_altyapi_endeksi"], df["tr_ddi"], 1)
    xs = np.linspace(df["btk_altyapi_endeksi"].min(), df["btk_altyapi_endeksi"].max(), 50)
    ax.plot(xs, m * xs + b, color=MUTED, linewidth=1.2, linestyle="--")
    ax.set_xlabel("BTK altyapı endeksi (z: sabit genişbant/100 kişi, fiber payı, fiber km/10 bin kişi)")
    ax.set_ylabel("TR-DDI (ölçülen uçurum)")
    ax.legend(loc="upper right")
    ax.set_title(f"Resmî altyapı ile ölçülen uçurum: Spearman ρ = {rho:.2f} (p = {p:.3f})")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def blindspot_map(pred: pd.DataFrame, observed: pd.DataFrame, provinces, out: Path) -> list[Path]:
    """Observed fixed speed (blue) and CNN-predicted speed for zero-test cells (orange), res-8 hexagons."""
    fig, axes = plt.subplots(2, 1, figsize=(11, 8.4))
    norm = LogNorm(3, 200)
    for ax, d, col, cmap, title in ((axes[0], observed, "fixed_mbps", SEQ_BLUE, "Ölçülen (Ookla testli hücreler)"),
                                    (axes[1], pred, "pred_mbps", SEQ_ORANGE, "CNN tahmini (hiç test olmayan nüfuslu hücreler)")):
        pc = _hex_collection(d["h3"], d[col].clip(3, 200), cmap, norm, ax)
        provinces.boundary.plot(ax=ax, color=AXIS, linewidth=0.3)
        map_axes(ax)
        ax.set_title(title, fontsize=10)
        cb = fig.colorbar(pc, ax=ax, shrink=0.65, pad=0.01)
        cb.set_label("Sabit indirme, Mbps", color=INK_2)
        cb.outline.set_visible(False)
    fig.suptitle("Kör noktalar: H3 res-8 (~0,74 km²) sabit genişbant hızı", x=0.01, ha="left", fontsize=11, fontweight="bold")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def province_gap_bars(df: pd.DataFrame, out: Path, n: int = 15) -> list[Path]:
    d = df.dropna(subset=["fixed_kirsal_mbps", "fixed_kentsel_mbps"]).nsmallest(n, "fixed_kir_kent_orani")
    d = d.iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.5, 0.36 * len(d) + 1.4))
    y = np.arange(len(d))
    ax.hlines(y, d["fixed_kirsal_mbps"], d["fixed_kentsel_mbps"], color=AXIS, linewidth=2)
    ax.scatter(d["fixed_kirsal_mbps"], y, s=56, color=ORANGE, label="Kırsal", zorder=3, edgecolors="white", linewidths=1.5)
    ax.scatter(d["fixed_kentsel_mbps"], y, s=56, color=BLUE, label="Kentsel", zorder=3, edgecolors="white", linewidths=1.5)
    ax.set_yticks(y, d["il_adi"])
    ax.set_xlabel("Sabit indirme hızı, Mbps (nüfus ağırlıklı, EB)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", ncols=2)
    ax.set_title(f"Kır–kent uçurumu en derin {n} il")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def plotly_dashboard(gdf, df: pd.DataFrame, out: Path) -> Path:
    """Interactive HTML: TR-DDI choropleth + DDI-vs-BTK scatter (hover shows every indicator)."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    geo = json.loads(gdf[["il_kodu", "geometry"]].to_json())
    for f in geo["features"]:
        f["id"] = int(f["properties"]["il_kodu"])
    # numbers print the Turkish way through layout.separators (0,5 · 1.000); the % sign goes before the number
    hover = ("<b>%{customdata[0]}</b><br>TR-DDI: %{customdata[1]:.1f}<br>Sabit hız: %{customdata[2]:.1f} Mbps"
             "<br>Kır/kent oranı: %{customdata[3]:.2f}<br>Sabit GB/100 kişi: %{customdata[4]:.1f}"
             "<br>Fiber payı: %%{customdata[5]:.0f}<extra></extra>")
    cd = df[["il_adi", "tr_ddi", "fixed_pop_w_mbps", "fixed_kir_kent_orani", "sabit_genisbant_100"]].assign(
        fiber_yuzde=df["fiber_payi"] * 100).to_numpy()
    fig = make_subplots(rows=1, cols=2, column_widths=[0.62, 0.38], specs=[[{"type": "choropleth"}, {"type": "xy"}]],
                        subplot_titles=("TR-DDI (0–100)", "TR-DDI ve BTK altyapı endeksi"))
    fig.add_trace(go.Choropleth(geojson=geo, locations=df["il_kodu"], z=df["tr_ddi"], customdata=cd, hovertemplate=hover,
                                colorscale=[[0, "#fde7dc"], [0.5, "#eb6834"], [1, "#7a2c0e"]], marker_line_color="white",
                                colorbar=dict(title=dict(text="TR-DDI", side="top"), orientation="h", x=0.29,
                                              xanchor="center", y=-0.02, yanchor="top", len=0.45, thickness=12)),
                  row=1, col=1)
    fig.add_trace(go.Scatter(x=df["btk_altyapi_endeksi"], y=df["tr_ddi"], mode="markers", customdata=cd, hovertemplate=hover,
                             marker=dict(size=9, color=np.where(df["son_km_darbogazi"], "#eb6834", "#2a78d6"),
                                         line=dict(color="white", width=1))), row=1, col=2)
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(template="plotly_white", height=580, showlegend=False, paper_bgcolor="#fcfcfb", separators=",.",
                      margin=dict(l=30, r=30, t=80, b=120),
                      title=dict(text="Türkiye dijital uçurum panosu: Ookla × BTK × WorldPop", x=0.01),
                      annotations=list(fig.layout.annotations) + [dict(text=FOOTER_SHORT, x=1, y=-0.3, xref="paper",
                                                                        yref="paper", showarrow=False, font=dict(size=9, color="#52514e"),
                                                                        xanchor="right")])
    fig.update_xaxes(title_text="BTK altyapı endeksi (z)", row=1, col=2)
    fig.update_yaxes(title_text="TR-DDI", row=1, col=2)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(out), include_plotlyjs="cdn")
    stamp_file(out)
    return out
