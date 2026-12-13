"""Shared, validated chart style (light print surface) for every static figure.

Palette = reference data-viz palette (CVD-validated categorical order, single-hue sequential,
blue<->red diverging with a neutral gray midpoint). Identity colours are fixed per entity:
Kentsel = slot 1 blue, Kırsal = slot 2 orange, M-Lab NDT = slot 3 aqua.
"""
from __future__ import annotations

import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, ListedColormap  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.ticker import Formatter  # noqa: E402

from src.utils import license_guard  # noqa: E402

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


# --------------------------------------------------------------------------- Turkish number typography
# Plotting code formats numbers the English way (0.46, 1,780, 57%, -0.2); save_figure rewrites every text in the
# figure as the report prints numbers (TDK): 0,46  1.780  %57  −0,2. Text already written the Turkish way (0,05)
# is left alone, as are numbers glued to letters (2024Q1, log10, H3). Four-digit numbers are grouped only when the
# code grouped them (f"{x:,}"), so year ticks stay 2019, 2020.
MINUS = "\u2212"
_NUMBER = re.compile(r"(?<![\w.,])([-\u2212]?)([1-9]\d{0,2}(?:,\d{3})+|\d+)(\.\d+)?(?!\w)")
_PERCENT = re.compile(r"(?<![\w%])(\u2212?\d[\d.,]*)\s?%")


def tr_text(s: str) -> str:
    """'KS D = 0.46 (p < 0.001)' -> 'KS D = 0,46 (p < 0,001)'; '57%' -> '%57'; '12,345' -> '12.345'."""
    if not s or not any(c.isdigit() for c in s):
        return s
    math = "$" in s                      # mathtext: a bare comma would get a thin space after it

    def number(m: re.Match) -> str:
        sign, whole, frac = m.group(1), m.group(2), m.group(3) or ""
        digits = whole.replace(",", "")
        if "," in whole or len(digits) >= 5:
            digits = f"{int(digits):,}".replace(",", ".")
        sign = sign if math else (MINUS if sign else "")   # mathtext already draws '-' as a minus sign
        return sign + digits + (("{,}" if math else ",") + frac[1:] if frac else "")

    s = _NUMBER.sub(number, s)
    return s if math else _PERCENT.sub(r"%\1", s)


class TurkishFormatter(Formatter):
    """Wraps a tick formatter and passes each label through tr_text (labels are made at draw time)."""

    def __init__(self, inner: Formatter) -> None:
        self.inner = inner

    def __getattr__(self, name: str):
        if name == "inner":
            raise AttributeError(name)
        return getattr(self.inner, name)

    def set_axis(self, axis) -> None:
        super().set_axis(axis)
        self.inner.set_axis(axis)

    def set_locs(self, locs) -> None:
        self.inner.set_locs(locs)

    def __call__(self, x, pos=None) -> str:
        return tr_text(self.inner(x, pos))

    def format_ticks(self, values) -> list[str]:
        return [tr_text(s) for s in self.inner.format_ticks(values)]

    def get_offset(self) -> str:
        return tr_text(self.inner.get_offset())

    def format_data(self, value) -> str:
        return tr_text(self.inner.format_data(value))

    def format_data_short(self, value) -> str:
        return tr_text(self.inner.format_data_short(value))


def localize_numbers(fig) -> None:
    """Turkish number typography for every text and tick label of ``fig``; runs once per figure."""
    if getattr(fig, "_tr_numbers", False):
        return
    fig._tr_numbers = True
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if not isinstance(axis.get_major_formatter(), TurkishFormatter):   # shared axes share formatters
                axis.set_major_formatter(TurkishFormatter(axis.get_major_formatter()))
            if not isinstance(axis.get_minor_formatter(), TurkishFormatter):
                axis.set_minor_formatter(TurkishFormatter(axis.get_minor_formatter()))
    for t in fig.findobj(Text):
        new = tr_text(t.get_text())
        if new != t.get_text():
            t.set_text(new)


def save_figure(fig, path, **kwargs):
    """license_guard.save_figure with Turkish numbers; the licence footer is added afterwards, so 'CC BY-NC-SA 4.0'
    keeps its version number."""
    localize_numbers(fig)
    return license_guard.save_figure(fig, path, **kwargs)


apply_style()
__all__ = ["plt", "ListedColormap", "save_figure", "tr_text"]
