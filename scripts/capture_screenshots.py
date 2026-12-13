"""Static screenshots of the project's interactive outputs for the report (``outputs/screenshots``).

The pipeline writes two interactive HTML maps to ``outputs/maps``; a printed report cannot show them, so this
script renders each with a headless Chromium browser (Edge or Chrome, whichever is installed) and saves a PNG.
The Streamlit review panel is captured too when it is already running on ``--dashboard-url``.

    python scripts/capture_screenshots.py                       # maps only
    python scripts/capture_screenshots.py --dashboard-url http://localhost:8501

Nothing is fetched from the data sources; the maps only load their JavaScript libraries and the OpenStreetMap
basemap tiles from public CDNs, exactly as when a reader opens the HTML file.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.utils.license_guard import stamp_file  # noqa: E402

MAPS = ROOT / "outputs" / "maps"
OUT = ROOT / "outputs" / "screenshots"

BROWSERS = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]

H3_MAP = MAPS / "turkiye_h3_sabit_hiz_interaktif.html"
# Leaflet views of the H3 map: (output name, centre lat/lon, zoom, window size). The HTML opens on the whole
# bounding box, where 5 km² hexagons are invisible, so a temporary copy is opened with only centre/zoom changed.
MAP_VIEWS = [
    ("23_interaktif_h3_harita_turkiye.png", (39.0, 35.3), 7, (2000, 1100)),
    ("24_interaktif_h3_harita_ankara.png", (39.93, 32.85), 9, (1600, 1000)),
]
PANEL = (MAPS / "turkiye_dijital_ucurum_panosu.html", "25_interaktif_tr_ddi_panosu.png", (1600, 1100))
DASHBOARD = ("26_streamlit_inceleme_paneli.png", (1600, 1400))


def find_browser() -> Path:
    for b in BROWSERS:
        if b.exists():
            return b
    for name in ("msedge", "chrome", "chromium", "google-chrome"):
        if (p := shutil.which(name)):
            return Path(p)
    raise SystemExit("No Chromium-based browser (Edge/Chrome) found for headless screenshots.")


def shoot(browser: Path, url: str, out: Path, size: tuple[int, int], budget_ms: int = 20000) -> None:
    with tempfile.TemporaryDirectory() as profile:  # throwaway profile: no user cookies or history
        cmd = [str(browser), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               f"--user-data-dir={profile}", f"--window-size={size[0]},{size[1]}",
               f"--virtual-time-budget={budget_ms}", f"--screenshot={out}", url]
        subprocess.run(cmd, check=True, timeout=180, capture_output=True)
    if not out.exists() or out.stat().st_size < 10_000:
        raise SystemExit(f"Screenshot failed or blank: {out}")
    stamp_file(out)  # CC BY-NC-SA 4.0 notice in the PNG metadata, like every pipeline figure
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")


def crop_to_content(png: Path, pad: int = 12) -> None:
    """Trim the empty page area below/around a Plotly figure (keeps the figure's own licence line)."""
    from PIL import Image, ImageChops

    im = Image.open(png).convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255)))
    # ignore the page footer strip at the very bottom so the crop hugs the figure
    box = diff.crop((0, 0, im.width, im.height - 40)).getbbox()
    if box:
        l, t, r, b = box
        im.crop((max(l - pad, 0), max(t - pad, 0), min(r + pad, im.width), min(b + pad, im.height))).save(png)


def map_view(src: Path, centre: tuple[float, float], zoom: int, tmp: Path) -> Path:
    html = src.read_text(encoding="utf-8")
    html, n1 = re.subn(r"center: \[[-0-9.]+, [-0-9.]+\]", f"center: [{centre[0]}, {centre[1]}]", html, count=1)
    html, n2 = re.subn(r'"zoom": \d+', f'"zoom": {zoom}', html, count=1)
    if not (n1 and n2):
        raise SystemExit(f"Could not set the map view in {src.name}")
    out = tmp / src.name
    out.write_text(html, encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dashboard-url", help="URL of a running Streamlit panel to capture as well")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    if H3_MAP.exists():
        with tempfile.TemporaryDirectory() as tmp:
            for name, centre, zoom, size in MAP_VIEWS:
                shoot(browser, map_view(H3_MAP, centre, zoom, Path(tmp)).as_uri(), OUT / name, size, 25000)
    src, name, size = PANEL
    if src.exists():
        shoot(browser, src.as_uri(), OUT / name, size)
        crop_to_content(OUT / name)
        stamp_file(OUT / name)
    if args.dashboard_url:
        name, size = DASHBOARD
        shoot(browser, args.dashboard_url, OUT / name, size, 30000)
    return 0


if __name__ == "__main__":
    sys.exit(main())
