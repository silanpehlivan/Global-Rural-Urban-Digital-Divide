"""Geospatial helpers: Bing/Ookla quadkeys, Uber H3, spatial lags and polygon assignment."""
from __future__ import annotations

import math
from typing import Iterable, Sequence

import h3
import numpy as np
import pandas as pd

EARTH_RADIUS_KM: float = 6371.0088


# --------------------------------------------------------------------------- quadkeys
def quadkey_to_tile(quadkey: str) -> tuple[int, int, int]:
    """Decode a Bing-Maps quadkey into slippy-map tile coordinates ``(x, y, zoom)``."""
    x = y = 0
    zoom = len(quadkey)
    for i, ch in enumerate(quadkey):
        mask = 1 << (zoom - 1 - i)
        d = int(ch)
        if d not in (0, 1, 2, 3):
            raise ValueError(f"Invalid quadkey digit {ch!r} in {quadkey!r}")
        if d & 1:
            x |= mask
        if d & 2:
            y |= mask
    return x, y, zoom


def tile_to_quadkey(x: int, y: int, zoom: int) -> str:
    digits = []
    for i in range(zoom, 0, -1):
        mask = 1 << (i - 1)
        d = (1 if x & mask else 0) + (2 if y & mask else 0)
        digits.append(str(d))
    return "".join(digits)


def tile_to_lonlat(x: float, y: float, zoom: int) -> tuple[float, float]:
    """Web-Mercator tile coordinate (may be fractional) -> (lon, lat) of that point."""
    n = 2.0 ** zoom
    lon = x / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
    return lon, lat


def tile_bbox(x: int, y: int, zoom: int) -> tuple[float, float, float, float]:
    """(west, south, east, north) of a tile."""
    west, north = tile_to_lonlat(x, y, zoom)
    east, south = tile_to_lonlat(x + 1, y + 1, zoom)
    return west, south, east, north


def lonlat_to_tile(lon: float, lat: float, zoom: int) -> tuple[int, int]:
    lat = max(min(lat, 85.05112878), -85.05112878)
    n = 2 ** zoom
    x = int((lon + 180.0) / 360.0 * n)
    lat_r = math.radians(lat)
    y = int((1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n)
    return min(max(x, 0), n - 1), min(max(y, 0), n - 1)


def lonlat_to_quadkey(lon: float, lat: float, zoom: int) -> str:
    x, y = lonlat_to_tile(lon, lat, zoom)
    return tile_to_quadkey(x, y, zoom)


def quadkeys_to_lonlat(quadkeys: Sequence[str] | np.ndarray | pd.Series) -> tuple[np.ndarray, np.ndarray]:
    """Vectorised quadkey -> tile-centre (lon, lat). All quadkeys must share one zoom level."""
    qk = np.asarray(quadkeys, dtype=str)
    if qk.size == 0:
        return np.array([]), np.array([])
    zoom = len(qk[0])
    digits = np.frombuffer("".join(qk.tolist()).encode("ascii"), dtype=np.uint8).reshape(-1, zoom) - 48
    if digits.max() > 3:
        raise ValueError("Quadkeys contain digits outside 0-3")
    weights = (1 << np.arange(zoom - 1, -1, -1)).astype(np.int64)
    x = ((digits & 1).astype(np.int64) * weights).sum(axis=1)
    y = (((digits & 2) >> 1).astype(np.int64) * weights).sum(axis=1)
    n = float(2 ** zoom)
    lon = (x + 0.5) / n * 360.0 - 180.0
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y + 0.5) / n))))
    return lon, lat


def bbox_quadkey_prefixes(bbox: Sequence[float], zoom: int) -> list[str]:
    """All quadkeys at ``zoom`` whose tiles intersect bbox ``(lon_min, lat_min, lon_max, lat_max)``."""
    lon_min, lat_min, lon_max, lat_max = bbox
    x0, y0 = lonlat_to_tile(lon_min, lat_max, zoom)
    x1, y1 = lonlat_to_tile(lon_max, lat_min, zoom)
    return [tile_to_quadkey(x, y, zoom) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def tile_area_km2(lat: np.ndarray | float, zoom: int = 16) -> np.ndarray | float:
    """Approximate ground area of a Web-Mercator tile at latitude ``lat``."""
    side_km = 2 * math.pi * EARTH_RADIUS_KM / (2 ** zoom) * np.cos(np.radians(lat))
    return side_km ** 2


# --------------------------------------------------------------------------- H3
def latlng_to_h3(lat: Iterable[float], lng: Iterable[float], res: int) -> np.ndarray:
    return np.array([h3.latlng_to_cell(float(a), float(b), res) for a, b in zip(lat, lng)], dtype=object)


def h3_to_latlng(cells: Iterable[str]) -> tuple[np.ndarray, np.ndarray]:
    pts = [h3.cell_to_latlng(c) for c in cells]
    if not pts:
        return np.array([]), np.array([])
    arr = np.asarray(pts, dtype=float)
    return arr[:, 0], arr[:, 1]


def h3_parent(cells: Iterable[str], res: int) -> np.ndarray:
    return np.array([h3.cell_to_parent(c, res) for c in cells], dtype=object)


def h3_cell_area_km2(res: int) -> float:
    return float(h3.average_hexagon_area(res, unit="km^2"))


def h3_boundary(cell: str) -> list[tuple[float, float]]:
    """Cell boundary as a closed list of (lon, lat) for plotting / GeoJSON."""
    ring = [(lng, lat) for lat, lng in h3.cell_to_boundary(cell)]
    return ring + [ring[0]]


def h3_neighbor_pairs(cells: Iterable[str], k: int = 1) -> pd.DataFrame:
    """Long table of (cell, neighbor) for the k-ring around each cell (self excluded)."""
    rows_c: list[str] = []
    rows_n: list[str] = []
    for c in pd.unique(pd.Series(list(cells))):
        for nb in h3.grid_disk(c, k):
            if nb != c:
                rows_c.append(c)
                rows_n.append(nb)
    return pd.DataFrame({"cell": rows_c, "neighbor": rows_n})


def spatial_lag(df: pd.DataFrame, cell_col: str, value_cols: Sequence[str], k: int = 1,
                prefix: str = "lag_") -> pd.DataFrame:
    """Mean of each value over existing k-ring neighbours (self excluded; NaN when isolated).

    Neighbours without data are ignored, so the lag is a row-standardised spatial weight
    over *observed* neighbours - the standard SLX feature used in spatial econometrics.
    """
    base = df[[cell_col, *value_cols]].drop_duplicates(cell_col)
    pairs = h3_neighbor_pairs(base[cell_col], k=k)
    merged = pairs.merge(base.rename(columns={cell_col: "neighbor"}), on="neighbor", how="inner")
    lag = merged.groupby("cell")[list(value_cols)].mean()
    lag.columns = [f"{prefix}{c}" for c in value_cols]
    out = df.merge(lag, left_on=cell_col, right_index=True, how="left")
    return out


# --------------------------------------------------------------------------- distance & polygons
def haversine_km(lat1: np.ndarray, lon1: np.ndarray, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))


def assign_polygons(lon: np.ndarray, lat: np.ndarray, polygons, columns: Sequence[str]) -> pd.DataFrame:
    """Point-in-polygon assignment. Returns a frame aligned to the input points with ``columns``
    from the matching polygon (NaN when outside every polygon)."""
    import geopandas as gpd

    pts = gpd.GeoDataFrame({"_i": np.arange(len(lon))},
                           geometry=gpd.points_from_xy(lon, lat), crs="EPSG:4326")
    polys = polygons[[*columns, "geometry"]].to_crs("EPSG:4326")
    joined = gpd.sjoin(pts, polys, how="left", predicate="within")
    joined = joined.drop_duplicates("_i").set_index("_i").sort_index()
    return joined[list(columns)].reset_index(drop=True)
