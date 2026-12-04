import os

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

METHOD_COLORS = {
    "dtd_aewma_raw": "#2a78d6",
    "dtd_aewma_norm": "#1baf7a",
    "dtd_static_mean": "#eb6834",
    "median_only": "#8a8985",
    "aewma": "#2a78d6",
    "static": "#eb6834",
    "dtd_v2_aewma_raw": "#2a78d6",
    "dtd_v2_aewma_norm": "#1baf7a",
    "dtd_v2_static_mean": "#eb6834",
    "dtd_v2_static_raw": "#8a8985",
}
METHOD_LABELS = {
    "dtd_aewma_raw": "AEWMA, raw σ",
    "dtd_aewma_norm": "AEWMA, normalized σ",
    "dtd_static_mean": "Static (mean)",
    "median_only": "median only (no trust)",
    "aewma": "AEWMA",
    "static": "Static (mean)",
    "dtd_v2_aewma_raw": "AEWMA, raw σ (v2)",
    "dtd_v2_aewma_norm": "AEWMA, normalized σ (v2)",
    "dtd_v2_static_mean": "Static, time-averaged (v2)",
    "dtd_v2_static_raw": "Static, literal Eq. 2 sums (v2)",
}
BASELINE_ORDER = ["dtd_aewma_raw", "dtd_aewma_norm", "dtd_static_mean"]
BASELINE_ORDER_V2 = ["dtd_v2_aewma_raw", "dtd_v2_aewma_norm", "dtd_v2_static_mean"]
TEXT_PRIMARY = "#1f1f1e"
TEXT_SECONDARY = "#5f5e5a"
REFERENCE_GRAY = "#8a8985"
GRID_GRAY = "#e4e3df"
NIGHT_GRAY = "#f1f0ec"


def style_axes(ax, title, xlabel, ylabel):
    ax.set_title(title, color=TEXT_PRIMARY, loc="left", fontsize=10)
    ax.set_xlabel(xlabel, color=TEXT_SECONDARY)
    ax.set_ylabel(ylabel, color=TEXT_SECONDARY)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(REFERENCE_GRAY)
    ax.spines["bottom"].set_color(REFERENCE_GRAY)
    ax.tick_params(colors=TEXT_SECONDARY)
    ax.grid(True, axis="y", color=GRID_GRAY, linewidth=0.8)
    ax.set_axisbelow(True)


def make_grid(rows, columns, size):
    fig = plt.figure(figsize=size)
    axes = []
    for row in range(rows):
        row_axes = []
        for column in range(columns):
            row_axes.append(fig.add_subplot(rows, columns, row * columns + column + 1))
        axes.append(row_axes)
    return {"fig": fig, "axes": axes}


def save(fig, folder, name, top=1.0):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    fig.tight_layout(rect=[0, 0, 1, top])
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)
    return path
