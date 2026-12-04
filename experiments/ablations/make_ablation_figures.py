import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from dtd.calibration import calibrate
from dtd.config import default_params
from dtd.simulation import make_volatility_schedule, run_simulation
from experiments import common
from experiments.ablations.run_ablations import FIGURES_DIR, SUMMARY_DIR
from experiments.e4_beta_sensitivity import beta_values

SERIES_COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
METHOD_COLORS = {"aewma": "#2a78d6", "static": "#eb6834"}
METHOD_LABELS = {"aewma": "AEWMA", "static": "Static (mean)"}
TEXT_PRIMARY = "#1f1f1e"
TEXT_SECONDARY = "#5f5e5a"
REFERENCE_GRAY = "#8a8985"
GRID_GRAY = "#e4e3df"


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


def save(fig, name):
    os.makedirs(FIGURES_DIR, exist_ok=True)
    path = os.path.join(FIGURES_DIR, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


def load_lookup():
    lookup = {}
    for row in common.read_rows(os.path.join(SUMMARY_DIR, "all_summary.csv")):
        parts = [row["ablation"], row["config"], row["experiment"], row["method"], row["sweep"], row["beta"], row["gamma"], row["n_attackers"], row["metric"]]
        lookup["|".join(parts)] = row
    return lookup


def entry(lookup, ablation, config, experiment, method, setting, metric):
    parts = [ablation, config, experiment, method]
    for column in ["sweep", "beta", "gamma", "n_attackers"]:
        parts.append(setting.get(column, ""))
    parts.append(metric)
    row = lookup["|".join(parts)]
    values = {}
    for name in ["mean", "ci_low", "ci_high"]:
        if row[name] == "":
            values[name] = float("nan")
        else:
            values[name] = float(row[name])
    return values


def series(lookup, ablation, config, experiment, method, settings, metric):
    means = []
    lower = []
    upper = []
    for setting in settings:
        values = entry(lookup, ablation, config, experiment, method, setting, metric)
        means.append(values["mean"])
        lower.append(values["mean"] - values["ci_low"])
        upper.append(values["ci_high"] - values["mean"])
    result = {}
    result["means"] = means
    result["yerr"] = [lower, upper]
    return result


def fig_fpr_vs_gamma(lookup):
    readings = [
        {"ablation": "default", "config": "default", "label": "default (std, raw sigma)"},
        {"ablation": "A1", "config": "gamma_variance", "label": "A1 gamma on variance"},
        {"ablation": "A2", "config": "sigma_normalized", "label": "A2 normalized sigma"},
        {"ablation": "A11", "config": "variance_normalized", "label": "A11 both (paper-favourable)"},
    ]
    gammas = [1, 2, 3, 4, 5]
    settings = []
    for gamma in gammas:
        settings.append({"gamma": str(gamma)})
    fig = plt.figure(figsize=(11, 8))
    panel = 0
    for metric in ["fpr_d12a_w", "fpr_d12c_w"]:
        for method in common.METHODS:
            panel = panel + 1
            ax = fig.add_subplot(2, 2, panel)
            for index in range(len(readings)):
                reading = readings[index]
                data = series(lookup, reading["ablation"], reading["config"], "e2", method, settings, metric)
                ax.errorbar(gammas, data["means"], yerr=data["yerr"], color=SERIES_COLORS[index], marker="o", markersize=5, linewidth=2, capsize=3, label=reading["label"])
            if metric == "fpr_d12a_w":
                name = "D12a ever flagged"
            else:
                name = "D12c per-round rate"
            style_axes(ax, METHOD_LABELS[method] + ": FPR " + name, "Volatility multiplier gamma (rounds 100-139)", "Honest nodes flagged (%)")
            ax.set_xticks(gammas)
            ax.set_ylim(-3, 103)
            ax.annotate("lines at 0 overlap: A1, A2 and A11 flag no honest node", xy=(1, 8), color=TEXT_SECONDARY, fontsize=8)
            if panel == 1:
                ax.legend(frameon=False, loc="upper left", fontsize=8)
    save(fig, "a1_a2_a11_fpr_vs_gamma.png")


def fig_theta(lookup):
    multipliers = [2, 3, 5, 10]
    sources = {2: ["A3", "theta_x2"], 3: ["default", "default"], 5: ["A3", "theta_x5"], 10: ["A3", "theta_x10"]}
    setting = {"gamma": "5"}
    fig = plt.figure(figsize=(11, 4.5))
    ax = fig.add_subplot(1, 2, 1)
    for method in common.METHODS:
        means = []
        lower = []
        upper = []
        for multiplier in multipliers:
            values = entry(lookup, sources[multiplier][0], sources[multiplier][1], "e2", method, setting, "mis_mean_w")
            means.append(values["mean"])
            lower.append(values["mean"] - values["ci_low"])
            upper.append(values["ci_high"] - values["mean"])
        ax.errorbar(multipliers, means, yerr=[lower, upper], color=METHOD_COLORS[method], marker="o", markersize=6, linewidth=2, capsize=3, label=METHOD_LABELS[method])
    style_axes(ax, "Mean MIS size at 5x (E2, rounds 100-139)", "theta multiplier (theta = m x mu; default m = 3)", "Mean MIS size (nodes)")
    ax.set_xticks(multipliers)
    ax.set_ylim(0, 22)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    ax = fig.add_subplot(1, 2, 2)
    for method in common.METHODS:
        for metric in ["fpr_d12a_w", "fpr_d12c_w"]:
            means = []
            lower = []
            upper = []
            for multiplier in multipliers:
                values = entry(lookup, sources[multiplier][0], sources[multiplier][1], "e2", method, setting, metric)
                means.append(values["mean"])
                lower.append(values["mean"] - values["ci_low"])
                upper.append(values["ci_high"] - values["mean"])
            if metric == "fpr_d12a_w":
                style = "-"
                name = "D12a"
            else:
                style = "--"
                name = "D12c"
            ax.errorbar(multipliers, means, yerr=[lower, upper], color=METHOD_COLORS[method], linestyle=style, marker="o", markersize=6, linewidth=2, capsize=3, label=METHOD_LABELS[method] + " " + name)
    style_axes(ax, "Honest FPR at 5x (E2)", "theta multiplier (theta = m x mu; default m = 3)", "Honest nodes flagged (%)")
    ax.set_xticks(multipliers)
    ax.set_ylim(-3, 103)
    ax.legend(frameon=False, loc="center right", fontsize=9)
    save(fig, "a3_theta_mis_fpr.png")


def delta_sources():
    sources = []
    sources.append({"delta": 0.1, "ablation": "A9", "config": "delta_0.1"})
    sources.append({"delta": 0.3, "ablation": "A9", "config": "delta_0.3"})
    sources.append({"delta": 1.0, "ablation": "A9", "config": "delta_1.0"})
    sources.append({"delta": 3.0, "ablation": "default", "config": "default"})
    return sources


def fig_delta(lookup):
    sources = delta_sources()
    fig = plt.figure(figsize=(14, 4.5))
    ax = fig.add_subplot(1, 3, 1)
    deltas = []
    for source in sources:
        deltas.append(source["delta"])
    for method in common.METHODS:
        means = []
        lower = []
        upper = []
        for source in sources:
            values = entry(lookup, source["ablation"], source["config"], "e1", method, {}, "ttd_mean")
            means.append(values["mean"])
            lower.append(values["mean"] - values["ci_low"])
            upper.append(values["ci_high"] - values["mean"])
        ax.errorbar(deltas, means, yerr=[lower, upper], color=METHOD_COLORS[method], marker="o", markersize=6, linewidth=2, capsize=3, label=METHOD_LABELS[method])
    ax.axhline(41, color=REFERENCE_GRAY, linewidth=1, linestyle="--")
    ax.annotate("never detected (TtD = 41, D9)", xy=(0.1, 41), xytext=(0, 4), textcoords="offset points", color=TEXT_SECONDARY, fontsize=8)
    ax.set_xscale("log")
    ax.set_xticks(deltas)
    ax.set_xticklabels(["0.1", "0.3", "1.0", "3.0"])
    ax.set_ylim(0, 46)
    style_axes(ax, "E1 TtD vs attack size delta", "delta (log scale; 3.0 = default)", "Mean TtD (rounds)")
    ax.legend(frameon=False, loc="center right", fontsize=9)

    ax = fig.add_subplot(1, 3, 2)
    counts = [3, 5, 7]
    for index in range(len(sources)):
        source = sources[index]
        settings = []
        for count in counts:
            settings.append({"n_attackers": str(count)})
        data = series(lookup, source["ablation"], source["config"], "e6", "aewma", settings, "ttd_mean")
        ax.errorbar(counts, data["means"], yerr=data["yerr"], color=SERIES_COLORS[index], marker="o", markersize=6, linewidth=2, capsize=3, label="delta = " + str(source["delta"]))
    data = series(lookup, "A2", "sigma_normalized", "e6", "aewma", settings, "ttd_mean")
    ax.errorbar(counts, data["means"], yerr=data["yerr"], color=TEXT_SECONDARY, linestyle="--", marker="s", markersize=5, linewidth=2, capsize=3, label="delta = 3.0, normalized sigma (A2)")
    ax.set_xticks(counts)
    ax.set_ylim(0, 46)
    style_axes(ax, "E6 AEWMA TtD vs number of attackers", "|A| (N = 20)", "Mean TtD (rounds)")
    ax.legend(frameon=False, loc="center right", fontsize=9)

    ax = fig.add_subplot(1, 3, 3)
    betas = beta_values()
    for index in range(len(sources)):
        source = sources[index]
        settings = []
        for beta in betas:
            settings.append({"sweep": "detection", "beta": str(beta), "gamma": "1"})
        data = series(lookup, source["ablation"], source["config"], "e4", "aewma", settings, "ttd_mean")
        ax.errorbar(betas, data["means"], yerr=data["yerr"], color=SERIES_COLORS[index], marker="o", markersize=4, linewidth=2, capsize=2, label="delta = " + str(source["delta"]))
    data = series(lookup, "A2", "sigma_normalized", "e4", "aewma", settings, "ttd_mean")
    ax.errorbar(betas, data["means"], yerr=data["yerr"], color=TEXT_SECONDARY, linestyle="--", marker="s", markersize=4, linewidth=2, capsize=2, label="delta = 3.0, normalized sigma (A2)")
    ax.set_ylim(0, 46)
    style_axes(ax, "E4 AEWMA TtD vs beta (gamma = 1)", "beta", "Mean TtD (rounds)")
    ax.legend(frameon=False, loc="center right", fontsize=9)
    save(fig, "a9_delta_ttd.png")


def fig_alpha_trace():
    base = calibrate(default_params())
    normalized = common.params_with(base, {"sigma_mode": "normalized"})
    schedule = make_volatility_schedule(base["T"], base["T_switch"], base["T"] - 1, 5.0)
    panels = [
        {"title": "E1 whitewashing (attack from round 100), seed 0", "schedule": {}, "attack": True},
        {"title": "E2 5x volatility from round 100 (no attack), seed 0", "schedule": schedule, "attack": False},
    ]
    fig = plt.figure(figsize=(11, 4.5))
    for index in range(len(panels)):
        panel = panels[index]
        ax = fig.add_subplot(1, 2, index + 1)
        raw_run = run_simulation(base, "aewma", 0, panel["schedule"], panel["attack"])
        normalized_run = run_simulation(normalized, "aewma", 0, panel["schedule"], panel["attack"])
        rounds = np.arange(base["T"])
        ax.plot(rounds, raw_run["alpha"], color=SERIES_COLORS[0], linewidth=2, label="raw sigma (D6 default)")
        ax.plot(rounds, normalized_run["alpha"], color=SERIES_COLORS[2], linewidth=2, label="normalized sigma (A2)")
        ax.axvline(base["T_switch"], color=REFERENCE_GRAY, linewidth=1, linestyle=":")
        ax.set_ylim(0, 0.9)
        ax.set_xlim(0, base["T"] - 1)
        style_axes(ax, panel["title"], "Round", "alpha_t")
        ax.legend(frameon=False, loc="lower left", fontsize=9)
    save(fig, "a2_alpha_trace.png")


def main():
    lookup = load_lookup()
    fig_fpr_vs_gamma(lookup)
    fig_theta(lookup)
    fig_delta(lookup)
    fig_alpha_trace()


if __name__ == "__main__":
    main()
