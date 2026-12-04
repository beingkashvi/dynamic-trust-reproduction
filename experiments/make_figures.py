import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from experiments import common
from experiments.e3_flash_crash import CRASH_END, CRASH_START
from experiments.e4_beta_sensitivity import beta_values
from experiments.summarize import load_curves

METHOD_LABELS = {"aewma": "AEWMA", "static": "Static (mean)"}
METHOD_COLORS = {"aewma": "#2a78d6", "static": "#eb6834"}
TEXT_PRIMARY = "#1f1f1e"
TEXT_SECONDARY = "#5f5e5a"
REFERENCE_GRAY = "#8a8985"
GRID_GRAY = "#e4e3df"
SHADE = "#f1efe9"
TAU = 0.4
T_SWITCH = 100


def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(REFERENCE_GRAY)
    ax.spines["bottom"].set_color(REFERENCE_GRAY)
    ax.tick_params(colors=TEXT_SECONDARY)
    ax.grid(True, axis="y", color=GRID_GRAY, linewidth=0.8)
    ax.set_axisbelow(True)


def set_titles(ax, title, xlabel, ylabel):
    ax.set_title(title, color=TEXT_PRIMARY, loc="left", fontsize=11)
    ax.set_xlabel(xlabel, color=TEXT_SECONDARY)
    ax.set_ylabel(ylabel, color=TEXT_SECONDARY)


def save(fig, name):
    path = os.path.join(common.FIGURES_DIR, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


def load_summary(key):
    lookup = {}
    config_columns = common.EXPERIMENTS[key]["config_columns"]
    for row in common.read_rows(common.summary_path(key)):
        parts = [row["method"]]
        for column in config_columns:
            parts.append(row[column])
        parts.append(row["metric"])
        entry = {}
        for name in ["mean", "std", "ci_low", "ci_high"]:
            if row[name] == "":
                entry[name] = float("nan")
            else:
                entry[name] = float(row[name])
        entry["n"] = int(row["n"])
        lookup["|".join(parts)] = entry
    return lookup


def stat(lookup, parts):
    return lookup["|".join(parts)]


def tau_line(ax, x_text):
    ax.axhline(TAU, color=REFERENCE_GRAY, linewidth=1, linestyle="--")
    ax.annotate("tau = " + str(TAU), xy=(x_text, TAU), xytext=(0, 4), textcoords="offset points", color=TEXT_SECONDARY, fontsize=9)


def band_plot(ax, rounds, curves, method):
    values = np.array(curves)
    mean = np.mean(values, axis=0)
    std = np.std(values, axis=0)
    color = METHOD_COLORS[method]
    ax.fill_between(rounds, mean - std, mean + std, color=color, alpha=0.18, linewidth=0)
    ax.plot(rounds, mean, color=color, linewidth=2, label=METHOD_LABELS[method] + " (mean of " + str(len(curves)) + " runs, band = 1 std)")


def fig3_whitewashing():
    curves = load_curves("e1")
    fig = plt.figure(figsize=(8, 4.5))
    ax = fig.add_subplot(1, 1, 1)
    first = 80
    for method in common.METHODS:
        window = []
        for curve in curves[method]:
            window.append(curve[first:])
        rounds = np.arange(first, first + len(window[0]))
        band_plot(ax, rounds, window, method)
    tau_line(ax, first + 1)
    ax.axvline(T_SWITCH, color=REFERENCE_GRAY, linewidth=1, linestyle=":")
    ax.annotate("T_switch = " + str(T_SWITCH), xy=(T_SWITCH, 1.02), xytext=(4, 0), textcoords="offset points", color=TEXT_SECONDARY, fontsize=9)
    ax.set_xlim(first, rounds[-1])
    ax.set_ylim(0, 1.08)
    set_titles(ax, "E1 whitewashing: attacker 17 trust", "Round", "Trust score of attacker 17")
    style_axes(ax)
    ax.legend(frameon=False, loc="center right", fontsize=9)
    save(fig, "fig3_whitewashing.png")


def grouped_bars(ax, lookup, gammas, metric, ylabel, title):
    width = 0.38
    positions = np.arange(len(gammas))
    for index in range(len(common.METHODS)):
        method = common.METHODS[index]
        means = []
        lower = []
        upper = []
        for gamma in gammas:
            entry = stat(lookup, [method, gamma, metric])
            means.append(entry["mean"])
            lower.append(entry["mean"] - entry["ci_low"])
            upper.append(entry["ci_high"] - entry["mean"])
        offset = (index - 0.5) * (width + 0.02)
        ax.bar(positions + offset, means, width, color=METHOD_COLORS[method], label=METHOD_LABELS[method])
        ax.errorbar(positions + offset, means, yerr=[lower, upper], fmt="none", ecolor=TEXT_SECONDARY, elinewidth=1, capsize=3)
        for k in range(len(gammas)):
            ax.annotate(str(round(means[k], 1)), xy=(positions[k] + offset, means[k] + upper[k]), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, color=TEXT_PRIMARY)
    labels = []
    for gamma in gammas:
        labels.append(gamma + "x")
    ax.set_xticks(positions)
    ax.set_xticklabels(labels)
    set_titles(ax, title, "Volatility multiplier gamma (rounds 100-139)", ylabel)
    style_axes(ax)
    ax.legend(frameon=False, loc="upper left", fontsize=9)


def fig4_fpr():
    lookup = load_summary("e2")
    gammas = ["1", "2", "3", "4", "5"]
    fig = plt.figure(figsize=(11, 4.5))
    ax = fig.add_subplot(1, 2, 1)
    grouped_bars(ax, lookup, gammas, "fpr_ever", "Honest nodes flagged (%)", "E2 FPR, D12a: ever flagged in rounds 100-139")
    ax.set_ylim(0, 105)
    ax = fig.add_subplot(1, 2, 2)
    grouped_bars(ax, lookup, gammas, "fpr_end", "Honest nodes flagged (%)", "E2 FPR, D12b: flagged at round 139")
    ax.set_ylim(0, 105)
    save(fig, "fig4_fpr_vs_volatility.png")


def fig4b_mis():
    lookup = load_summary("e2")
    gammas = ["1", "2", "3", "4", "5"]
    fig = plt.figure(figsize=(11, 4.5))
    ax = fig.add_subplot(1, 2, 1)
    grouped_bars(ax, lookup, gammas, "mis_mean", "Mean MIS size (nodes)", "E2 mean consensus-set size, rounds 100-139")
    ax.set_ylim(0, 27)
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=9)
    ax = fig.add_subplot(1, 2, 2)
    grouped_bars(ax, lookup, gammas, "mis_min", "Minimum MIS size (nodes)", "E2 smallest consensus set in rounds 100-139")
    ax.set_ylim(0, 27)
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=9)
    save(fig, "fig4b_mis_size.png")


def fig5_flash_crash():
    curves = load_curves("e3")
    fig = plt.figure(figsize=(8, 4.5))
    ax = fig.add_subplot(1, 1, 1)
    ax.axvspan(CRASH_START - 0.5, CRASH_END + 0.5, color=SHADE, linewidth=0)
    ax.annotate("50x volatility (rounds 75-85)", xy=(CRASH_START, 1.02), xytext=(0, 0), textcoords="offset points", color=TEXT_SECONDARY, fontsize=9)
    for method in common.METHODS:
        rounds = np.arange(len(curves[method][0]))
        band_plot(ax, rounds, curves[method], method)
    tau_line(ax, 1)
    ax.set_xlim(0, rounds[-1])
    ax.set_ylim(0, 1.08)
    set_titles(ax, "E3 flash crash: mean honest trust", "Round", "Mean honest trust")
    style_axes(ax)
    ax.legend(frameon=False, loc="lower left", fontsize=9)
    save(fig, "fig5_flash_crash.png")


def heatmap(metric, title, name):
    lookup = load_summary("e4")
    betas = beta_values()
    gammas = ["1", "2", "3", "4", "5"]
    grid = np.zeros((len(betas), len(gammas)))
    for row in range(len(betas)):
        for col in range(len(gammas)):
            grid[row, col] = stat(lookup, ["aewma", "fpr", str(betas[row]), gammas[col], metric])["mean"]
    fig = plt.figure(figsize=(6.5, 9))
    ax = fig.add_subplot(1, 1, 1)
    image = ax.imshow(grid, cmap="Blues", vmin=0, vmax=100, aspect="auto", origin="lower")
    for row in range(len(betas)):
        for col in range(len(gammas)):
            value = grid[row, col]
            if value > 55:
                color = "white"
            else:
                color = TEXT_PRIMARY
            ax.text(col, row, str(round(value, 1)), ha="center", va="center", fontsize=8, color=color)
    gamma_labels = []
    for gamma in gammas:
        gamma_labels.append(gamma + "x")
    beta_labels = []
    for beta in betas:
        beta_labels.append(str(beta))
    ax.set_xticks(np.arange(len(gammas)))
    ax.set_xticklabels(gamma_labels)
    ax.set_yticks(np.arange(len(betas)))
    ax.set_yticklabels(beta_labels)
    ax.tick_params(colors=TEXT_SECONDARY)
    for spine in ax.spines.values():
        spine.set_visible(False)
    bar = fig.colorbar(image, ax=ax, fraction=0.05)
    bar.set_label("Honest nodes flagged (%)", color=TEXT_SECONDARY)
    set_titles(ax, title, "Volatility multiplier gamma", "beta")
    save(fig, name)


def fig6b_ttd():
    lookup = load_summary("e4")
    betas = beta_values()
    means = []
    lower = []
    upper = []
    for beta in betas:
        entry = stat(lookup, ["aewma", "detection", str(beta), "1", "ttd_mean"])
        means.append(entry["mean"])
        lower.append(entry["mean"] - entry["ci_low"])
        upper.append(entry["ci_high"] - entry["mean"])
    fig = plt.figure(figsize=(8, 4.5))
    ax = fig.add_subplot(1, 1, 1)
    ax.errorbar(betas, means, yerr=[lower, upper], color=METHOD_COLORS["aewma"], marker="o", markersize=5, linewidth=2, capsize=3, label="AEWMA")
    top = max(means) + max(upper)
    ax.set_ylim(0, max(3.0, top * 1.2))
    set_titles(ax, "E4 detection sweep: TtD vs beta (gamma = 1, 50 runs each)", "beta", "Mean TtD (rounds)")
    style_axes(ax)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    save(fig, "fig6b_beta_vs_ttd.png")


def line_by_method(ax, lookup, xs, configs, metric):
    for method in common.METHODS:
        means = []
        lower = []
        upper = []
        for config in configs:
            parts = [method]
            for value in config:
                parts.append(value)
            parts.append(metric)
            entry = stat(lookup, parts)
            means.append(entry["mean"])
            lower.append(entry["mean"] - entry["ci_low"])
            upper.append(entry["ci_high"] - entry["mean"])
        ax.errorbar(xs, means, yerr=[lower, upper], color=METHOD_COLORS[method], marker="o", markersize=6, linewidth=2, capsize=3, label=METHOD_LABELS[method])


def fig_e5():
    lookup = load_summary("e5")
    ns = [10, 20, 50, 100]
    configs = [["10", "2"], ["20", "3"], ["50", "8"], ["100", "15"]]
    fig = plt.figure(figsize=(11, 4.5))
    ax = fig.add_subplot(1, 2, 1)
    line_by_method(ax, lookup, ns, configs, "ttd_mean")
    ax.set_xscale("log")
    ax.set_xticks(ns)
    ax.set_xticklabels(["10", "20", "50", "100"])
    ax.set_ylim(bottom=0)
    set_titles(ax, "E5 TtD vs network size (15% attackers)", "N (log scale)", "Mean TtD (rounds)")
    style_axes(ax)
    ax.legend(frameon=False, loc="center right", fontsize=9)
    ax = fig.add_subplot(1, 2, 2)
    line_by_method(ax, lookup, ns, configs, "fpr_ever_5x")
    ax.set_xscale("log")
    ax.set_xticks(ns)
    ax.set_xticklabels(["10", "20", "50", "100"])
    ax.set_ylim(0, 105)
    set_titles(ax, "E5 FPR at 5x vs network size (D12a)", "N (log scale)", "Honest nodes flagged (%)")
    style_axes(ax)
    ax.legend(frameon=False, loc="center right", fontsize=9)
    save(fig, "fig_e5_scalability.png")


def fig_e6():
    lookup = load_summary("e6")
    counts = [3, 5, 7]
    configs = [["3"], ["5"], ["7"]]
    fig = plt.figure(figsize=(8, 4.5))
    ax = fig.add_subplot(1, 1, 1)
    line_by_method(ax, lookup, counts, configs, "ttd_mean")
    ax.set_xticks(counts)
    ax.set_ylim(bottom=0)
    set_titles(ax, "E6 coordinated attack: TtD vs number of attackers (N = 20)", "Number of attackers |A|", "Mean TtD (rounds)")
    style_axes(ax)
    ax.legend(frameon=False, loc="center right", fontsize=9)
    save(fig, "fig_e6_coordinated.png")


def main():
    common.make_dirs()
    fig3_whitewashing()
    fig4_fpr()
    fig4b_mis()
    fig5_flash_crash()
    heatmap("fpr_ever", "E4 AEWMA FPR, D12a ever flagged (50 runs per cell)", "fig6_beta_heatmap_fpr_ever.png")
    heatmap("fpr_end", "E4 AEWMA FPR, D12b flagged at round 139 (50 runs per cell)", "fig6_beta_heatmap_fpr_end.png")
    fig6b_ttd()
    fig_e5()
    fig_e6()


if __name__ == "__main__":
    main()
