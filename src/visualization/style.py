"""Shared, validated chart style (light print surface) for every static figure.

Palette = reference data-viz palette (CVD-validated categorical order, single-hue sequential,
blue<->red diverging with a neutral gray midpoint). Identity colours are fixed per entity:
Kentsel = slot 1 blue, Kırsal = slot 2 orange, M-Lab NDT = slot 3 aqua.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, ListedColormap  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
NEUTRAL = "#f0efec"

BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
CATEGORICAL = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]
CLASS_COLORS = {"Kentsel": BLUE, "Kırsal": ORANGE}
METHOD_COLORS = {"Ookla": BLUE, "M-Lab NDT": AQUA}

BLUE_RAMP = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7", "#3987e5", "#2a78d6",
             "#256abf", "#1c5cab", "#184f95", "#104281", "#0d366b"]
SEQ_BLUE = LinearSegmentedColormap.from_list("seq_blue", BLUE_RAMP)
SEQ_ORANGE = LinearSegmentedColormap.from_list("seq_orange", ["#fde7dc", "#f7b394", "#eb6834", "#b8461b", "#7a2c0e"])
DIVERGING = LinearSegmentedColormap.from_list("div_blue_red", ["#104281", "#3987e5", "#9ec5f4", NEUTRAL,
                                                                "#f2a3a2", "#e34948", "#9e2726"])
LISA_COLORS = {"HH": RED, "LL": BLUE, "HL": "#f2a3a2", "LH": "#9ec5f4", "Anlamsız": GRID}


def apply_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"], "font.size": 9,
        "axes.edgecolor": AXIS, "axes.labelcolor": INK_2, "axes.titlecolor": INK, "axes.titlesize": 11,
        "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK_2, "ytick.labelcolor": INK_2,
        "legend.frameon": False, "legend.fontsize": 8.5, "lines.linewidth": 2.0, "patch.linewidth": 0,
        "figure.dpi": 110,
    })


def map_axes(ax) -> None:
    ax.set_axis_off()
    ax.set_aspect("equal")


apply_style()
__all__ = ["plt", "ListedColormap"]
