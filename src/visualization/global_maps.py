"""Global / regional figures: H3 speed and uncertainty maps, country rural-urban gap, inequality, Folium map."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection
from matplotlib.colors import LogNorm, Normalize

from src.utils.geo_utils import h3_boundary
from src.utils.license_guard import stamp_file
from src.visualization.style import (AXIS, BLUE, CLASS_COLORS, INK_2, MUTED, ORANGE, SEQ_BLUE, SEQ_ORANGE, map_axes,
                                     plt, save_figure, tr_text)


def _hex_collection(cells: Sequence[str], values: np.ndarray, cmap, norm, ax, lw: float = 0.0) -> PolyCollection:
    polys = [h3_boundary(c) for c in cells]
    pc = PolyCollection(polys, array=np.asarray(values, float), cmap=cmap, norm=norm, linewidths=lw, edgecolors="none",
                        rasterized=True)  # keeps SVGs small: hexes as embedded 300-DPI raster, text stays vector
    ax.add_collection(pc)
    return pc


def _basemap(ax, boundaries, bbox: Sequence[float] | None = None) -> None:
    if boundaries is not None:
        boundaries.boundary.plot(ax=ax, color=AXIS, linewidth=0.5, zorder=3)
    if bbox is not None:
        ax.set_xlim(bbox[0], bbox[2])
        ax.set_ylim(bbox[1], bbox[3])
    map_axes(ax)


def h3_speed_map(cells: pd.DataFrame, value_col: str, out: Path, title: str, boundaries=None,
                 bbox: Sequence[float] | None = None, label: str = "Mbps (nüfus ağırlıklı)", vmin: float = 2,
                 vmax: float = 300, log: bool = True, cmap=SEQ_BLUE) -> list[Path]:
    fig, ax = plt.subplots(figsize=(11, 5.2))
    norm = LogNorm(vmin, vmax) if log else Normalize(vmin, vmax)
    pc = _hex_collection(cells["h3"], cells[value_col].clip(vmin, vmax), cmap, norm, ax)
    _basemap(ax, boundaries, bbox)
    cb = fig.colorbar(pc, ax=ax, shrink=0.7, pad=0.01)
    cb.set_label(label, color=INK_2)
    cb.outline.set_visible(False)
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def uncertainty_map(cells: pd.DataFrame, out: Path, boundaries=None, bbox=None) -> list[Path]:
    """Relative width of the 95% EB posterior interval per H3 cell (wide = few tests, unreliable)."""
    return h3_speed_map(cells, "ci_rel_width", out, "Belirsizlik: %95 güven aralığı göreli genişliği (az testli hücreler)",
                        boundaries, bbox, label="(üst − alt) / tahmin", vmin=0.0, vmax=1.5, log=False, cmap=SEQ_ORANGE)


def country_gap_chart(rq1: pd.DataFrame, out: Path, net_type: str, quarter: str, names: dict[str, str]) -> list[Path]:
    """Dot plot: rural & urban population-weighted speed per country, with the ratio CI as text."""
    d = rq1[(rq1["net_type"] == net_type) & (rq1["year_quarter"] == quarter)].dropna(subset=["kirsal_mbps"])
    d = d.sort_values("oran").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 0.42 * len(d) + 1.6))
    y = np.arange(len(d))
    ax.hlines(y, d["kirsal_mbps"], d["kentsel_mbps"], color=AXIS, linewidth=2, zorder=1)
    ax.scatter(d["kirsal_mbps"], y, s=64, color=ORANGE, label="Kırsal", zorder=3, edgecolors="white", linewidths=1.5)
    ax.scatter(d["kentsel_mbps"], y, s=64, color=BLUE, label="Kentsel", zorder=3, edgecolors="white", linewidths=1.5)
    ax.set_yticks(y, [names.get(c, c) for c in d["country_code"]])
    ax.set_xscale("log")
    ax.set_xlabel("İndirme hızı, Mbps (nüfus ağırlıklı, EB-düzeltilmiş; log ölçek)")
    for i, r in d.iterrows():
        ax.annotate(f"oran {r['oran']:.2f} [{r['oran_ci_low']:.2f}–{r['oran_ci_high']:.2f}]",
                    (max(r["kentsel_mbps"], r["kirsal_mbps"]), i), xytext=(8, 0), textcoords="offset points",
                    va="center", fontsize=7.5, color=INK_2)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper right", ncols=2)
    from matplotlib.ticker import FixedLocator, NullFormatter, ScalarFormatter
    ax.xaxis.set_major_locator(FixedLocator([5, 10, 20, 50, 100, 200, 500]))
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_title(f"Kırsal–kentsel hız uçurumu ülkelere göre ({'sabit' if net_type == 'fixed' else 'mobil'}, {quarter})")
    ax.set_xlim(right=ax.get_xlim()[1] * 3)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def inequality_chart(ineq: pd.DataFrame, out: Path, names: dict[str, str]) -> list[Path]:
    """Gini per country and the share of Theil inequality that lies *between* rural and urban areas."""
    d = ineq.sort_values("gini").reset_index(drop=True)
    fig, axes = plt.subplots(1, 2, figsize=(10, 0.38 * len(d) + 1.8), sharey=True)
    y = np.arange(len(d))
    lab = [names.get(c, c) for c in d["country_code"]]
    axes[0].barh(y, d["gini"], color=BLUE, height=0.6)
    axes[0].set_yticks(y, lab)
    axes[0].set_xlabel("Gini katsayısı (nüfus ağırlıklı hız)")
    axes[0].set_title("Hız eşitsizliği")
    axes[1].barh(y, d["between_share"] * 100, color=ORANGE, height=0.6)
    axes[1].set_xlabel("Theil'in kır–kent ARASI payı (%)")
    axes[1].set_title("Eşitsizliğin ne kadarı kır–kent farkı?")
    for ax in axes:
        ax.grid(axis="y", visible=False)
    for i, v in enumerate(d["gini"]):
        axes[0].text(v, i, f" {v:.2f}", va="center", fontsize=7.5, color=INK_2)
    for i, v in enumerate(d["between_share"] * 100):
        axes[1].text(v, i, f" {v:.0f}%", va="center", fontsize=7.5, color=INK_2)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def lorenz_chart(curves: dict[str, tuple[np.ndarray, np.ndarray]], out: Path, title: str) -> list[Path]:
    fig, ax = plt.subplots(figsize=(5.2, 5))
    ax.plot([0, 1], [0, 1], color=MUTED, linewidth=1, linestyle="--", label="Tam eşitlik")
    for (name, (x, y)), col in zip(curves.items(), [ORANGE, BLUE, "#1baf7a"]):
        ax.plot(x, y, color=col, label=name)
    ax.set_xlabel("Nüfusun kümülatif payı (yavaştan hızlıya)")
    ax.set_ylabel("Hız “kütlesinin” kümülatif payı")
    ax.legend(loc="upper left")
    ax.set_title(title)
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


TOOLTIP_LABELS = {"h3": "H3 hücresi", "speed_plot": "Sabit indirme (Mbps)", "tests": "Test sayısı"}
SPEED_COLORS = ["#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]


def speed_legend(lo: float, hi: float, caption: str, ticks: Sequence[float] = (2, 5, 10, 20, 50, 100, 300)) -> str:
    """Fixed HTML legend in Mbps on a log scale; branca's own legend would print the log10 values (0.3 … 2.5)."""
    span = np.log10(hi) - np.log10(lo)
    marks = "".join(f'<span style="position:absolute;left:{(np.log10(v) - np.log10(lo)) / span * 100:.1f}%;'
                    f'transform:translateX(-50%)">{v:g}{"+" if v >= hi else ""}</span>' for v in ticks)
    return (f'<div style="position:fixed;top:12px;right:12px;z-index:9999;background:rgba(255,255,255,.92);'
            f'padding:8px 16px 4px;border-radius:4px;box-shadow:0 1px 4px rgba(0,0,0,.25);'
            f'font:13px \'Segoe UI\',Arial,sans-serif;color:#333">'
            f'<div style="margin-bottom:5px">{caption}</div>'
            f'<div style="width:340px;height:12px;background:linear-gradient(to right,{",".join(SPEED_COLORS)})"></div>'
            f'<div style="position:relative;width:340px;height:20px;margin-top:2px">{marks}</div></div>')


def _tooltip_text(x) -> str:
    """Tooltip value in Turkish number format: 12345 -> '12.345', 0.25 -> '0,25'."""
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, (int, float, np.integer, np.floating)):
        return str(x)
    return tr_text(str(int(x)) if isinstance(x, (int, np.integer)) else f"{round(float(x), 2)}")


def folium_speed_map(cells: pd.DataFrame, value_col: str, out: Path, center: tuple[float, float] = (39.0, 35.0),
                     zoom: int = 6, extra_cols: Sequence[str] = (),
                     caption: str = "Sabit indirme hızı (Mbps, log ölçek)") -> Path:
    """Interactive hexagon map (Folium/Leaflet) with tooltip per cell; license footer stamped."""
    import branca.colormap as bcm
    import folium

    lo, hi = 2, 300
    vals = cells[value_col].clip(lo, hi)
    cmap = bcm.LinearColormap(SPEED_COLORS, vmin=float(np.log10(lo)), vmax=float(np.log10(hi)))
    feats, fill = [], {}
    for c, v, *rest in zip(cells["h3"], vals, *[cells[k] for k in extra_cols]):
        v1 = round(float(v), 1)
        fill[c] = cmap(np.log10(max(v1, lo)))
        # tooltip text in Turkish number format (45,3); the colour is computed from the number itself
        props = {"h3": c, value_col: tr_text(f"{v1:.1f}"), **{k: _tooltip_text(x) for k, x in zip(extra_cols, rest)}}
        feats.append({"type": "Feature", "properties": props,
                      "geometry": {"type": "Polygon", "coordinates": [[[round(a, 4), round(b, 4)] for a, b in h3_boundary(c)]]}})
    m = folium.Map(location=center, zoom_start=zoom, tiles="OpenStreetMap")  # key-less basemap
    fields = ["h3", value_col, *extra_cols]
    folium.GeoJson({"type": "FeatureCollection", "features": feats},
                   style_function=lambda f: {"fillColor": fill[f["properties"]["h3"]], "color": "none", "fillOpacity": 0.8},
                   tooltip=folium.GeoJsonTooltip(fields=fields, aliases=[TOOLTIP_LABELS.get(k, k) for k in fields])).add_to(m)
    m.get_root().html.add_child(folium.Element(speed_legend(lo, hi, caption)))
    out.parent.mkdir(parents=True, exist_ok=True)
    m.save(str(out))
    stamp_file(out)
    return out


def write_geojson(cells: pd.DataFrame, cols: Sequence[str], out: Path) -> Path:
    feats = [{"type": "Feature", "properties": {k: (None if pd.isna(r[k]) else (float(r[k]) if isinstance(r[k], (int, float, np.number)) else str(r[k])))
                                               for k in cols},
              "geometry": {"type": "Polygon", "coordinates": [[list(p) for p in h3_boundary(r["h3"])]]}}
             for _, r in cells.iterrows()]
    out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    return out


def panel_ratio_chart(panel: pd.DataFrame, out: Path, names: dict[str, str]) -> list[Path]:
    """Rural/urban ratio per quarter 2019Q1..latest, fixed and mobile, Türkiye with 95% CI band."""
    from src.spatial.convergence import quarter_time
    from src.visualization.style import CATEGORICAL, INK_2

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), sharey=True)
    order = ["TR"] + [c for c in sorted(panel["country_code"].unique()) if c != "TR"]
    for ax, nt in zip(axes, ("fixed", "mobile")):
        d = panel[panel["net_type"] == nt]
        for i, cc in enumerate(order):
            g = d[d["country_code"] == cc].sort_values("year_quarter", key=lambda s: s.map(quarter_time))
            if g.empty:
                continue
            t = g["year_quarter"].map(quarter_time)
            col = CATEGORICAL[i % len(CATEGORICAL)]
            lw = 2.4 if cc == "TR" else 1.4
            if cc == "TR":
                ax.fill_between(t, g["oran_ci_low"], g["oran_ci_high"], color=col, alpha=0.15, linewidth=0)
            ax.plot(t, g["oran"], color=col, linewidth=lw, label=names.get(cc, cc))
            ax.annotate(names.get(cc, cc), (t.iloc[-1], g["oran"].iloc[-1]), xytext=(4, 0), textcoords="offset points",
                        fontsize=7.5, color=INK_2, va="center")
        ax.axhline(1.0, color=MUTED, linewidth=1, linestyle="--")
        ax.set_title("Sabit genişbant" if nt == "fixed" else "Mobil")
        ax.set_xlabel("Yıl")
    axes[0].set_ylabel("Kırsal / kentsel hız oranı (1 = uçurum yok)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncols=len(lab), bbox_to_anchor=(0.5, -0.06), fontsize=8)
    fig.suptitle("Kır-kent uçurumu zaman içinde (nüfus ağırlıklı, EB; Türkiye için %95 GA bandı)", x=0.01, ha="left",
                 fontsize=11, fontweight="bold")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def panel_speed_chart(panel: pd.DataFrame, out: Path, country: str = "TR") -> list[Path]:
    from src.spatial.convergence import quarter_time

    fig, axes = plt.subplots(1, 2, figsize=(12, 3.8), sharey=True)
    for ax, nt in zip(axes, ("fixed", "mobile")):
        g = panel[(panel["net_type"] == nt) & (panel["country_code"] == country)] \
            .sort_values("year_quarter", key=lambda s: s.map(quarter_time))
        t = g["year_quarter"].map(quarter_time)
        ax.plot(t, g["kentsel_mbps"], color=BLUE, label="Kentsel")
        ax.plot(t, g["kirsal_mbps"], color=ORANGE, label="Kırsal")
        ax.set_yscale("log")
        ax.set_title("Sabit" if nt == "fixed" else "Mobil")
        ax.set_xlabel("Yıl")
    from matplotlib.ticker import FixedLocator, NullFormatter, ScalarFormatter
    axes[0].yaxis.set_major_locator(FixedLocator([5, 10, 20, 50, 100, 200, 400]))
    axes[0].yaxis.set_major_formatter(ScalarFormatter())
    axes[0].yaxis.set_minor_formatter(NullFormatter())
    axes[0].set_ylabel("Nüfus ağırlıklı indirme, Mbps (log)")
    axes[0].legend(loc="upper left")
    fig.suptitle("Türkiye: kırsal ve kentsel hız 2019–bugün", x=0.01, ha="left", fontsize=11, fontweight="bold")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths


def convergence_chart(sig_r: pd.DataFrame, sig_g: pd.DataFrame, prov: pd.DataFrame, start: str, end: str,
                      beta: dict, out: Path) -> list[Path]:
    from src.spatial.convergence import quarter_time

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4))
    ax = axes[0]
    for d, col, lab in ((sig_r, ORANGE, "Kırsal hız"), (sig_g, BLUE, "Genel hız")):
        ax.plot(d["year_quarter"].map(quarter_time), d["sd_log"], color=col, label=lab)
    ax.set_ylabel("İller arası SS(log hız)")
    ax.set_xlabel("Yıl")
    ax.set_title("σ-yakınsama (81 il, sabit)")
    ax.legend()
    ax = axes[1]
    pf = prov[prov["net_type"] == "fixed"]
    a = pf[pf["year_quarter"] == start].set_index("il_kodu")["kirsal_mbps"]
    b = pf[pf["year_quarter"] == end].set_index("il_kodu")["kirsal_mbps"]
    d = pd.concat([a.rename("v0"), b.rename("v1")], axis=1).dropna()
    T = quarter_time(end) - quarter_time(start)
    g = (np.log(d["v1"]) - np.log(d["v0"])) / T * 100
    ax.scatter(d["v0"], g, s=30, color=ORANGE, edgecolors="white", linewidths=1)
    xs = np.linspace(d["v0"].min(), d["v0"].max(), 50)
    coef = np.polyfit(np.log(d["v0"]), g, 1)
    ax.plot(xs, np.polyval(coef, np.log(xs)), color=MUTED, linestyle="--", linewidth=1.2)
    ax.set_xscale("log")
    ax.set_xlabel(f"{start} kırsal hız (Mbps, log)")
    ax.set_ylabel("Yıllık log büyüme (%)")
    ax.set_title(f"β-yakınsama: β = {beta['beta']:.3f} (p = {beta['p_value']:.3f})")
    paths = save_figure(fig, out)
    plt.close(fig)
    return paths
