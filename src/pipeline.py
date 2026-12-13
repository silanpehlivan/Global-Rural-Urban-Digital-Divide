"""End-to-end pipeline.

    python -m src.pipeline --mode sample            # laptop: real Ookla S3 slice + real M-Lab stats
    python -m src.pipeline --mode sample --steps turkey figures finalize
    python -m src.pipeline --mode full --dry-run    # print the cluster plan (Spark s3a + BigQuery)
    python -m src.pipeline --mode full              # needs a Spark cluster + GCP credentials

Every artefact goes to ``data/processed`` (partitioned Parquet) and ``outputs/`` (tables, figures, maps),
license-stamped (CC BY-NC-SA 4.0) by ``license_guard``.
"""
from __future__ import annotations

import argparse
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from src.etl import covariate_rasters as cov
from src.etl import mlab_bq_extractor as mlab
from src.etl import partition_writer as pw
from src.etl import worldpop_weighter as wp
from src.etl.ookla_s3_ingestor import OoklaS3Ingestor
from src.models import cnn_blindspot, mllib_regressor, selection_bias, xai
from src.spatial import convergence
from src.spatial import inequality_metrics as ineq
from src.spatial import method_divergence as md
from src.spatial import spatio_temporal_join as sj
from src.spatial import uncertainty as unc
from src.turkey_bridge import btk_consistency as bc
from src.turkey_bridge import provinces as pv
from src.turkey_bridge import tr_data_integrator as ti
from src.turkey_bridge import tr_ddi_index as ddi
from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT, get_paths, load_yaml, resolve_quarters
from src.utils.downloader import cached_download
from src.utils.geo_utils import assign_polygons, h3_parent, h3_to_latlng, latlng_to_h3
from src.utils.logger import get_logger

log = get_logger("pipeline")
ISO3_TO_ISO2 = {v: k for k, v in wp.ISO2_TO_ISO3.items()}


@dataclass
class Ctx:
    mode: str
    cfg: dict[str, Any]
    paths: Any
    quarters: list[str]
    bbox: list[float]
    countries: list[str]
    store: dict[str, Any] = field(default_factory=dict)
    metrics: dict[str, Any] = field(default_factory=dict)
    manifest: Any = None                      # src.etl.provenance.DataManifest

    @property
    def latest(self) -> str:
        return self.quarters[-1]

    @property
    def join_q(self) -> str:
        return self.cfg["sample"]["join_quarter"] if self.mode == "sample" else self.quarters[-1]

    def table(self, df: pd.DataFrame, name: str) -> Path:
        return lg.write_csv(df, self.paths.tables / f"{name}.csv")

    def parquet(self, df: pd.DataFrame, name: str) -> Path:
        return lg.write_parquet(df, self.paths.processed / f"{name}.parquet")

    def load(self, name: str) -> pd.DataFrame:
        if name not in self.store:
            self.store[name] = pd.read_parquet(self.paths.processed / f"{name}.parquet")
        return self.store[name]


# =============================================================================== steps
def step_boundaries(ctx: Ctx) -> None:
    import geopandas as gpd

    ne_path = cached_download(ctx.cfg["boundaries"]["natural_earth_countries"],
                              ctx.paths.raw / "boundaries" / "ne_50m_admin_0_countries.geojson", min_bytes=100_000)
    ne = gpd.read_file(ne_path)
    ne = ne.rename(columns={"ISO_A2_EH": "country_code"})
    ne["country_name"] = ne["NAME_TR"].fillna(ne["NAME"])
    ctx.store["countries_all"] = ne[["country_code", "country_name", "geometry"]]
    ctx.store["countries"] = ne[ne["country_code"].isin(ctx.countries)][["country_code", "country_name", "geometry"]]
    gadm = cached_download(ctx.cfg["boundaries"]["gadm_turkey_l1"], ctx.paths.raw / "turkey" / "gadm41_TUR_1.json",
                           min_bytes=100_000)
    ctx.store["provinces"] = pv.load_province_polygons(gadm)
    if ctx.manifest is not None:
        ctx.manifest.add_file("boundaries/natural_earth_admin0", "Natural Earth 1:50m admin-0", ne_path,
                              ctx.cfg["boundaries"]["natural_earth_countries"], "natural_earth")
        ctx.manifest.add_file("boundaries/gadm41_tur_l1", "GADM 4.1 Türkiye level 1", gadm,
                              ctx.cfg["boundaries"]["gadm_turkey_l1"], "gadm",
                              rows_raw=81, rows_clean=81, notes="81 provinces matched to plate codes")
    ctx.metrics["country_names"] = dict(zip(ctx.store["countries"]["country_code"], ctx.store["countries"]["country_name"]))
    log.info("Boundaries: %d countries, %d provinces", len(ctx.store["countries"]), len(ctx.store["provinces"]))


def step_population(ctx: Ctx) -> None:
    iso3 = [wp.ISO2_TO_ISO3[c] for c in ctx.countries]
    surface = wp.PopulationSurface.from_worldpop(iso3, ctx.bbox, ctx.cfg, ctx.paths.raw)
    if ctx.manifest is not None:
        for c in iso3:
            f = ctx.paths.raw / "worldpop" / f"{c.lower()}_{ctx.cfg['worldpop']['year']}_1km.tif"
            if f.exists():
                ctx.manifest.add_file(f"worldpop/{c}", f"WorldPop {ctx.cfg['worldpop']['year']} 1 km UN-adjusted", f,
                                      wp.worldpop_url(c, ctx.cfg["worldpop"]["year"], ctx.cfg["worldpop"]["base"]), "worldpop")
    ctx.store["surface"] = surface
    cached = [ctx.paths.processed / f"{n}.parquet" for n in ("population_h3_r7", "population_h3_r8_tr", "population_pixels_tr")]
    if all(p.exists() for p in cached):
        ctx.store["population_h3_r7"] = pd.read_parquet(cached[0])
        ctx.store["population_h3_r8_tr"] = pd.read_parquet(cached[1])
        ctx.store["pixels_tr"] = pd.read_parquet(cached[2])
        log.info("Population layers loaded from cache (delete data/processed/population_* to rebuild)")
        return
    pixels = surface.pixel_table()
    pixels["country_code"] = pixels["iso3"].map(ISO3_TO_ISO2)
    tr = pixels["country_code"] == "TR"
    il = assign_polygons(pixels.loc[tr, "lon"].to_numpy(), pixels.loc[tr, "lat"].to_numpy(), ctx.store["provinces"], ["il_kodu"])
    pixels.loc[tr, "il_kodu"] = il["il_kodu"].to_numpy()
    g7, g8 = ctx.cfg["h3"]["global_res"], ctx.cfg["h3"]["turkey_res"]
    cells7 = wp.pixels_to_h3(pixels, g7).rename(columns={f"h3_r{g7}": "h3"})
    cells7["country_code"] = cells7["iso3"].map(ISO3_TO_ISO2)
    cells7["block"] = h3_parent(cells7["h3"], ctx.cfg["h3"]["block_res"])
    ptr = pixels[tr].copy()
    cells8 = wp.pixels_to_h3(ptr, g8).rename(columns={f"h3_r{g8}": "h3"})
    ptr["h3"] = latlng_to_h3(ptr["lat"], ptr["lon"], g8)
    il_mode = ptr.dropna(subset=["il_kodu"]).groupby("h3")["il_kodu"].agg(lambda s: s.value_counts().index[0])
    cells8["il_kodu"] = cells8["h3"].map(il_mode)
    cells8["block"] = h3_parent(cells8["h3"], ctx.cfg["h3"]["block_res"])
    ctx.store["pixels_tr"] = ptr
    ctx.parquet(ptr, "population_pixels_tr")
    ctx.parquet(cells7, "population_h3_r7")
    ctx.parquet(cells8, "population_h3_r8_tr")
    ctx.store["population_h3_r7"], ctx.store["population_h3_r8_tr"] = cells7, cells8
    summ = pixels.groupby("country_code").apply(lambda d: pd.Series({
        "nufus_milyon": d["pop"].sum() / 1e6,
        "kentsel_pay": d.loc[d["degurba"] >= wp.URBAN_CLUSTER, "pop"].sum() / d["pop"].sum()}), include_groups=False)
    ctx.table(summ.reset_index(), "population_degurba_summary")
    log.info("Population: %d res-7 cells, %d TR res-8 cells", len(cells7), len(cells8))


def step_covariates(ctx: Ctx) -> None:
    if "surface" not in ctx.store:
        step_population(ctx)
    ctx.store["stack"] = cov.build_stack(ctx.store["surface"], ctx.bbox, ctx.cfg, ctx.paths.raw,
                                         cache=ctx.paths.processed / f"covariates_{ctx.mode}.npz")
    ctx.metrics["covariate_sources"] = ctx.store["stack"].layer_sources
    if ctx.manifest is not None:
        from src.etl.provenance import LICENSES, ManifestEntry, files_sha256, utc_from_timestamp

        raw = ctx.paths.raw
        for did, src_, f, url, lic in (
                ("covariates/ghsl_built_s_2020", "JRC GHSL built-up surface 2020 (30 arc-sec)",
                 raw / "ghsl" / "GHS_BUILT_S_E2020_4326_30ss.zip", cov.GHSL_URL, "ghsl"),
                ("covariates/ne_roads_10m", "Natural Earth 10m roads", raw / "roads" / "ne_10m_roads.zip",
                 ctx.cfg["roads"]["natural_earth_roads"], "natural_earth")):
            if f.exists():
                ctx.manifest.add_file(did, src_, f, url, lic)
        tiles = sorted((raw / "terrain").glob("*.png"))
        if tiles:
            fp, n = files_sha256(tiles)
            ctx.manifest.add(ManifestEntry(
                dataset_id="covariates/aws_terrain_tiles", source="AWS Terrain Tiles (terrarium, zoom 7)",
                uri=ctx.cfg["terrain"]["terrarium_tiles"], access="HTTPS, no key",
                fetched_at_utc=utc_from_timestamp(max(t.stat().st_mtime for t in tiles)), fingerprint=fp,
                fingerprint_type="sha256_combined", license=LICENSES["terrain"], notes=f"{n} tiles"))


def step_ookla(ctx: Ctx) -> None:
    ing = OoklaS3Ingestor.from_config(ctx.cfg, ctx.paths.raw)
    surface = ctx.store["surface"]
    frames = []
    for q in ctx.quarters:
        for nt in ctx.cfg["ookla"]["net_types"]:
            t = ing.read_bbox(nt, q, ctx.bbox, manifest=ctx.manifest)
            n_bbox = len(t)
            t = wp.attach_population(t, surface)
            cc = assign_polygons(t["lon"].to_numpy(), t["lat"].to_numpy(), ctx.store["countries"], ["country_code"])
            t["country_code"] = cc["country_code"].to_numpy()
            t = t.dropna(subset=["country_code"])
            if ctx.manifest is not None:
                ctx.manifest.entries[f"ookla/{nt}/{q}"].extra["rows_in_study_countries"] = int(len(t))
                ctx.manifest.entries[f"ookla/{nt}/{q}"].extra["rows_outside_study_countries"] = int(n_bbox - len(t))
            tr = (t["country_code"] == "TR").to_numpy()
            il = assign_polygons(t.loc[tr, "lon"].to_numpy(), t.loc[tr, "lat"].to_numpy(), ctx.store["provinces"],
                                 ["il_kodu", "region_code"])
            t.loc[tr, "il_kodu"] = il["il_kodu"].to_numpy()
            t.loc[tr, "region_code"] = il["region_code"].to_numpy()
            t = unc.empirical_bayes_shrink(t, group_cols=("country_code", "urban_rural"),
                                           min_tests_reliable=ctx.cfg["uncertainty"]["min_tests_reliable"])
            frames.append(t)
            log.info("Ookla %s %s: %d tiles in %d countries (median tests/tile = %d)", nt, q, len(t),
                     t["country_code"].nunique(), int(t["tests"].median()))
    tiles = pd.concat(frames, ignore_index=True)
    tiles["block"] = h3_parent(tiles["h3_r7"], ctx.cfg["h3"]["block_res"])
    tiles["il_kodu"] = pd.to_numeric(tiles.get("il_kodu"), errors="coerce")
    pw.write_partitioned(tiles, ctx.paths.processed / "ookla_tiles")
    ctx.store["tiles"] = tiles
    ctx.parquet(tiles, "ookla_tiles_flat")
    ctx.metrics["ookla"] = {
        "n_tiles": int(len(tiles)), "n_tests": int(tiles["tests"].sum()),
        "share_tiles_lt10_tests": float((tiles["tests"] < 10).mean()),
        "share_rural_tiles_lt10_tests": float((tiles.loc[tiles["urban_rural"] == "Kırsal", "tests"] < 10).mean()),
        "partitions": pw.list_partitions(ctx.paths.processed / "ookla_tiles")[:50]}


def _tiles(ctx: Ctx) -> pd.DataFrame:
    if "tiles" not in ctx.store:
        ctx.store["tiles"] = ctx.load("ookla_tiles_flat")
    return ctx.store["tiles"]


def step_aggregate(ctx: Ctx) -> None:
    """H3 aggregation on Spark (res 7, all countries) cross-checked against the pandas engine."""
    from src.utils.spark_session import get_spark

    tiles = _tiles(ctx)
    cols = ["quadkey", "download_mbps", "latency_ms", "tests", "devices", "tile_pop", "h3_r7", "year_quarter",
            "net_type", "country_code"]
    spark = get_spark("local" if ctx.mode == "sample" else "cluster")
    t0 = time.time()
    sdf = spark.createDataFrame(tiles[cols])
    agg7 = wp.aggregate_tiles_to_h3_spark(sdf, "h3_r7", ("year_quarter", "net_type", "country_code")).toPandas()
    spark_s = time.time() - t0
    check = wp.aggregate_tiles_to_h3(tiles[cols], "h3_r7", ("year_quarter", "net_type", "country_code"))
    m = agg7.merge(check, on=["h3_r7", "year_quarter", "net_type", "country_code"], suffixes=("", "_pd"))
    max_diff = float(np.nanmax(np.abs(m["speed_mbps"] - m["speed_mbps_pd"]) / m["speed_mbps_pd"]))
    agg7 = agg7.rename(columns={"h3_r7": "h3"})
    agg8 = wp.aggregate_tiles_to_h3(tiles[tiles["country_code"] == "TR"], "h3_r8", ("year_quarter", "net_type")) \
        .rename(columns={"h3_r8": "h3"})
    pw.write_partitioned(agg7, ctx.paths.processed / "h3_r7_speed")
    ctx.parquet(agg7, "h3_r7_speed_flat")
    ctx.parquet(agg8, "h3_r8_speed_tr")
    ctx.store["agg7"], ctx.store["agg8"] = agg7, agg8
    ctx.metrics["aggregation"] = {"engine": f"Spark {spark.version} local[*]", "rows_r7": len(agg7), "rows_r8_tr": len(agg8),
                                  "spark_seconds": round(spark_s, 1), "spark_vs_pandas_max_rel_diff": max_diff}
    log.info("Spark aggregation: %d res-7 rows in %.1fs (max rel. diff vs pandas %.2e)", len(agg7), spark_s, max_diff)


def step_rq1(ctx: Ctx) -> None:
    """RQ1 - rural/urban gap per country: population-weighted (eq. 1) EB speeds with cluster-bootstrap CI."""
    tiles = _tiles(ctx)
    B = ctx.cfg["uncertainty"]["bootstrap"]
    rows = []
    for (cc, nt, q), d in tiles.groupby(["country_code", "net_type", "year_quarter"]):
        d = d[d["tile_pop"] > 0]
        nb = d.groupby("urban_rural")["block"].nunique()
        if (d["urban_rural"] == "Kırsal").sum() < 50 or (d["urban_rural"] == "Kentsel").sum() < 50 or nb.min() < 5:
            continue   # too few tiles / spatial blocks for a meaningful cluster bootstrap
        g = unc.bootstrap_gap(d, "eb_mbps", "tile_pop", n_boot=B, cluster_col="block", seed=1)
        r, u = d[d["urban_rural"] == "Kırsal"], d[d["urban_rural"] == "Kentsel"]
        naive_r = np.average(r["download_mbps"], weights=r["tests"])
        naive_u = np.average(u["download_mbps"], weights=u["tests"])
        rows.append({"country_code": cc, "net_type": nt, "year_quarter": q, "n_tiles": len(d), "tests": int(d["tests"].sum()),
                     "kirsal_mbps": np.average(r["eb_mbps"], weights=r["tile_pop"]),
                     "kentsel_mbps": np.average(u["eb_mbps"], weights=u["tile_pop"]),
                     "oran": g["ratio"], "oran_ci_low": g["ci_low"], "oran_ci_high": g["ci_high"], "ucurum_yuzde": g["gap_pct"],
                     "naif_test_agirlikli_oran": naive_r / naive_u,
                     "kirsal_tile_payi_lt10_test": float((r["tests"] < 10).mean()),
                     "kentsel_tile_payi_lt10_test": float((u["tests"] < 10).mean())})
    rq1 = pd.DataFrame(rows)
    rq1["country_name"] = rq1["country_code"].map(ctx.metrics.get("country_names", {}))
    ctx.table(rq1, "rq1_country_rural_urban_gap")
    t = tiles[tiles["tile_pop"] > 0]
    iq = ineq.inequality_table(t, "eb_mbps", "tile_pop", ["country_code", "net_type", "year_quarter"])
    ctx.table(iq, "inequality_gini_theil")
    ctx.store["rq1"], ctx.store["ineq"] = rq1, iq
    trq = rq1[(rq1["country_code"] == "TR")]
    ctx.metrics["rq1"] = {"tr": trq.drop(columns=["country_name"]).to_dict("records"),
                          "fixed_latest_ratio_range": [float(rq1.query("net_type=='fixed' and year_quarter==@ctx.latest")["oran"].min()),
                                                       float(rq1.query("net_type=='fixed' and year_quarter==@ctx.latest")["oran"].max())]}


def step_methods(ctx: Ctx) -> None:
    """RQ2 - Ookla vs M-Lab NDT on (country, quarter) and (province, quarter)."""
    tiles = _tiles(ctx)
    q = ctx.join_q
    client = mlab.MLabStatsClient(ctx.cfg["mlab"]["stats_base"], ctx.paths.raw / "mlab")
    provinces = [pv.iso_code(p) for p in pv.PROVINCES]
    ndt, ndt_mode = mlab.fetch_ndt_live(ctx.countries, provinces, [q], client, manifest=ctx.manifest)
    ctx.metrics["mlab_access"] = ndt_mode
    ctx.parquet(ndt, "mlab_ndt_quarter")
    t = tiles[(tiles["year_quarter"] == q)]
    out: dict[str, Any] = {"quarter": q}
    reports = {}
    for scope, nets in (("fixed", ["fixed"]), ("fixed+mobile", ["fixed", "mobile"])):
        tt = t[t["net_type"].isin(nets)]
        ok_c = sj.aggregate_ookla(tt, ["country_code", "year_quarter"])
        ok_p = sj.aggregate_ookla(tt[tt["country_code"] == "TR"], ["region_code", "year_quarter"])
        nd_c = ndt[ndt["region_code"] == "ALL"].drop(columns=["region_code"])
        nd_p = ndt[ndt["region_code"] != "ALL"].drop(columns=["country_code"])
        jc = sj.join_methods(ok_c, nd_c, ["country_code", "year_quarter"])
        jp = sj.join_methods(ok_p, nd_p, ["region_code", "year_quarter"])
        jp = md.divergence_report(jp, mlab.HIST_EDGES)
        jc = md.divergence_report(jc, mlab.HIST_EDGES)
        ba_p = md.bland_altman(jp["median_mbps_ookla"], jp["median_mbps_ndt"]).as_dict()
        ba_c = md.bland_altman(jc["median_mbps_ookla"], jc["median_mbps_ndt"]).as_dict() if len(jc) >= 3 else {}
        tr_hist_o = jp[[f"hist_{i}_ookla" for i in range(8)]].sum().to_numpy()
        tr_hist_n = jp[[f"hist_{i}_ndt" for i in range(8)]].sum().to_numpy()
        ks_tr = md.binned_ks(tr_hist_o, tr_hist_n)
        w1_tr = md.wasserstein_binned(tr_hist_o, tr_hist_n, mlab.HIST_EDGES)
        out[scope] = {"bland_altman_province": ba_p, "bland_altman_country": ba_c, "ks_tr_pooled": ks_tr,
                      "wasserstein_tr_pooled_log10": w1_tr, "n_provinces": len(jp), "n_countries": len(jc),
                      "share_provinces_ks_p_lt_0_001": float((jp["ks_p"] < 1e-3).mean())}
        reports[scope] = (jp, jc, tr_hist_o, tr_hist_n)
        jp["oran_ookla_ndt"] = np.exp(jp["log_ratio_median"])
        jc["oran_ookla_ndt"] = np.exp(jc["log_ratio_median"])
        ctx.table(jp, f"rq2_ookla_vs_ndt_provinces_{scope.replace('+', '_')}")
        ctx.table(jc, f"rq2_ookla_vs_ndt_countries_{scope.replace('+', '_')}")
    # rural/urban ratio under each method (ecological regression on province urban share)
    cells8 = ctx.load("population_h3_r8_tr")
    share = sj.province_urban_share(cells8.assign(region_code=cells8["il_kodu"].map(lambda x: pv.iso_code(int(x)) if pd.notna(x) else None)),
                                    "region_code", "population", "urban_rural")
    jp = reports["fixed"][0].merge(share, on="region_code", how="left")
    eco_o = md.ecological_rural_urban_ratio(jp, "median_mbps_ookla", n_boot=1000)
    eco_n = md.ecological_rural_urban_ratio(jp, "median_mbps_ndt", n_boot=1000)
    tq = t[(t["country_code"] == "TR") & (t["net_type"] == "fixed") & (t["tile_pop"] > 0)]
    direct = unc.bootstrap_gap(tq, "download_mbps", "tests", n_boot=500, cluster_col="block")
    out["rural_urban_ratio_by_method"] = {"ookla_ecological": eco_o, "ndt_ecological": eco_n,
                                          "ookla_direct_test_weighted": direct,
                                          "difference_ookla_minus_ndt": eco_o["ratio_rural_urban"] - eco_n["ratio_rural_urban"]}
    ctx.table(jp, "rq2_provinces_with_urban_share")
    ctx.store["methods"] = reports
    ctx.store["mlab_prov"] = ndt[ndt["region_code"] != "ALL"]
    ctx.metrics["rq2"] = out
    log.info("RQ2: Ookla/NDT median ratio x%.2f (provinces), KS pooled D=%.2f", np.exp(out["fixed"]["bland_altman_province"]["bias"]),
             out["fixed"]["ks_tr_pooled"]["ks_d"])


def _cell_features(ctx: Ctx, cells: pd.DataFrame) -> pd.DataFrame:
    stack = ctx.store["stack"]
    f = stack.sample_cells(cells["h3"].tolist(), smooth=3)
    out = cells.reset_index(drop=True).copy()
    out["log_pop"] = np.log(out["population"].clip(lower=1))
    out["log_pop_density"] = np.log(out["pop_density"].clip(lower=0.1))
    out["log_ntl"] = np.log1p(f["ntl"].fillna(0).clip(lower=0).to_numpy() / 1000.0)
    out["log_road"] = np.log1p(f["road"].fillna(0).to_numpy() * 10)
    out["elev_km"] = f["elev"].fillna(0).clip(lower=0).to_numpy() / 1000.0
    out["slope"] = f["slope"].fillna(0).to_numpy()
    out["urban"] = (out["urban_rural"] == "Kentsel").astype(int)
    lat, lon = h3_to_latlng(out["h3"])
    out["lat"], out["lon"] = lat, lon
    return out


def _cells_with_speed(ctx: Ctx, cells: pd.DataFrame, agg: pd.DataFrame, quarter: str, min_pop: float = 5.0) -> pd.DataFrame:
    a = agg[(agg["year_quarter"] == quarter) & (agg["net_type"] == "fixed")][["h3", "tests", "devices", "log_speed", "speed_mbps"]]
    if a["h3"].duplicated().any():   # border cells aggregated once per country -> merge test-weighted
        a = a.assign(_lt=a["log_speed"] * a["tests"]).groupby("h3", as_index=False).agg(
            tests=("tests", "sum"), devices=("devices", "sum"), _lt=("_lt", "sum"))
        a["log_speed"] = a["_lt"] / a["tests"]
        a["speed_mbps"] = np.exp(a["log_speed"])
        a = a.drop(columns="_lt")
    d = cells[cells["population"] >= min_pop].merge(a, on="h3", how="left")
    d["tests"] = d["tests"].fillna(0).astype(int)
    d["devices"] = d["devices"].fillna(0).astype(int)
    d["observed"] = (d["tests"] > 0).astype(int)
    return _cell_features(ctx, d)


def step_selection(ctx: Ctx) -> None:
    agg7 = ctx.store.get("agg7") if "agg7" in ctx.store else ctx.load("h3_r7_speed_flat")
    cells7 = ctx.load("population_h3_r7")
    B = ctx.cfg["models"]["selection"]["bootstrap"]
    res_all: dict[str, Any] = {}
    for scope, filt in (("TR", lambda d: d["country_code"] == "TR"), (f"Bölge ({len(ctx.countries)} ülke)", lambda d: d["country_code"].notna())):
        runs = [(ctx.latest, B)] + ([(ctx.join_q, max(B // 2, 50))] if scope == "TR" and ctx.join_q != ctx.latest else [])
        for q, nb in runs:
            d = _cells_with_speed(ctx, cells7[filt(cells7)], agg7, q)
            r = selection_bias.analyse_selection(d, n_boot=nb, seed=3)
            key = f"{scope} {q}"
            r.table.insert(0, "kapsam", key)
            res_all[key] = {"table": r.table.to_dict("records"), "heckman": r.heckman, "propensity_auc": r.propensity_auc,
                            "frustration": r.frustration, "n_cells": len(d), "observed_share": float(d["observed"].mean()),
                            "observed_share_rural": float(d.loc[d["urban"] == 0, "observed"].mean()),
                            "observed_share_urban": float(d.loc[d["urban"] == 1, "observed"].mean()),
                            "aipw": r.aipw,
                            "sensitivity": {k: v for k, v in r.sensitivity.items() if not k.endswith("_table")}}
            ctx.table(r.table, f"selection_bias_{scope.split()[0]}_{q}")
            ctx.table(r.sensitivity["delta_table"], f"sensitivity_delta_{scope.split()[0]}_{q}")
            ctx.table(r.sensitivity["rho_table"], f"sensitivity_rho_{scope.split()[0]}_{q}")
            if scope == "TR" and q == ctx.latest:
                ctx.store["selection_tr"] = r
                ctx.parquet(r.cell_predictions, "selection_cell_predictions_tr")
    ctx.metrics["selection_bias"] = res_all


def step_ml(ctx: Ctx) -> None:
    from src.utils.spark_session import get_spark

    agg7 = ctx.store.get("agg7") if "agg7" in ctx.store else ctx.load("h3_r7_speed_flat")
    d = _cells_with_speed(ctx, ctx.load("population_h3_r7"), agg7, ctx.latest)
    spark = get_spark("local" if ctx.mode == "sample" else "cluster")
    res = mllib_regressor.train_mllib(spark, d, ctx.cfg)
    ctx.parquet(res.pop("predictions"), "mllib_holdout_predictions")
    ctx.store["ml_models"] = res.pop("_models")
    ctx.store["ml_test_features"] = res.pop("_test_features")
    res.pop("_train_features")
    ctx.store["ml"] = res
    ctx.metrics["mllib"] = res


def step_cnn(ctx: Ctx) -> None:
    agg8 = ctx.store.get("agg8") if "agg8" in ctx.store else ctx.load("h3_r8_speed_tr")
    cells8 = ctx.load("population_h3_r8_tr")
    d = _cells_with_speed(ctx, cells8, agg8, ctx.latest, min_pop=10.0)
    obs = d[d["observed"] == 1]
    zero = d[d["observed"] == 0][["h3", "lat", "lon", "population", "il_kodu", "urban_rural"]]
    res = cnn_blindspot.run_blindspot(ctx.store["stack"], obs, zero, ctx.cfg, seed=ctx.cfg["models"]["seed"],
                                      max_train=int(ctx.cfg["models"]["cnn"].get("max_train", 60000)))
    preds = res.pop("predictions")
    ctx.parquet(preds, "cnn_blindspot_predictions_tr")
    ctx.parquet(res.pop("oof"), "cnn_oof_tr")
    ctx.paths.models.mkdir(parents=True, exist_ok=True)
    import torch
    ctx.store["cnn_model"] = res.pop("model")
    ctx.store["cnn_scaler"] = res.pop("scaler")
    torch.save(ctx.store["cnn_model"].state_dict(), ctx.paths.models / "cnn_blindspot.pt")
    ctx.store["cnn_obs_full"] = obs[["h3", "lat", "lon", "urban", "tests", "log_speed", "speed_mbps"]].reset_index(drop=True)
    np.savez(ctx.paths.models / "cnn_scaler.npz", mean=ctx.store["cnn_scaler"].mean, std=ctx.store["cnn_scaler"].std)
    ctx.parquet(ctx.store["cnn_obs_full"], "cnn_observed_cells_tr")
    pz = preds
    res["blindspot_summary"] = {
        "zero_test_population": float(pz["population"].sum()),
        "zero_test_pop_share": float(pz["population"].sum() / d["population"].sum()),
        "pred_median_mbps_rural": float(pz.loc[pz["urban_rural"] == "Kırsal", "pred_mbps"].median()),
        "pred_median_mbps_urban": float(pz.loc[pz["urban_rural"] == "Kentsel", "pred_mbps"].median()),
        "observed_median_mbps": float(obs["speed_mbps"].median())}
    ctx.store["cnn"] = res
    ctx.store["cnn_obs"] = obs[["h3", "speed_mbps"]].rename(columns={"speed_mbps": "fixed_mbps"})
    ctx.store["cnn_pred"] = preds
    ctx.metrics["cnn"] = res


def step_turkey(ctx: Ctx) -> None:
    tiles = _tiles(ctx)
    q = ctx.latest
    ttr = tiles[(tiles["country_code"] == "TR") & (tiles["year_quarter"] == q)].dropna(subset=["il_kodu"])
    agg8 = ctx.store.get("agg8") if "agg8" in ctx.store else ctx.load("h3_r8_speed_tr")
    cells8 = ctx.load("population_h3_r8_tr")
    fx = agg8[(agg8["year_quarter"] == q) & (agg8["net_type"] == "fixed")][["h3", "tests", "speed_mbps"]]
    c8 = cells8[cells8["population"] >= 10].merge(fx.rename(columns={"tests": "fixed_tests", "speed_mbps": "fixed_mbps"}),
                                                  on="h3", how="left").dropna(subset=["il_kodu"])
    prov = ti.ookla_province_metrics(ttr, c8)
    tr_cfg = load_yaml("turkey_sources.yaml")
    gdf = ctx.store["provinces"]
    btk = ti.load_btk(tr_cfg, ctx.paths.raw, tr_cfg["btk"]["bulletin_year"], gdf.set_index("il_kodu")["area_km2"])
    if ctx.manifest is not None:
        ctx.manifest.add_file("turkey/btk_il_bulteni", tr_cfg["btk"]["title_bulletin"],
                              ctx.paths.raw / "turkey" / "btk_il_bulteni.xlsx", tr_cfg["btk"]["xlsx_url"], "btk",
                              rows_raw=81, rows_clean=int(btk["sabit_genisbant"].notna().sum()),
                              notes=f"sheet 'İl Bazlı Veri', year {int(btk['btk_yil'].iloc[0])}")
    pixels_tr = ctx.store.get("pixels_tr")
    if pixels_tr is None:
        step_population(ctx)
        pixels_tr = ctx.store["pixels_tr"]
    rural = ti.load_rural_share(tr_cfg, pixels_tr.dropna(subset=["il_kodu"]), PROJECT_ROOT)
    mlab_prov = ctx.store.get("mlab_prov")
    if mlab_prov is None and (ctx.paths.processed / "mlab_ndt_quarter.parquet").exists():
        n = ctx.load("mlab_ndt_quarter")
        mlab_prov = n[n["region_code"] != "ALL"]
    master = ti.integrate(prov, btk, rural, mlab_prov)
    scored, meta = ddi.compute_tr_ddi(master)
    master = master.merge(scored, on="il_kodu", how="left")
    corr = bc.correlation_table(master, "tr_ddi", ["sabit_genisbant_100", "fiber_abone_100", "fiber_payi", "xdsl_payi",
                                                   "fiber_km_10bin_kisi", "fiber_km_100km2", "mobil_genisbant_100"])
    corr_speed = bc.correlation_table(master, "fixed_pop_w_mbps", ["sabit_genisbant_100", "fiber_payi", "fiber_km_10bin_kisi"])
    g = gdf.merge(master, on=["il_kodu"], how="left", suffixes=("", "_m"))
    W, ids = bc.queen_weights(g)
    moran = bc.morans_i(g["tr_ddi"].to_numpy(), W, permutations=9999)
    moran_gap = bc.morans_i(g["fixed_kir_kent_orani"].fillna(g["fixed_kir_kent_orani"].median()).to_numpy(), W, permutations=9999)
    lisa = bc.local_morans(g["tr_ddi"].to_numpy(), W, permutations=9999)
    g = pd.concat([g.reset_index(drop=True), lisa], axis=1)
    lm = bc.last_mile_bottlenecks(g.drop(columns="geometry"))
    g["btk_altyapi_endeksi"] = lm["btk_altyapi_endeksi"].to_numpy()
    g["ddi_artik_z"] = lm["ddi_artik_z"].to_numpy()
    g["son_km_darbogazi"] = lm["son_km_darbogazi"].to_numpy()
    out_cols = [c for c in g.columns if c != "geometry"]
    ctx.table(g[out_cols], "turkey_province_master_tr_ddi")
    ctx.table(corr, "turkey_btk_consistency_correlations")
    ctx.table(corr_speed, "turkey_speed_vs_btk_correlations")
    ctx.parquet(pd.DataFrame(g[out_cols]), "turkey_province_master")
    g.to_file(ctx.paths.maps / "turkey_provinces_tr_ddi.geojson", driver="GeoJSON")
    ctx.store["tr_gdf"] = g
    ctx.store["tr_corr"] = corr
    ctx.metrics["turkey"] = {
        "quarter": q, "ddi_meta": meta, "moran_tr_ddi": moran, "moran_fixed_rural_urban_ratio": moran_gap,
        "lisa_counts": g["lisa"].value_counts().to_dict(), "correlations": corr.to_dict("records"),
        "speed_vs_btk": corr_speed.to_dict("records"),
        "last_mile_provinces": g.loc[g["son_km_darbogazi"], "il_adi"].tolist(),
        "top10_ddi": g.nlargest(10, "tr_ddi")[["il_adi", "tr_ddi"]].to_dict("records"),
        "bottom5_ddi": g.nsmallest(5, "tr_ddi")[["il_adi", "tr_ddi"]].to_dict("records"),
        "rural_share_source": str(master["rural_share_source"].iloc[0]), "btk_source": str(master["btk_source"].iloc[0])}


def step_panel(ctx: Ctx) -> None:
    """Longitudinal layer 2019Q1..latest: live bbox fetch per quarter, EB, rural/urban ratio with CI, Gini/Theil,
    province panel for Türkiye, then trend / sigma / beta convergence tests."""
    from src.spatial.inequality_metrics import gini, theil_decomposition

    pcfg = ctx.cfg["panel"]
    quarters = resolve_quarters(ctx.cfg, "panel")
    ing = OoklaS3Ingestor.from_config(ctx.cfg, ctx.paths.raw)
    countries = ctx.store["countries"][ctx.store["countries"]["country_code"].isin(pcfg["countries"])]
    from src.etl.live_s3 import prefetch

    t0 = time.time()
    got = prefetch([(nt, q) for q in quarters for nt in pcfg["net_types"]], ctx.bbox, ing.cache_dir, ctx.manifest,
                   workers=int(pcfg.get("workers", 4)))
    failed = sorted(k for k, v in got.items() if v < 0)
    log.info("Panel prefetch: %d objects, %d rows in %.1f min, %d failed", len(got),
             sum(v for v in got.values() if v > 0), (time.time() - t0) / 60, len(failed))
    rows, prov_rows = [], []
    skipped: list[str] = []
    for q in quarters:
        for nt in pcfg["net_types"]:
            try:
                t = ing.read_bbox(nt, q, ctx.bbox, manifest=ctx.manifest)
            except Exception as err:  # noqa: BLE001 - network failure after all retries: skip and report
                log.error("Panel: skipping %s %s after repeated S3 failures: %s", nt, q, str(err)[:160])
                skipped.append(f"{nt}/{q}")
                continue
            t = wp.attach_population(t, ctx.store["surface"])
            t["country_code"] = assign_polygons(t["lon"].to_numpy(), t["lat"].to_numpy(), countries,
                                                ["country_code"])["country_code"].to_numpy()
            t = t.dropna(subset=["country_code"])
            t["block"] = h3_parent(t["h3_r7"], ctx.cfg["h3"]["block_res"])
            t = unc.empirical_bayes_shrink(t, group_cols=("country_code", "urban_rural"))
            t = t[t["tile_pop"] > 0]
            for cc, d in t.groupby("country_code"):
                nb = d.groupby("urban_rural")["block"].nunique()
                if (d["urban_rural"] == "Kırsal").sum() < 50 or (d["urban_rural"] == "Kentsel").sum() < 50 or nb.min() < 5:
                    continue
                g = unc.bootstrap_gap(d, "eb_mbps", "tile_pop", n_boot=300, cluster_col="block", seed=1)
                dec = theil_decomposition(d["eb_mbps"], d["tile_pop"], d["urban_rural"])
                r, u = d[d["urban_rural"] == "Kırsal"], d[d["urban_rural"] == "Kentsel"]
                rows.append({"country_code": cc, "net_type": nt, "year_quarter": q, "n_tiles": len(d),
                             "tests": int(d["tests"].sum()),
                             "kirsal_mbps": float(np.average(r["eb_mbps"], weights=r["tile_pop"])),
                             "kentsel_mbps": float(np.average(u["eb_mbps"], weights=u["tile_pop"])),
                             "oran": g["ratio"], "oran_ci_low": g["ci_low"], "oran_ci_high": g["ci_high"],
                             "gini": gini(d["eb_mbps"], d["tile_pop"]), "theil": dec["theil_total"],
                             "theil_between_share": dec["between_share"]})
            tr = t[t["country_code"] == "TR"]
            if len(tr):
                il = assign_polygons(tr["lon"].to_numpy(), tr["lat"].to_numpy(), ctx.store["provinces"], ["il_kodu"])
                tr = tr.assign(il_kodu=il["il_kodu"].to_numpy()).dropna(subset=["il_kodu"])
                for k, d in tr.groupby("il_kodu"):
                    rec = {"il_kodu": int(k), "net_type": nt, "year_quarter": q,
                           "genel_mbps": float(np.average(d["eb_mbps"], weights=d["tile_pop"]))}
                    for cls, lab in (("Kırsal", "kirsal_mbps"), ("Kentsel", "kentsel_mbps")):
                        s_ = d[d["urban_rural"] == cls]
                        rec[lab] = float(np.average(s_["eb_mbps"], weights=s_["tile_pop"])) if len(s_) >= 5 else np.nan
                    prov_rows.append(rec)
        log.info("Panel %s done (%d country rows so far)", q, len(rows))
    panel = convergence.panel_long([pd.DataFrame(rows)])
    prov = pd.DataFrame(prov_rows)
    conv = convergence.country_convergence(panel)
    pf = prov[prov["net_type"] == "fixed"]
    sig_r, sig_r_tr = convergence.sigma_convergence(pf, "kirsal_mbps")
    sig_g, sig_g_tr = convergence.sigma_convergence(pf, "genel_mbps")
    beta_r = convergence.beta_convergence(pf, "kirsal_mbps", quarters[0], quarters[-1])
    beta_g = convergence.beta_convergence(pf, "genel_mbps", quarters[0], quarters[-1])
    ctx.table(panel, "panel_country_rural_urban_ratio")
    ctx.table(prov, "panel_turkey_provinces")
    ctx.table(conv, "panel_convergence_tests")
    ctx.table(sig_r.merge(sig_g, on="year_quarter", suffixes=("_kirsal", "_genel")), "panel_sigma_convergence_tr")
    ctx.store["panel"], ctx.store["panel_prov"] = panel, prov
    ctx.store["panel_sigma"] = (sig_r, sig_g)
    ctx.metrics["panel"] = {"quarters": [quarters[0], quarters[-1]], "n_quarters": len(quarters),
                            "skipped_objects": skipped,
                            "countries": pcfg["countries"], "convergence": conv.to_dict("records"),
                            "sigma_convergence_tr_fixed": {"kirsal": sig_r_tr, "genel": sig_g_tr},
                            "beta_convergence_tr_fixed": {"kirsal": beta_r, "genel": beta_g}}
    log.info("Panel: %d country-quarter rows, %d province rows", len(panel), len(prov))


def step_xai(ctx: Ctx) -> None:
    """SHAP for MLlib GBT/RF, saliency + Grad-CAM for the CNN, and rural/urban error slices (model card)."""
    from pyspark.ml.linalg import Vectors

    out: dict[str, Any] = {}
    if "ml_models" in ctx.store:
        feats = ctx.metrics["mllib"]["features"]
        Xte = ctx.store["ml_test_features"]
        for name, stage in ctx.store["ml_models"].items():
            res = xai.shap_mllib(stage, Xte, feats, max_rows=3000, seed=ctx.cfg["models"]["seed"])
            chk = res["X"].iloc[:200]
            direct = np.array([stage.predict(Vectors.dense(row)) for row in chk.to_numpy(float)])
            add_err = float(np.max(np.abs(res["reconstruction"][:200] - direct)))
            sl = xai.shap_slices(res, Xte["urban"])
            key = "GBT" if name.startswith("GBT") else "RF"
            ctx.table(sl.reset_index(names="feature"), f"xai_shap_slices_{key}")
            # the flag gets its own column: 'urban' is also a feature, and assign() would overwrite its SHAP values
            ctx.parquet(res["values"].assign(urban_flag=Xte["urban"].reindex(res["values"].index).to_numpy()),
                        f"xai_shap_values_{key}")
            out[f"shap_{key}"] = {"n_explained": len(res["X"]), "base_value_log": res["base_value"],
                                  "base_value_mbps": float(np.exp(res["base_value"])), "additivity_max_abs_err": add_err,
                                  "mean_abs": res["mean_abs"].round(5).to_dict(),
                                  "signed_mean_rural": sl["Kırsal"].round(5).to_dict(),
                                  "signed_mean_urban": sl["Kentsel"].round(5).to_dict()}
            if key == "GBT":
                ctx.store["shap_gbt"] = (res, sl)
        hp = ctx.load("mllib_holdout_predictions")
        out["error_slices_mllib"] = {}
        for name in ("GBTRegressor", "RandomForestRegressor"):
            es = xai.error_slices(hp["log_speed"].to_numpy(float), hp[f"pred_{name}"].to_numpy(float),
                                  hp["urban"].to_numpy(int), hp["tests"].to_numpy(int))
            ctx.table(es, f"model_card_error_slices_{name}")
            out["error_slices_mllib"][name] = es.to_dict("records")
    if "cnn_model" not in ctx.store and (ctx.paths.models / "cnn_blindspot.pt").exists():
        import torch

        m_ = cnn_blindspot.BlindSpotCNN()
        m_.load_state_dict(torch.load(ctx.paths.models / "cnn_blindspot.pt"))
        z = np.load(ctx.paths.models / "cnn_scaler.npz")
        ctx.store["cnn_model"], ctx.store["cnn_scaler"] = m_, cnn_blindspot.PatchScaler(z["mean"], z["std"])
        ctx.store["cnn_obs_full"] = ctx.load("cnn_observed_cells_tr")
        log.info("XAI: CNN loaded from outputs/models (standalone --steps xai)")
    if "cnn_model" in ctx.store:
        model, scaler, obs = ctx.store["cnn_model"], ctx.store["cnn_scaler"], ctx.store["cnn_obs_full"]
        sub = pd.concat([g.sample(min(len(g), 2000), random_state=1) for _, g in obs.groupby("urban")])
        X = ctx.store["stack"].patches(sub["lon"].to_numpy(), sub["lat"].to_numpy(), ctx.cfg["models"]["cnn"]["patch"])
        sal = xai.saliency_channels(model, scaler, X)
        summ = xai.cnn_attribution_summary(sal, sub["urban"].to_numpy())
        cams = np.concatenate([xai.grad_cam(model, scaler, X[i:i + 512]) for i in range(0, len(X), 512)])
        u = sub["urban"].to_numpy()
        ctx.table(summ.reset_index(names="kanal"), "xai_cnn_channel_attribution")
        pred = cnn_blindspot.predict_cnn(model, scaler, X)
        pick = []
        ok_cam = xai.informative(cams)
        for urb in (0, 1):
            idx = np.flatnonzero((u == urb) & ok_cam)
            order = idx[np.argsort(pred[idx])]
            pick += [order[int(len(order) * f)] for f in (0.1, 0.5, 0.9)]
        ctx.store["cnn_xai_examples"] = {"X": X[pick], "cams": cams[pick], "pred": pred[pick],
                                         "obs": sub["speed_mbps"].to_numpy()[pick], "urban": u[pick]}
        np.savez_compressed(ctx.paths.processed / "xai_cnn_examples.npz", **ctx.store["cnn_xai_examples"])
        oof = ctx.load("cnn_oof_tr").merge(obs[["h3", "urban", "tests"]], on="h3", how="left")
        es = xai.error_slices(oof["y"].to_numpy(float), oof["oof_spatial"].to_numpy(float), oof["urban"].to_numpy(int),
                              oof["tests"].to_numpy(int))
        ctx.table(es, "model_card_error_slices_CNN")
        ctx.store["cnn_attr"] = summ
        out["cnn"] = {"n_explained": int(len(X)), "channel_attribution": summ.round(4).to_dict(),
                      "gradcam_centre_focus_rural": xai.centre_focus(cams[u == 0]),
                      "gradcam_centre_focus_urban": xai.centre_focus(cams[u == 1]),
                      "gradcam_zero_map_share_rural": float(1 - ok_cam[u == 0].mean()),
                      "gradcam_zero_map_share_urban": float(1 - ok_cam[u == 1].mean()),
                      "error_slices_spatial_cv": es.to_dict("records")}
    ctx.metrics["xai"] = out


def _restore_from_disk(ctx: Ctx) -> None:
    """Let ``--steps figures`` re-draw every chart from saved outputs without re-running the models."""
    import json

    import geopandas as gpd

    from src.models.selection_bias import SelectionAnalysis

    for mpath in (ctx.paths.outputs / f"metrics_{ctx.mode}_partial.json", ctx.paths.outputs / f"metrics_{ctx.mode}.json"):
        if mpath.exists():   # partial = checkpoint of the latest (possibly interrupted) full run, preferred
            saved = json.loads(mpath.read_text(encoding="utf-8"))
            for k, v in saved.items():
                if k == "timings_s" and isinstance(v, dict):
                    for step, sec in v.items():
                        ctx.metrics.setdefault("timings_s", {}).setdefault(step, sec)
                elif k != "_license":
                    ctx.metrics.setdefault(k, v)
    T = ctx.paths.tables
    if "methods" not in ctx.store and (T / "rq2_ookla_vs_ndt_provinces_fixed.csv").exists() and "rq2" in ctx.metrics:
        jp = pd.read_csv(T / "rq2_ookla_vs_ndt_provinces_fixed.csv")
        ho = jp[[f"hist_{i}_ookla" for i in range(8)]].sum().to_numpy()
        hn = jp[[f"hist_{i}_ndt" for i in range(8)]].sum().to_numpy()
        ctx.store["methods"] = {"fixed": (jp, None, ho, hn)}
    if "selection_tr" not in ctx.store and (T / f"selection_bias_TR_{ctx.latest}.csv").exists():
        ctx.store["selection_tr"] = SelectionAnalysis(
            pd.read_csv(T / f"selection_bias_TR_{ctx.latest}.csv").drop(columns=["kapsam"], errors="ignore"), {}, float("nan"), {},
            ctx.load("selection_cell_predictions_tr"))
    if "ml" not in ctx.store and "mllib" in ctx.metrics:
        ctx.store["ml"] = ctx.metrics["mllib"]
    if "cnn" not in ctx.store and "cnn" in ctx.metrics:
        ctx.store["cnn"] = ctx.metrics["cnn"]
        pred = ctx.load("cnn_blindspot_predictions_tr")
        # the cells step_cnn mapped (populated cells, min_pop filter applied), not every tested cell in agg8
        obs = ctx.load("cnn_observed_cells_tr")[["h3", "speed_mbps"]]
        ctx.store["cnn_pred"], ctx.store["cnn_obs"] = pred, obs.rename(columns={"speed_mbps": "fixed_mbps"})
    if "shap_gbt" not in ctx.store and (T / "xai_shap_slices_GBT.csv").exists():
        # The slices table holds mean |SHAP| for every feature. Older values parquets do not: their 'urban'
        # column is the urban flag written over that feature's SHAP values, so 'urban' would drop out.
        sl = pd.read_csv(T / "xai_shap_slices_GBT.csv").set_index("feature")
        ctx.store["shap_gbt"] = ({"mean_abs": sl["mean_abs"].sort_values(ascending=False)}, sl)
    if "cnn_xai_examples" not in ctx.store and (ctx.paths.processed / "xai_cnn_examples.npz").exists():
        z = np.load(ctx.paths.processed / "xai_cnn_examples.npz")
        ctx.store["cnn_xai_examples"] = {k: z[k] for k in z.files}
        ctx.store["cnn_attr"] = pd.read_csv(T / "xai_cnn_channel_attribution.csv").set_index("kanal")
    gj = ctx.paths.maps / "turkey_provinces_tr_ddi.geojson"
    if "tr_gdf" not in ctx.store and gj.exists():
        ctx.store["tr_gdf"] = gpd.read_file(gj)
        ctx.store["tr_corr"] = pd.read_csv(T / "turkey_btk_consistency_correlations.csv")


def step_figures(ctx: Ctx) -> None:
    from src.visualization import bias_plots as bp
    from src.visualization import global_maps as gm
    from src.visualization import turkey_dashboard as td

    F, M = ctx.paths.figures, ctx.paths.maps
    _restore_from_disk(ctx)
    names = ctx.metrics.get("country_names", {})
    countries = ctx.store["countries_all"].cx[ctx.bbox[0]:ctx.bbox[2], ctx.bbox[1]:ctx.bbox[3]]
    agg7 = ctx.store.get("agg7") if "agg7" in ctx.store else ctx.load("h3_r7_speed_flat")
    a = agg7[(agg7["year_quarter"] == ctx.latest) & (agg7["net_type"] == "fixed")].copy()
    a["speed_plot"] = a["speed_pop_w"].fillna(a["speed_mbps"])
    gm.h3_speed_map(a.rename(columns={"h3": "h3"}), "speed_plot", F / "01_bolge_h3_sabit_hiz",
                    f"Sabit genişbant indirme hızı, H3 res-7 ({ctx.latest})", countries, ctx.bbox)
    tiles = _tiles(ctx)
    cu = unc.cell_uncertainty(tiles[(tiles["year_quarter"] == ctx.latest) & (tiles["net_type"] == "fixed")], "h3_r7") \
        .rename(columns={"h3_r7": "h3"})
    gm.uncertainty_map(cu, F / "02_belirsizlik_haritasi", countries, ctx.bbox)
    rq1 = ctx.store.get("rq1")
    if rq1 is None:
        rq1 = pd.read_csv(ctx.paths.tables / "rq1_country_rural_urban_gap.csv")
    for nt in ("fixed", "mobile"):
        gm.country_gap_chart(rq1, F / f"03_ulke_kir_kent_ucurumu_{nt}", nt, ctx.latest, names)
    iq = ctx.store.get("ineq")
    if iq is None:
        iq = pd.read_csv(ctx.paths.tables / "inequality_gini_theil.csv")
    gm.inequality_chart(iq[(iq["net_type"] == "fixed") & (iq["year_quarter"] == ctx.latest)], F / "04_esitsizlik_gini_theil", names)
    t = tiles[(tiles["country_code"] == "TR") & (tiles["net_type"] == "fixed") & (tiles["year_quarter"] == ctx.latest) & (tiles["tile_pop"] > 0)]
    curves = {"Kırsal": ineq.lorenz_curve(t.loc[t["urban_rural"] == "Kırsal", "eb_mbps"], t.loc[t["urban_rural"] == "Kırsal", "tile_pop"]),
              "Kentsel": ineq.lorenz_curve(t.loc[t["urban_rural"] == "Kentsel", "eb_mbps"], t.loc[t["urban_rural"] == "Kentsel", "tile_pop"])}
    gm.lorenz_chart(curves, F / "05_turkiye_lorenz", f"Türkiye sabit hız Lorenz eğrileri ({ctx.latest})")
    gm.folium_speed_map(a[a["country_code"] == "TR"].assign(speed_plot=lambda x: x["speed_plot"].round(1)), "speed_plot",
                        M / "turkiye_h3_sabit_hiz_interaktif.html", extra_cols=("tests",))
    # RQ2
    if "methods" in ctx.store:
        jp, jc, ho, hn = ctx.store["methods"]["fixed"]
        rq2 = ctx.metrics["rq2"]["fixed"]
        bp.bland_altman_chart(jp, rq2["bland_altman_province"], F / "06_bland_altman_iller",
                              f"Ookla ve M-Lab NDT uyumu: {len(jp)} il ({ctx.join_q}, medyan hız; ≥30 test/yöntem)")
        bp.distribution_chart(ho, hn, F / "07_ookla_ndt_dagilim", f"Hız dağılımları: Ookla ve M-Lab NDT, Türkiye ({ctx.join_q})",
                              rq2["ks_tr_pooled"], rq2["wasserstein_tr_pooled_log10"])
    # selection
    if "selection_tr" in ctx.store:
        r = ctx.store["selection_tr"]
        bp.debiasing_chart(r.table, F / "08_secim_yanliligi_duzeltme",
                           f"“Kırsalda internet yavaş”: naif ve yanlılıktan arındırılmış tahminler (Türkiye, {ctx.latest})")
        bp.propensity_chart(r.cell_predictions, F / "09_propensity_dagilimi")
    if "ml" in ctx.store:
        ml = ctx.store["ml"]
        bp.feature_importance_chart(ml["GBTRegressor"]["feature_importance"], F / "10_mllib_oznitelik_onemi",
                                    "MLlib GBT: öznitelik önemi (H3 res-7)")
    if "cnn" in ctx.store and "ml" in ctx.store:
        ml, c = ctx.store["ml"], ctx.store["cnn"]
        rows = pd.DataFrame([
            {"model": "Ortalama (taban çizgisi)", "r2_log": ml["baseline_mean"]["r2_log"]},
            {"model": "MLlib RandomForest (uzamsal blok)", "r2_log": ml["RandomForestRegressor"]["metrics"]["r2_log"]},
            {"model": "MLlib GBT (uzamsal blok)", "r2_log": ml["GBTRegressor"]["metrics"]["r2_log"]},
            {"model": "CNN res-8 (uzamsal blok CV)", "r2_log": c["spatial_cv"]["overall"]["r2_log"]},
            {"model": "CNN res-8 (rastgele CV, sızıntılı)", "r2_log": c["random_cv"]["overall"]["r2_log"]}])
        bp.cv_comparison_chart(rows, F / "11_model_dogrulama", "Model başarımı: uzamsal blok CV ve rastgele CV")
    # Türkiye
    if "tr_gdf" in ctx.store:
        g = ctx.store["tr_gdf"]
        td.ddi_choropleth(g, F / "12_tr_ddi_haritasi")
        moran = ctx.metrics["turkey"]["moran_tr_ddi"]
        td.lisa_map(g, F / "13_tr_ddi_lisa", f"TR-DDI yerel Moran kümeleri (Global I = {moran['I']:.2f}; p = {moran['p_sim']:.4f})")
        corr = ctx.store["tr_corr"]
        cr = corr[corr["btk_gosterge"] == "sabit_genisbant_100"].iloc[0]
        lm = g.drop(columns="geometry")
        rho = float(np.corrcoef(lm["btk_altyapi_endeksi"].rank(), lm["tr_ddi"].rank())[0, 1])
        from scipy import stats
        td.ddi_vs_btk_scatter(lm, F / "14_tr_ddi_btk_altyapi", rho, float(stats.spearmanr(lm["btk_altyapi_endeksi"], lm["tr_ddi"]).pvalue))
        td.province_gap_bars(lm, F / "15_il_kir_kent_ucurumu")
        td.plotly_dashboard(g, lm, M / "turkiye_dijital_ucurum_panosu.html")
        ctx.metrics.setdefault("turkey", {})["btk_infra_spearman"] = rho
        del cr
    if "cnn_pred" in ctx.store:
        td.blindspot_map(ctx.store["cnn_pred"], ctx.store["cnn_obs"], ctx.store["provinces"], F / "16_kor_nokta_cnn")
    # ---- new academic layers
    T = ctx.paths.tables
    dpath, rpath = T / f"sensitivity_delta_TR_{ctx.latest}.csv", T / f"sensitivity_rho_TR_{ctx.latest}.csv"
    if dpath.exists() and rpath.exists():
        sens = ctx.metrics.get("selection_bias", {}).get(f"TR {ctx.latest}", {}).get("sensitivity", {})
        naive = next((r["oran_kirsal_kentsel"] for r in ctx.metrics.get("selection_bias", {}).get(f"TR {ctx.latest}", {})
                      .get("table", []) if r["yontem"].startswith("Naif")), None)
        bp.sensitivity_chart(pd.read_csv(dpath), pd.read_csv(rpath), sens.get("tipping_delta_log"),
                             F / "17_duyarlilik_analizi", naive)
    if "shap_gbt" in ctx.store:
        res, sl = ctx.store["shap_gbt"]
        bp.shap_chart(res["mean_abs"], sl, F / "18_shap_mllib")
    if "cnn_xai_examples" in ctx.store:
        bp.cnn_xai_chart(ctx.store["cnn_attr"], ctx.store["cnn_xai_examples"], F / "19_cnn_saliency_gradcam")
    pan = ctx.store.get("panel")
    if pan is None and (T / "panel_country_rural_urban_ratio.csv").exists():
        pan = pd.read_csv(T / "panel_country_rural_urban_ratio.csv")
        ctx.store["panel_prov"] = pd.read_csv(T / "panel_turkey_provinces.csv")
        sg = pd.read_csv(T / "panel_sigma_convergence_tr.csv")
        ctx.store["panel_sigma"] = (sg[["year_quarter", "sd_log_kirsal"]].rename(columns={"sd_log_kirsal": "sd_log"}),
                                    sg[["year_quarter", "sd_log_genel"]].rename(columns={"sd_log_genel": "sd_log"}))
    if pan is not None and len(pan):
        gm.panel_ratio_chart(pan, F / "20_panel_kir_kent_orani", names)
        gm.panel_speed_chart(pan, F / "21_panel_turkiye_hiz")
        pm = ctx.metrics.get("panel", {})
        q0, q1 = pm.get("quarters", [None, None])
        beta = pm.get("beta_convergence_tr_fixed", {}).get("kirsal")
        if beta and q0:
            gm.convergence_chart(*ctx.store["panel_sigma"], ctx.store["panel_prov"], q0, q1, beta,
                                 F / "22_yakinsama_sigma_beta")


def step_finalize(ctx: Ctx) -> None:
    lg.write_json(ctx.metrics, ctx.paths.outputs / f"metrics_{ctx.mode}.json")
    canva = ctx.paths.canva_assets
    canva.mkdir(parents=True, exist_ok=True)
    for p in sorted(ctx.paths.figures.glob("*.png")):
        shutil.copy2(p, canva / p.name)
    n = lg.stamp_tree([ctx.paths.outputs, canva])
    rep = lg.audit([ctx.paths.outputs, canva])
    ctx.metrics["license_audit"] = {"files": len(rep), "unstamped": int((~rep["stamped"]).sum()), "newly_stamped": n}
    lg.write_json(ctx.metrics, ctx.paths.outputs / f"metrics_{ctx.mode}.json")
    if ctx.manifest is not None:
        ctx.manifest.save()
    from src.utils.metrics_summary import build_summary

    summary = build_summary(ctx.metrics, ctx.paths.results / "data_manifest.json", ctx.mode, ctx.quarters, ctx.join_q)
    lg.write_json(summary, ctx.paths.results / "metrics_summary.json")
    log.info("License audit: %d files, %d unstamped; results/metrics_summary.json written", len(rep),
             int((~rep["stamped"]).sum()))


STEPS: dict[str, Callable[[Ctx], None]] = {
    "boundaries": step_boundaries, "population": step_population, "covariates": step_covariates, "ookla": step_ookla,
    "aggregate": step_aggregate, "rq1": step_rq1, "methods": step_methods, "selection": step_selection, "ml": step_ml,
    "cnn": step_cnn, "xai": step_xai, "turkey": step_turkey, "panel": step_panel, "figures": step_figures,
    "finalize": step_finalize}


# =============================================================================== full mode
def full_mode_plan(cfg: dict[str, Any]) -> dict[str, Any]:
    """Cluster execution plan for the global run (printed by --dry-run, executed by run_full)."""
    quarters = resolve_quarters(cfg, "full")
    ing = OoklaS3Ingestor.from_config(cfg, Path("data/raw"))
    s, _ = mlab.quarter_dates(quarters[0])
    _, e = mlab.quarter_dates(quarters[-1])
    return {"quarters": quarters, "n_files": 2 * len(quarters),
            "ookla_inputs": [ing.s3a_url(nt, q) for nt in cfg["ookla"]["net_types"] for q in quarters],
            "spark_profile": load_yaml("spark_config.yaml")["cluster"],
            "partitioning": "year_quarter x country_code (zstd Parquet)",
            "mlab_sql": mlab.build_bigquery_sql(s, e), "join_key": "(h3_r7, year_quarter)"}


def run_full(cfg: dict[str, Any], paths) -> None:
    """Global run: Spark (s3a) ingestion -> H3 res-7 aggregation -> partitioned Parquet; NDT via BigQuery."""
    from pyspark.sql import functions as F

    from src.utils.spark_session import get_spark

    plan = full_mode_plan(cfg)
    spark = get_spark("cluster")
    ing = OoklaS3Ingestor.from_config(cfg, paths.raw)
    tiles = ing.read_spark(spark, cfg["ookla"]["net_types"], plan["quarters"])
    # country lookup: populated res-7 cells from the global WorldPop mosaic (built once, broadcast)
    lookup_path = paths.processed / "population_h3_r7_global.parquet"
    if not lookup_path.exists():
        raise FileNotFoundError(f"{lookup_path} missing: build it with step_population on the global WorldPop mosaic")
    lookup = spark.read.parquet(str(lookup_path)).select(F.col("h3").alias("h3_r7"), "country_code", "population")
    tiles = tiles.join(F.broadcast(lookup), on="h3_r7", how="left").withColumn("tile_pop", F.col("population") / F.lit(1.0))
    agg = wp.aggregate_tiles_to_h3_spark(tiles, "h3_r7", ("year_quarter", "net_type", "country_code"))
    pw.write_partitioned_spark(agg, paths.processed / "h3_r7_speed")
    ndt, _costs = mlab.extract_bigquery(plan["quarters"])
    ndt_agg = sj.aggregate_mlab_tests(ndt, ["h3_r7", "year_quarter"])
    lg.write_parquet(ndt_agg, paths.processed / "mlab_ndt_h3_r7.parquet")
    log.info("Full-mode ingestion finished; run the analysis steps on the aggregated layers.")


# =============================================================================== CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["sample", "full"], default="sample")
    ap.add_argument("--steps", nargs="*", default=list(STEPS), choices=list(STEPS))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--quick", action="store_true",
                    help="smoke run: tiny model grids / epochs / bootstraps, 2 panel quarters (minutes, not hours)")
    args = ap.parse_args(argv)
    cfg = load_yaml("pipeline_config.yaml")
    if args.quick:
        cfg["models"]["ml"] = {"cv_folds": 2, "gbt": {"maxDepth": [3], "maxIter": [10]}, "rf": {"numTrees": [10], "maxDepth": [5]}}
        cfg["models"]["cnn"].update({"epochs": 2, "folds": 2, "max_train": 3000})
        cfg["models"]["selection"]["bootstrap"] = 6
        cfg["uncertainty"]["bootstrap"] = 100
        cfg["panel"]["quarters"] = ["2019Q1", "latest"]
    paths = get_paths(cfg).ensure()
    get_logger("pipeline", log_file=paths.outputs / f"pipeline_{args.mode}.log")
    if args.mode == "full":
        plan = full_mode_plan(cfg)
        if args.dry_run:
            lg.write_json({k: v for k, v in plan.items() if k != "spark_profile"}, paths.outputs / "full_mode_plan.json")
            print(f"{plan['n_files']} Ookla files, {len(plan['quarters'])} quarters; plan -> outputs/full_mode_plan.json")
            return 0
        run_full(cfg, paths)
        return 0
    import os

    os.environ.setdefault("LOKY_MAX_CPU_COUNT", str(os.cpu_count() or 4))
    from src.etl.provenance import DataManifest, utc_now

    quarters = resolve_quarters(cfg, "sample")
    ctx = Ctx("sample", cfg, paths, quarters, cfg["sample"]["bbox"], cfg["sample"]["countries"])
    ctx.manifest = DataManifest.open(paths.results / "data_manifest.json")
    if "ookla" in args.steps or not ctx.manifest.run:
        ctx.manifest.run = {"mode": "sample", "started_at_utc": utc_now(), "quarters": quarters, "bbox": ctx.bbox,
                            "steps": list(args.steps), "latest_quarter_discovered_live": quarters[-1]}
    else:
        ctx.manifest.run.setdefault("rerendered_steps", []).append({"at_utc": utc_now(), "steps": list(args.steps)})
    log.info("Quarters resolved live against s3://ookla-open-data: %s", quarters)
    if "ookla" not in args.steps:
        # re-render run: load the last full run's metrics BEFORE any checkpoint can overwrite them
        import json as _json

        for mp in (paths.outputs / "metrics_sample_partial.json", paths.outputs / "metrics_sample.json"):
            if mp.exists():
                prev = _json.loads(mp.read_text(encoding="utf-8"))
                if prev.get("timings_s", {}).get("ookla") is not None:
                    ctx.metrics.update({k: v for k, v in prev.items() if k != "_license"})
                    log.info("Re-render: metrics restored from %s", mp.name)
                    break
    needed = list(args.steps)
    # lightweight prerequisites that later steps read from memory
    pre = ["boundaries"] + (["population", "covariates"] if set(needed) & {"ookla", "selection", "ml", "cnn", "figures",
                                                                           "turkey", "panel", "xai"} else [])
    order = [s for s in STEPS if s in set(needed) | set(pre)]
    t0 = time.time()
    for name in order:
        ts = time.time()
        log.info("=== step: %s", name)
        STEPS[name](ctx)
        ctx.metrics.setdefault("timings_s", {})[name] = round(time.time() - ts, 1)
        if "ookla" in args.steps:   # only full runs checkpoint; re-render runs must not clobber the full run's state
            lg.write_json(ctx.metrics, paths.outputs / "metrics_sample_partial.json")
        ctx.manifest.save()
    if "finalize" not in order:
        lg.write_json(ctx.metrics, paths.outputs / "metrics_sample_partial.json")
        ctx.manifest.save()
    log.info("Pipeline finished in %.1f min", (time.time() - t0) / 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
