r"""WorldPop population surface, DEGURBA rural/urban classification and population weighting.

Population-weighted regional speed (README eq. 1):

    \bar V^{pop}_{r,t} = \sum_{i \in r} P_i \tilde v_{i,t} / \sum_{i \in r} P_i

where ``P_i`` is the WorldPop population living on Ookla tile ``i`` (density x tile area) and
``\tilde v_{i,t}`` the (optionally Empirical-Bayes-shrunk) tile speed.

DEGURBA stage I on the 1 km grid (Eurostat 2021 methodological manual):
* urban centre  : 4-connected cells with density >= 1 500 inh/km2 and cluster pop >= 50 000
* urban cluster : 8-connected cells with density >=   300 inh/km2 and cluster pop >=  5 000
* rural grid cell: everything else.
``Kentsel`` = urban centre or urban cluster; ``Kırsal`` = rural grid cell.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from src.utils.downloader import cached_download
from src.utils.geo_utils import EARTH_RADIUS_KM, latlng_to_h3, tile_area_km2
from src.utils.logger import get_logger

log = get_logger("etl.worldpop")

RURAL, URBAN_CLUSTER, URBAN_CENTRE = 1, 2, 3
DEGURBA_LABELS = {0: "Boş", RURAL: "Kırsal hücre", URBAN_CLUSTER: "Kentsel küme", URBAN_CENTRE: "Kent merkezi"}
ISO2_TO_ISO3 = {"TR": "TUR", "GR": "GRC", "BG": "BGR", "GE": "GEO", "AM": "ARM", "AZ": "AZE", "CY": "CYP",
                "SY": "SYR", "IQ": "IRQ", "IR": "IRN", "DE": "DEU", "US": "USA", "IN": "IND", "BR": "BRA"}


def worldpop_url(iso3: str, year: int, base: str) -> str:
    return f"{base}/{year}/{iso3.upper()}/{iso3.lower()}_ppp_{year}_1km_Aggregated_UNadj.tif"


def pixel_area_km2(lat: np.ndarray, res_deg: float) -> np.ndarray:
    """Area of a ``res_deg`` x ``res_deg`` geographic pixel centred at ``lat``."""
    side = np.radians(res_deg) * EARTH_RADIUS_KM
    return side * side * np.cos(np.radians(lat))


def degurba_classify(pop: np.ndarray, area_km2: np.ndarray, urban_centre_density: float = 1500,
                     urban_centre_min_pop: float = 50000, urban_cluster_density: float = 300,
                     urban_cluster_min_pop: float = 5000) -> np.ndarray:
    """DEGURBA stage-I grid classification. Returns uint8 codes (0 empty, 1 rural, 2 cluster, 3 centre)."""
    from scipy import ndimage

    pop = np.nan_to_num(pop, nan=0.0)
    dens = np.divide(pop, area_km2, out=np.zeros_like(pop, dtype=float), where=area_km2 > 0)
    cls = np.where(pop > 0, RURAL, 0).astype(np.uint8)

    four = ndimage.generate_binary_structure(2, 1)
    eight = ndimage.generate_binary_structure(2, 2)

    lab, n = ndimage.label(dens >= urban_cluster_density, structure=eight)
    if n:
        sums = ndimage.sum(pop, lab, index=np.arange(1, n + 1))
        ok = np.concatenate([[False], sums >= urban_cluster_min_pop])
        cls[ok[lab]] = URBAN_CLUSTER

    lab, n = ndimage.label(dens >= urban_centre_density, structure=four)
    if n:
        sums = ndimage.sum(pop, lab, index=np.arange(1, n + 1))
        ok = np.concatenate([[False], sums >= urban_centre_min_pop])
        cls[ok[lab]] = URBAN_CENTRE
    return cls


@dataclass
class PopulationLayer:
    iso3: str
    pop: np.ndarray          # people per pixel
    area: np.ndarray         # km2 per pixel (broadcast by row)
    degurba: np.ndarray      # uint8 codes
    transform: Any           # affine.Affine
    res_deg: float

    @property
    def density(self) -> np.ndarray:
        return np.divide(self.pop, self.area, out=np.zeros_like(self.pop), where=self.area > 0)

    def rowcol(self, lon: np.ndarray, lat: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        inv = ~self.transform
        cols, rows = inv * (np.asarray(lon, float), np.asarray(lat, float))
        rows, cols = np.floor(rows).astype(int), np.floor(cols).astype(int)
        inside = (rows >= 0) & (rows < self.pop.shape[0]) & (cols >= 0) & (cols < self.pop.shape[1])
        return rows, cols, inside

    def pixel_table(self) -> pd.DataFrame:
        r, c = np.nonzero(self.pop > 0)
        xs, ys = self.transform * (c + 0.5, r + 0.5)
        return pd.DataFrame({"lon": xs, "lat": ys, "pop": self.pop[r, c], "area_km2": self.area[r, c],
                             "degurba": self.degurba[r, c], "iso3": self.iso3})


@dataclass
class PopulationSurface:
    """Mosaic of per-country WorldPop layers with DEGURBA classes."""
    layers: list[PopulationLayer] = field(default_factory=list)

    @classmethod
    def from_worldpop(cls, iso3_codes: Sequence[str], bbox: Sequence[float] | None, cfg: dict[str, Any],
                      raw_dir: Path) -> "PopulationSurface":
        import rasterio
        from rasterio.windows import from_bounds

        wp, dg = cfg["worldpop"], cfg["degurba"]
        layers = []
        for iso3 in iso3_codes:
            path = cached_download(worldpop_url(iso3, wp["year"], wp["base"]),
                                   Path(raw_dir) / "worldpop" / f"{iso3.lower()}_{wp['year']}_1km.tif",
                                   min_bytes=10_000)
            if path is None:
                log.warning("WorldPop raster missing for %s", iso3)
                continue
            with rasterio.open(path) as src:
                if bbox is not None:
                    win = from_bounds(*bbox, transform=src.transform).round_offsets().round_lengths()
                    win = win.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
                else:
                    win = rasterio.windows.Window(0, 0, src.width, src.height)
                arr = src.read(1, window=win, masked=True).filled(0).astype(float)
                transform = src.window_transform(win)
                res_deg = abs(src.transform.a)
            arr[arr < 0] = 0
            rows_lat = transform.f + transform.e * (np.arange(arr.shape[0]) + 0.5)
            area = np.broadcast_to(pixel_area_km2(rows_lat, res_deg)[:, None], arr.shape).copy()
            cls_ = degurba_classify(arr, area, dg["urban_centre_density"], dg["urban_centre_min_pop"],
                                    dg["urban_cluster_density"], dg["urban_cluster_min_pop"])
            layers.append(PopulationLayer(iso3, arr, area, cls_, transform, res_deg))
            log.info("WorldPop %s: %.2f M people in window, %d urban-centre pixels",
                     iso3, arr.sum() / 1e6, int((cls_ == URBAN_CENTRE).sum()))
        return cls(layers)

    def sample(self, lon: np.ndarray, lat: np.ndarray) -> pd.DataFrame:
        """Population density (inh/km2) and DEGURBA code at each point (max over layers)."""
        n = len(lon)
        dens = np.zeros(n)
        code = np.zeros(n, dtype=np.uint8)
        for layer in self.layers:
            r, c, inside = layer.rowcol(lon, lat)
            d = np.zeros(n)
            d[inside] = layer.density[r[inside], c[inside]]
            better = d > dens
            dens[better] = d[better]
            k = np.zeros(n, dtype=np.uint8)
            k[inside] = layer.degurba[r[inside], c[inside]]
            code[better] = k[better]
        return pd.DataFrame({"pop_density": dens, "degurba": code})

    def pixel_table(self) -> pd.DataFrame:
        return pd.concat([layer.pixel_table() for layer in self.layers], ignore_index=True)


def urban_rural_label(degurba_code: np.ndarray | pd.Series) -> np.ndarray:
    return np.where(np.asarray(degurba_code) >= URBAN_CLUSTER, "Kentsel", "Kırsal")


def pixels_to_h3(pixels: pd.DataFrame, res: int) -> pd.DataFrame:
    """Aggregate population pixels to H3 cells; class = DEGURBA of the population majority."""
    p = pixels.copy()
    p["h3"] = latlng_to_h3(p["lat"], p["lon"], res)
    p["urban_pop"] = np.where(p["degurba"] >= URBAN_CLUSTER, p["pop"], 0.0)
    p["centre_pop"] = np.where(p["degurba"] == URBAN_CENTRE, p["pop"], 0.0)
    g = p.groupby("h3").agg(population=("pop", "sum"), area_km2=("area_km2", "sum"),
                            urban_pop=("urban_pop", "sum"), centre_pop=("centre_pop", "sum"),
                            iso3=("iso3", "first"), n_pixels=("pop", "size")).reset_index()
    g["pop_density"] = g["population"] / g["area_km2"]
    g["urban_share"] = g["urban_pop"] / g["population"].where(g["population"] > 0)
    g["urban_rural"] = np.where(g["urban_share"] >= 0.5, "Kentsel", "Kırsal")
    g["degurba_class"] = np.select([g["centre_pop"] / g["population"] >= 0.5, g["urban_share"] >= 0.5],
                                   ["Kent merkezi", "Kentsel küme"], "Kırsal")
    return g.rename(columns={"h3": f"h3_r{res}"})


def attach_population(tiles: pd.DataFrame, surface: PopulationSurface, zoom: int = 16) -> pd.DataFrame:
    """Add P_i (tile population), density and DEGURBA/urban-rural class to Ookla tiles."""
    s = surface.sample(tiles["lon"].to_numpy(), tiles["lat"].to_numpy())
    out = tiles.copy()
    out["pop_density"] = s["pop_density"].to_numpy()
    out["degurba"] = s["degurba"].to_numpy()
    out["tile_pop"] = out["pop_density"] * tile_area_km2(out["lat"].to_numpy(), zoom)
    out["urban_rural"] = urban_rural_label(out["degurba"])
    return out


# --------------------------------------------------------------------------- weighting
def weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    v, w = np.asarray(values, float), np.asarray(weights, float)
    m = np.isfinite(v) & np.isfinite(w) & (w > 0)
    return float(np.sum(v[m] * w[m]) / np.sum(w[m])) if m.any() else float("nan")


def population_weighted_metrics(tiles: pd.DataFrame, by: Sequence[str], value_col: str = "download_mbps",
                                weight_col: str = "tile_pop") -> pd.DataFrame:
    """Regional metrics under three weighting schemes: tests (naive Ookla), devices, population (eq. 1)."""
    d = tiles.copy()
    d["_logv"] = np.log(d[value_col])
    rows = []
    for key, g in d.groupby(list(by), observed=True):
        key = key if isinstance(key, tuple) else (key,)
        rows.append({
            **dict(zip(by, key)),
            "n_tiles": len(g), "tests": int(g["tests"].sum()), "devices": int(g["devices"].sum()),
            "population": float(g[weight_col].sum()),
            f"{value_col}_test_w": weighted_mean(g[value_col], g["tests"]),
            f"{value_col}_device_w": weighted_mean(g[value_col], g["devices"]),
            f"{value_col}_pop_w": weighted_mean(g[value_col], g[weight_col]),
            f"{value_col}_pop_w_geo": float(np.exp(weighted_mean(g["_logv"], g[weight_col]))),
            f"{value_col}_median_tile": float(g[value_col].median()),
        })
    return pd.DataFrame(rows)


def aggregate_tiles_to_h3(tiles: pd.DataFrame, cell_col: str, extra_keys: Sequence[str] = ("year_quarter", "net_type"),
                          value_col: str = "download_mbps") -> pd.DataFrame:
    """Tile -> H3 cell aggregation (pandas engine). Test-weighted log-mean is the cell speed."""
    d = tiles.copy()
    d["_logv_t"] = np.log(d[value_col]) * d["tests"]
    d["_lat_t"] = d["latency_ms"] * d["tests"]
    if "tile_pop" not in d:
        d["tile_pop"] = 0.0
    d["_v_p"] = d[value_col] * d["tile_pop"]
    keys = [cell_col, *extra_keys]
    agg = d.groupby(keys).agg(tests=("tests", "sum"), devices=("devices", "sum"), n_tiles=("quadkey", "size"),
                              _logv_t=("_logv_t", "sum"), _lat_t=("_lat_t", "sum"),
                              tile_pop=("tile_pop", "sum"), _v_p=("_v_p", "sum")).reset_index()
    agg["log_speed"] = agg["_logv_t"] / agg["tests"]
    agg["speed_mbps"] = np.exp(agg["log_speed"])
    agg["latency_ms"] = agg["_lat_t"] / agg["tests"]
    agg["speed_pop_w"] = agg["_v_p"] / agg["tile_pop"].where(agg["tile_pop"] > 0)
    return agg.drop(columns=["_logv_t", "_lat_t", "_v_p"])


def aggregate_tiles_to_h3_spark(sdf, cell_col: str, extra_keys: Sequence[str] = ("year_quarter", "net_type"),
                                value_col: str = "download_mbps"):
    """Spark engine of :func:`aggregate_tiles_to_h3` (identical definitions)."""
    from pyspark.sql import functions as F

    keys = [cell_col, *extra_keys]
    agg = sdf.groupBy(*keys).agg(
        F.sum("tests").alias("tests"), F.sum("devices").alias("devices"), F.count("quadkey").alias("n_tiles"),
        F.sum(F.log(F.col(value_col)) * F.col("tests")).alias("_logv_t"),
        F.sum(F.col("latency_ms") * F.col("tests")).alias("_lat_t"),
        F.sum("tile_pop").alias("tile_pop"),
        F.sum(F.col(value_col) * F.col("tile_pop")).alias("_v_p"))
    return (agg.withColumn("log_speed", F.col("_logv_t") / F.col("tests"))
               .withColumn("speed_mbps", F.exp("log_speed"))
               .withColumn("latency_ms", F.col("_lat_t") / F.col("tests"))
               .withColumn("speed_pop_w", F.when(F.col("tile_pop") > 0, F.col("_v_p") / F.col("tile_pop")))
               .drop("_logv_t", "_lat_t", "_v_p"))
