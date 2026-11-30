"""Aligned 30-arc-second (~1 km) covariate stack used by the ML (tabular) and CNN (image) models.

Channels
--------
0 ``pop``       WorldPop 2020 population per pixel (UN-adjusted)
1 ``ntl``       VIIRS VNL annual radiance if a GeoTIFF is present in ``data/raw/viirs``; otherwise the
                JRC **GHSL built-up surface 2020** (open, CC BY 4.0) is used as the documented
                urban-intensity substitute (VIIRS needs an EOG login). ``layer_sources`` records which.
2 ``road``      road length density (km / km2): OSM PBF in full mode, Natural Earth 10m roads in sample mode
3 ``elev``      elevation (m), AWS Terrain Tiles (terrarium, SRTM/GMTED-derived)
4 ``slope``     slope (degrees) derived from ``elev``
"""
from __future__ import annotations

import glob
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from src.utils.downloader import cached_download
from src.utils.geo_utils import EARTH_RADIUS_KM, h3_to_latlng, lonlat_to_tile
from src.utils.logger import get_logger

log = get_logger("etl.covariates")

CHANNELS: tuple[str, ...] = ("pop", "ntl", "road", "elev", "slope")
RES_DEG: float = 1.0 / 120.0  # 30 arc-seconds
GHSL_URL = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_S_GLOBE_R2023A/"
            "GHS_BUILT_S_E2020_GLOBE_R2023A_4326_30ss/V1-0/GHS_BUILT_S_E2020_GLOBE_R2023A_4326_30ss_V1_0.zip")


@dataclass
class CovariateStack:
    data: np.ndarray                      # (C, H, W) float32
    transform: Any                        # affine.Affine of the common grid
    channels: tuple[str, ...] = CHANNELS
    layer_sources: dict[str, str] = field(default_factory=dict)

    @property
    def shape(self) -> tuple[int, int]:
        return self.data.shape[1], self.data.shape[2]

    def rowcol(self, lon: np.ndarray, lat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        inv = ~self.transform
        c, r = inv * (np.asarray(lon, float), np.asarray(lat, float))
        return np.floor(r).astype(int), np.floor(c).astype(int)

    def sample(self, lon: np.ndarray, lat: np.ndarray, smooth: int = 3) -> pd.DataFrame:
        """Channel values at points after a ``smooth`` x ``smooth`` focal mean (cell-scale context)."""
        from scipy.ndimage import uniform_filter

        r, c = self.rowcol(lon, lat)
        h, w = self.shape
        inside = (r >= 0) & (r < h) & (c >= 0) & (c < w)
        r, c = np.clip(r, 0, h - 1), np.clip(c, 0, w - 1)
        out = {}
        for k, name in enumerate(self.channels):
            band = uniform_filter(self.data[k], size=smooth, mode="nearest") if smooth > 1 else self.data[k]
            vals = band[r, c].astype(float)
            vals[~inside] = np.nan
            out[name] = vals
        return pd.DataFrame(out)

    def sample_cells(self, cells: Sequence[str], smooth: int = 3) -> pd.DataFrame:
        lat, lon = h3_to_latlng(cells)
        df = self.sample(lon, lat, smooth)
        df.insert(0, "h3", list(cells))
        return df

    def patches(self, lon: np.ndarray, lat: np.ndarray, size: int = 9) -> np.ndarray:
        """(N, C, size, size) image patches centred on each point (edge-padded)."""
        half = size // 2
        padded = np.pad(self.data, ((0, 0), (half, half), (half, half)), mode="edge")
        r, c = self.rowcol(lon, lat)
        h, w = self.shape
        r, c = np.clip(r, 0, h - 1) + half, np.clip(c, 0, w - 1) + half
        offs = np.arange(-half, half + 1)
        rr = r[:, None, None] + offs[None, :, None]
        cc = c[:, None, None] + offs[None, None, :]
        return np.transpose(padded[:, rr, cc], (1, 0, 2, 3)).astype(np.float32)


def grid_for_bbox(bbox: Sequence[float], res: float = RES_DEG):
    from rasterio.transform import from_origin

    lon0, lat0, lon1, lat1 = bbox
    width, height = int(round((lon1 - lon0) / res)), int(round((lat1 - lat0) / res))
    return from_origin(lon0, lat1, res, res), (height, width)


def _reproject(src_arr: np.ndarray, src_transform, src_crs: str, dst_transform, dst_shape, resampling) -> np.ndarray:
    from rasterio.warp import reproject

    dst = np.zeros(dst_shape, dtype=np.float32)
    reproject(source=src_arr.astype(np.float32), destination=dst, src_transform=src_transform, src_crs=src_crs,
              dst_transform=dst_transform, dst_crs="EPSG:4326", resampling=resampling, src_nodata=None)
    return dst


def population_channel(surface, transform, shape) -> np.ndarray:
    from rasterio.enums import Resampling

    out = np.zeros(shape, dtype=np.float32)
    for layer in surface.layers:
        out = np.maximum(out, _reproject(layer.pop, layer.transform, "EPSG:4326", transform, shape, Resampling.nearest))
    return out


def ntl_channel(bbox, transform, shape, raw_dir: Path) -> tuple[np.ndarray, str]:
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.windows import from_bounds

    viirs = sorted(glob.glob(str(Path(raw_dir) / "viirs" / "*.tif")))
    if viirs:
        path, source = viirs[-1], f"VIIRS VNL ({Path(viirs[-1]).name})"
    else:
        z = cached_download(GHSL_URL, Path(raw_dir) / "ghsl" / "GHS_BUILT_S_E2020_4326_30ss.zip", min_bytes=1_000_000)
        path = f"/vsizip/{Path(z).as_posix()}/GHS_BUILT_S_E2020_GLOBE_R2023A_4326_30ss_V1_0.tif"
        source = "GHSL built-up surface 2020 (VIIRS substitute)"
    with rasterio.open(path) as src:
        win = from_bounds(*bbox, transform=src.transform).round_offsets().round_lengths()
        arr = src.read(1, window=win, boundless=True, fill_value=0).astype(np.float32)
        tr = src.window_transform(win)
        crs = src.crs.to_string() if src.crs else "EPSG:4326"
    arr[~np.isfinite(arr) | (arr < 0)] = 0
    return _reproject(arr, tr, crs, transform, shape, Resampling.average), source


def road_channel(bbox, transform, shape, raw_dir: Path, cfg: dict[str, Any], step_km: float = 0.1) -> tuple[np.ndarray, str]:
    """Road length density (km per km2) by densifying lines and counting vertices per pixel."""
    import geopandas as gpd
    from shapely.geometry import box

    z = cached_download(cfg["roads"]["natural_earth_roads"], Path(raw_dir) / "roads" / "ne_10m_roads.zip",
                        min_bytes=1_000_000)
    roads = gpd.read_file(f"zip://{Path(z).as_posix()}", bbox=tuple(bbox))
    roads = gpd.clip(roads, box(*bbox))
    xs: list[np.ndarray] = []
    ys: list[np.ndarray] = []
    deg_step = step_km / 111.0
    for geom in roads.geometry:
        lines = getattr(geom, "geoms", [geom])
        for line in lines:
            if line.length == 0:
                continue
            n = max(int(line.length / deg_step), 1)
            pts = [line.interpolate(t, normalized=True) for t in np.linspace(0, 1, n + 1)]
            xs.append(np.array([p.x for p in pts]))
            ys.append(np.array([p.y for p in pts]))
    counts = np.zeros(shape, dtype=np.float32)
    if xs:
        x, y = np.concatenate(xs), np.concatenate(ys)
        inv = ~transform
        c, r = inv * (x, y)
        r, c = np.floor(r).astype(int), np.floor(c).astype(int)
        ok = (r >= 0) & (r < shape[0]) & (c >= 0) & (c < shape[1])
        np.add.at(counts, (r[ok], c[ok]), 1.0)
    lat_rows = transform.f + transform.e * (np.arange(shape[0]) + 0.5)
    px_area = (np.radians(RES_DEG) * EARTH_RADIUS_KM) ** 2 * np.cos(np.radians(lat_rows))
    density = counts * step_km / px_area[:, None]
    return density.astype(np.float32), "Natural Earth 10m roads (OSM-class major network)"


def elevation_channel(bbox, transform, shape, raw_dir: Path, cfg: dict[str, Any]) -> np.ndarray:
    """Mosaic terrarium PNG tiles (Web Mercator) and warp to the common grid."""
    from PIL import Image
    from rasterio.enums import Resampling
    from rasterio.transform import from_bounds as tfb

    zoom = int(cfg["terrain"]["zoom"])
    x0, y0 = lonlat_to_tile(bbox[0], bbox[3], zoom)
    x1, y1 = lonlat_to_tile(bbox[2], bbox[1], zoom)
    mosaic = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), dtype=np.float32)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            url = cfg["terrain"]["terrarium_tiles"].format(z=zoom, x=x, y=y)
            p = cached_download(url, Path(raw_dir) / "terrain" / f"{zoom}_{x}_{y}.png", min_bytes=100)
            if p is None:
                continue
            rgb = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)
            elev = rgb[..., 0] * 256 + rgb[..., 1] + rgb[..., 2] / 256 - 32768
            mosaic[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = elev
    world = 2 * math.pi * 6378137.0
    n = 2 ** zoom

    def merc(tx: float, ty: float) -> tuple[float, float]:
        return tx / n * world - world / 2, world / 2 - ty / n * world

    left, top = merc(x0, y0)
    right, bottom = merc(x1 + 1, y1 + 1)
    src_tr = tfb(left, bottom, right, top, mosaic.shape[1], mosaic.shape[0])
    return _reproject(mosaic, src_tr, "EPSG:3857", transform, shape, Resampling.bilinear)


def slope_degrees(elev: np.ndarray, transform) -> np.ndarray:
    lat_rows = transform.f + transform.e * (np.arange(elev.shape[0]) + 0.5)
    dy = np.radians(RES_DEG) * EARTH_RADIUS_KM * 1000
    dx = dy * np.cos(np.radians(lat_rows))[:, None]
    gy, gx = np.gradient(elev.astype(float))
    return np.degrees(np.arctan(np.hypot(gx / dx, gy / dy))).astype(np.float32)


def build_stack(surface, bbox: Sequence[float], cfg: dict[str, Any], raw_dir: Path,
                cache: Path | None = None) -> CovariateStack:
    """Build (or load from ``cache`` .npz) the aligned covariate stack for ``bbox``."""
    transform, shape = grid_for_bbox(bbox)
    if cache is not None and Path(cache).exists():
        z = np.load(cache, allow_pickle=True)
        return CovariateStack(z["data"], transform, tuple(z["channels"]), dict(z["sources"].item()))
    pop = population_channel(surface, transform, shape)
    ntl, ntl_src = ntl_channel(bbox, transform, shape, raw_dir)
    road, road_src = road_channel(bbox, transform, shape, raw_dir, cfg)
    elev = elevation_channel(bbox, transform, shape, raw_dir, cfg)
    slope = slope_degrees(elev, transform)
    data = np.stack([pop, ntl, road, elev, slope]).astype(np.float32)
    sources = {"pop": "WorldPop 2020 1km UNadj", "ntl": ntl_src, "road": road_src,
               "elev": "AWS Terrain Tiles (terrarium)", "slope": "derived from elev"}
    if cache is not None:
        Path(cache).parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, data=data, channels=np.array(CHANNELS), sources=np.array(sources, dtype=object))
    log.info("Covariate stack %s built: %s", data.shape, sources)
    return CovariateStack(data, transform, CHANNELS, sources)
