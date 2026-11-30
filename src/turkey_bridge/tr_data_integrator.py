"""Türkiye bridge: Ookla Türkiye tiles + BTK il statistics + TÜİK ADNKS rural/urban population.

Sources actually used in sample mode
* **BTK** "Elektronik Haberleşme Sektörüne İlişkin İl Bazında Yıllık İstatistik Bülteni" (Excel, 2020-2025):
  population (TÜİK ADNKS), fixed/fiber/xDSL/cable broadband subscriptions, mobile broadband,
  fiber-optic cable length (km), 4.5G coverage - real official figures, parsed here.
* **TÜİK ADNKS rural/urban split**: if ``data/raw/turkey/tuik_adnks_il.csv`` exists (il/ilçe merkezi vs
  belde-köy) it is used; otherwise the population share living in DEGURBA rural grid cells (WorldPop)
  is computed - a real-data estimate under the international DEGURBA definition, flagged in
  ``rural_share_source``.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.turkey_bridge.provinces import PLATE_TO_NUTS1, PROVINCES, plate_from_name
from src.utils.downloader import cached_download
from src.utils.logger import get_logger

log = get_logger("turkey.integrator")

BTK_INDICATORS: dict[str, str] = {
    "Nüfus": "nufus",
    "Genişbant İnternet Abone Sayısı - Toplam": "genisbant_toplam",
    "Sabit Genişbant İnternet Abone Sayısı - Toplam": "sabit_genisbant",
    "Fiber": "fiber_abone",
    "xDSL": "xdsl_abone",
    "Kablo": "kablo_abone",
    "Mobil Genişbant İnternet Abone Sayısı - Toplam": "mobil_genisbant",
    "Fiber-Optik Kablo Uzunluğu-km": "fiber_km",
    "4.5 Mobil Kapsama Oranları": "kapsama_45g",
}


def parse_btk_bulletin(path: str | Path) -> pd.DataFrame:
    """Parse the 'İl Bazlı Veri' sheet into a long table (il_kodu, il_adi, gosterge, yil, deger)."""
    raw = pd.read_excel(path, sheet_name="İl Bazlı Veri", header=None)
    years = [int(float(y)) for y in raw.iloc[0, 3:].tolist() if pd.notna(y)]
    rows = []
    il, ind = None, None
    for _, r in raw.iloc[3:].iterrows():
        if pd.notna(r.iloc[0]):
            il = str(r.iloc[0]).strip()
        if pd.notna(r.iloc[1]):
            ind = str(r.iloc[1]).strip()
        if pd.notna(r.iloc[2]) and il and ind:
            key = next((v for k, v in BTK_INDICATORS.items() if k.strip() == ind.strip()), None)
            if key is None:
                continue
            for y, val in zip(years, r.iloc[3:3 + len(years)].tolist()):
                rows.append({"il_btk": il, "gosterge": key, "yil": y, "deger": pd.to_numeric(val, errors="coerce")})
    long = pd.DataFrame(rows)
    long = long[~long["il_btk"].str.upper().isin(["TOPLAM", "GENEL TOPLAM"])]
    long["il_kodu"] = long["il_btk"].map(plate_from_name)
    if long["il_kodu"].isna().any():
        raise ValueError(f"Unmatched BTK province names: {sorted(long.loc[long['il_kodu'].isna(), 'il_btk'].unique())}")
    long["il_kodu"] = long["il_kodu"].astype(int)
    return long


def btk_wide(long: pd.DataFrame, year: int, area_km2: pd.Series | None = None) -> pd.DataFrame:
    """One row per province for ``year`` with derived infrastructure indicators."""
    w = long[long["yil"] == year].groupby(["il_kodu", "gosterge"])["deger"].sum(min_count=1).unstack()
    w = w.reindex(range(1, 82))
    if "kapsama_45g" in w and w["kapsama_45g"].isna().all():     # coverage only published for recent years
        cov = long[(long["gosterge"] == "kapsama_45g") & long["deger"].notna()]
        if not cov.empty:
            last = cov[cov["yil"] == cov["yil"].max()].set_index("il_kodu")["deger"]
            w["kapsama_45g"] = last.reindex(w.index)
    if w.isna().all(axis=1).any():
        raise ValueError(f"BTK {year}: provinces without data")
    w["sabit_genisbant_100"] = w["sabit_genisbant"] / w["nufus"] * 100
    w["fiber_abone_100"] = w["fiber_abone"] / w["nufus"] * 100
    w["fiber_payi"] = w["fiber_abone"] / w["sabit_genisbant"]
    w["xdsl_payi"] = w["xdsl_abone"] / w["sabit_genisbant"]
    w["mobil_genisbant_100"] = w["mobil_genisbant"] / w["nufus"] * 100
    w["fiber_km_10bin_kisi"] = w["fiber_km"] / w["nufus"] * 1e4
    if area_km2 is not None:
        w["fiber_km_100km2"] = w["fiber_km"] / area_km2.reindex(w.index) * 100
    if "kapsama_45g" in w and w["kapsama_45g"].max() <= 1.5:
        w["kapsama_45g"] = w["kapsama_45g"] * 100
    w["btk_yil"] = year
    w.columns.name = None
    return w.reset_index()


def load_btk(cfg_tr: dict[str, Any], raw_dir: Path, year: int, area_km2: pd.Series | None = None) -> pd.DataFrame:
    xlsx = cached_download(cfg_tr["btk"]["xlsx_url"], Path(raw_dir) / "turkey" / "btk_il_bulteni.xlsx",
                           min_bytes=10_000)
    long = parse_btk_bulletin(xlsx)
    year = min(year, int(long["yil"].max()))
    out = btk_wide(long, year, area_km2)
    out["btk_source"] = f"BTK İl Bazında Yıllık İstatistik Bülteni ({year})"
    log.info("BTK %d: 81 provinces, fixed BB per 100 = %.1f (TR)", year,
             out["sabit_genisbant"].sum() / out["nufus"].sum() * 100)
    return out


def load_rural_share(cfg_tr: dict[str, Any], pixels_tr: pd.DataFrame, project_root: Path) -> pd.DataFrame:
    """TÜİK ADNKS rural share (CSV) or WorldPop-DEGURBA estimate per province."""
    csv = project_root / cfg_tr["tuik_adnks"]["local_csv"]
    if csv.exists():
        t = pd.read_csv(csv)
        t = t.sort_values("yil").groupby("il_kodu").last().reset_index()
        t["kirsal_nufus_payi"] = t["belde_koy_nufus"] / t["toplam_nufus"]
        t["rural_share_source"] = "TÜİK ADNKS (belde+köy / toplam)"
        return t[["il_kodu", "kirsal_nufus_payi", "rural_share_source"]]
    g = pixels_tr.groupby("il_kodu").apply(
        lambda d: pd.Series({"kirsal_nufus_payi": d.loc[d["degurba"] == 1, "pop"].sum() / d["pop"].sum(),
                             "worldpop_nufus": d["pop"].sum()}), include_groups=False).reset_index()
    g["rural_share_source"] = "WorldPop 2020 + DEGURBA kırsal ızgara payı (TÜİK ADNKS CSV yok)"
    return g


def ookla_province_metrics(tiles_tr: pd.DataFrame, cells_tr: pd.DataFrame, low_speed_mbps: float = 25.0) -> pd.DataFrame:
    """Province-level Ookla indicators.

    tiles_tr : EB-shrunk Ookla tiles in Türkiye (il_kodu, net_type, urban_rural, eb_mbps, tile_pop, tests)
    cells_tr : populated H3 res-8 cells (il_kodu, population, urban_rural, fixed_tests, fixed_mbps)
    """
    rows = []
    for il, g in tiles_tr.groupby("il_kodu"):
        r: dict[str, Any] = {"il_kodu": int(il)}
        for nt in ("fixed", "mobile"):
            t = g[g["net_type"] == nt]
            if t.empty:
                continue
            w = t["tile_pop"].clip(lower=1e-3)
            r[f"{nt}_pop_w_mbps"] = float(np.average(t["eb_mbps"], weights=w))
            r[f"{nt}_tests"] = int(t["tests"].sum())
            for cls, lab in (("Kırsal", "kirsal"), ("Kentsel", "kentsel")):
                s = t[t["urban_rural"] == cls]
                r[f"{nt}_{lab}_mbps"] = float(np.exp(np.average(np.log(s["eb_mbps"]), weights=s["tile_pop"].clip(lower=1e-3)))) \
                    if len(s) >= 5 else np.nan
            r[f"{nt}_kir_kent_orani"] = r[f"{nt}_kirsal_mbps"] / r[f"{nt}_kentsel_mbps"]
        rows.append(r)
    m = pd.DataFrame(rows)
    c = cells_tr.copy()
    c["no_test"] = c["fixed_tests"].fillna(0) <= 0
    c["slow"] = c["fixed_mbps"] < low_speed_mbps
    cov = c.groupby("il_kodu").apply(lambda d: pd.Series({
        "kor_nokta_nufus_payi": d.loc[d["no_test"], "population"].sum() / d["population"].sum(),
        "yavas_nufus_payi": d.loc[~d["no_test"] & d["slow"], "population"].sum()
        / max(d.loc[~d["no_test"], "population"].sum(), 1.0),
        "kirsal_kor_nokta_payi": d.loc[d["no_test"] & (d["urban_rural"] == "Kırsal"), "population"].sum()
        / max(d.loc[d["urban_rural"] == "Kırsal", "population"].sum(), 1.0),
        "h3_hucre": len(d)}), include_groups=False).reset_index()
    return m.merge(cov, on="il_kodu", how="outer")


def integrate(ookla_prov: pd.DataFrame, btk: pd.DataFrame, rural: pd.DataFrame,
              mlab_prov: pd.DataFrame | None = None) -> pd.DataFrame:
    """81-row master table for TR-DDI and the BTK consistency analysis."""
    base = pd.DataFrame({"il_kodu": list(PROVINCES), "il_adi": list(PROVINCES.values())})
    base["nuts1"] = base["il_kodu"].map(PLATE_TO_NUTS1)
    out = base.merge(ookla_prov, on="il_kodu", how="left").merge(btk, on="il_kodu", how="left") \
              .merge(rural, on="il_kodu", how="left")
    out["test_1000_kisi"] = out["fixed_tests"] / out["nufus"] * 1000
    if mlab_prov is not None and not mlab_prov.empty:
        mp = mlab_prov.assign(il_kodu=mlab_prov["region_code"].str[3:].astype(int))
        out = out.merge(mp[["il_kodu", "median_mbps", "n_tests"]].rename(
            columns={"median_mbps": "ndt_median_mbps", "n_tests": "ndt_tests"}), on="il_kodu", how="left")
    missing = out[["fixed_pop_w_mbps", "sabit_genisbant_100"]].isna().any(axis=1).sum()
    if missing:
        log.warning("%d provinces with missing Ookla/BTK fields", missing)
    return out
