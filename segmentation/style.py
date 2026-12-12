"""One look for every chart in the project.

Colours are fixed here so a column or a segment keeps the same colour in
every notebook.  Single-series charts use BLUE.  Charts that show positive
versus negative values use the blue-to-red map with a neutral grey middle.
"""

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

BLUE = "#257de0"
ORANGE = "#f47230"
AQUA = "#00b894"
TEXT = "#191919"
TEXT_SOFT = "#666666"
GRID = "#e3e3e3"

# Fixed order for segments or series; never reshuffled between charts.
SERIES = [BLUE, ORANGE, AQUA]

# Negative values red, zero grey, positive values blue.
DIVERGING = LinearSegmentedColormap.from_list(
    "red_grey_blue", ["#c9302f", "#efefef", "#1757ac"]
)


def apply_style():
    """Set matplotlib defaults: quiet grid and axes, readable text."""
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": GRID,
            "axes.labelcolor": TEXT_SOFT,
            "axes.titlecolor": TEXT,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.axisbelow": True,
            "grid.color": GRID,
            "grid.linewidth": 0.8,
            "xtick.color": TEXT_SOFT,
            "ytick.color": TEXT_SOFT,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "font.size": 10,
            "figure.dpi": 110,
            "savefig.bbox": "tight",
        }
    )
