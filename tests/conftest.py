import numpy as np
import pandas as pd
import pytest

from src.utils.geo_utils import latlng_to_h3, lonlat_to_quadkey


@pytest.fixture
def synthetic_tiles() -> pd.DataFrame:
    """Small Ookla-like tile table around Ankara with population and urban/rural labels."""
    rng = np.random.default_rng(1)
    n = 400
    lon = rng.uniform(32.4, 33.2, n)
    lat = rng.uniform(39.6, 40.2, n)
    urban = rng.random(n) < 0.5
    speed = np.exp(np.where(urban, np.log(60), np.log(25)) + rng.normal(0, 0.4, n))
    return pd.DataFrame({
        "quadkey": [lonlat_to_quadkey(a, b, 16) for a, b in zip(lon, lat)],
        "lon": lon, "lat": lat,
        "download_mbps": speed, "upload_mbps": speed / 3, "latency_ms": rng.uniform(10, 60, n),
        "tests": rng.integers(1, 40, n), "devices": rng.integers(1, 10, n),
        "net_type": "fixed", "year_quarter": "2024Q1",
        "h3_r7": latlng_to_h3(lat, lon, 7), "h3_r8": latlng_to_h3(lat, lon, 8),
        "tile_pop": np.where(urban, rng.uniform(200, 900, n), rng.uniform(1, 30, n)),
        "urban_rural": np.where(urban, "Kentsel", "Kırsal"),
        "country_code": "TR",
    })
