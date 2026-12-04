import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from benchmark import harness
from benchmark import plot_style as style
from benchmark.operating_curves import draw_curves, lookup_rows
from benchmark.scorecard import OPERATING_PATH, SCORECARD_PATH, load_scorecard
from experiments import common

SUMMARY_FIGURES_DIR = os.path.join(common.ROOT, "results", "summary_figures")
PHASE2_RAW = os.path.join(common.ROOT, "results", "phase2", "raw")
PHASE3_SUMMARY = os.path.join(common.ROOT, "results", "phase3", "summary", "all_summary.csv")
PHASE4_RAW = os.path.join(common.ROOT, "results", "phase4", "raw")
TAU = 0.4


def e1_curves():
    curves = {"aewma": [], "static": []}
    for row in common.read_rows(os.path.join(PHASE2_RAW, "e1_whitewashing_curves.csv")):
        values = []
        t = 0
        while "t" + str(t) in row:
            values.append(float(row["t" + str(t)]))
            t = t + 1
        curves[row["method"]].append(values)
    return curves


def figure_e1():
    curves = e1_curves()
    grid = style.make_grid(1, 1, (8, 4.2))
    ax = grid["axes"][0][0]
    first = 80
    for method in ["aewma", "static"]:
        matrix = np.array(curves[method])[:, first:]
        rounds = np.arange(first, first + matrix.shape[1])
        ax.fill_between(rounds, np.percentile(matrix, 5, axis=0), np.percentile(matrix, 95, axis=0), color=style.METHOD_COLORS[method], alpha=0.15, linewidth=0)
        ax.plot(rounds, np.mean(matrix, axis=0), color=style.METHOD_COLORS[method], linewidth=2, label=style.METHOD_LABELS[method] + ": mean of 100 runs, 5-95% band")
    ax.axhline(TAU, color=style.REFERENCE_GRAY, linestyle=":", linewidth=1)
    ax.text(first + 1, TAU + 0.02, "τ = 0.4 (flagged below)", color=style.TEXT_SECONDARY, fontsize=8)
    ax.axvline(100, color=style.REFERENCE_GRAY, linestyle="--", linewidth=1)
    ax.text(100.5, 0.97, "attack starts (round 100)", color=style.TEXT_SECONDARY, fontsize=8, va="top")
    style.style_axes(ax, "Synthetic whitewashing (E1): trust of an attacker that was honest for 100 rounds", "round", "attacker trust")
    ax.set_ylim(0, 1.0)
    ax.legend(loc="center right", frameon=False, fontsize=8)
    return style.save(grid["fig"], SUMMARY_FIGURES_DIR, "1_synthetic_whitewashing.png")


def phase3_lookup():
    lookup = {}
    for row in common.read_rows(PHASE3_SUMMARY):
        key = "|".join([row["ablation"], row["config"], row["experiment"], row["method"], row["gamma"], row["metric"]])
        lookup[key] = row
    return lookup


def phase3_value(lookup, ablation, config, experiment, method, gamma, metric):
    row = lookup["|".join([ablation, config, experiment, method, gamma, metric])]
    if row["mean"] == "":
        return None
    return float(row["mean"])


def figure_fpr_vs_gamma():
    lookup = phase3_lookup()
    readings = [
        {"ablation": "default", "config": "default", "label": "literal reading (std ×γ, raw σ)", "style": "-"},
        {"ablation": "A11", "config": "variance_normalized", "label": "paper-favourable reading (A11)", "style": "--"},
    ]
    gammas = ["1", "2", "3", "4", "5"]
    grid = style.make_grid(1, 1, (8, 4.2))
    ax = grid["axes"][0][0]
    for reading in readings:
        for method in ["aewma", "static"]:
            values = []
            for gamma in gammas:
                values.append(phase3_value(lookup, reading["ablation"], reading["config"], "e2", method, gamma, "fpr_d12a_w"))
            ax.plot([1, 2, 3, 4, 5], values, color=style.METHOD_COLORS[method], linestyle=reading["style"], marker="o", markersize=5, linewidth=2, label=style.METHOD_LABELS[method] + ", " + reading["label"])
    ax.scatter([5, 5], [0.4, 7.1], marker="D", s=50, facecolors="white", edgecolors=[style.METHOD_COLORS["aewma"], style.METHOD_COLORS["static"]], linewidths=1.5, zorder=4, label="paper's values at 5× (0.4% / 7.1%)")
    ax.text(3.05, 12, "Paper-favourable reading (dashed): 0% for both\nmethods at every γ, so the dashed lines lie on 0.", fontsize=8, color=style.TEXT_SECONDARY)
    style.style_axes(ax, "Synthetic volatility (E2): honest nodes flagged at least once (D12a)", "volatility multiplier γ", "honest nodes flagged (%)")
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    return style.save(grid["fig"], SUMMARY_FIGURES_DIR, "2_synthetic_fpr_vs_gamma.png")


def figure_tradeoff():
    lookup = phase3_lookup()
    readings = [
        {"ablation": "default", "config": "default", "label": "literal reading; also θ = 2μ / 10μ (A3),\ntrust vs all nodes (A4), remove slashed (A8)"},
        {"ablation": "A3", "config": "theta_x2", "label": ""},
        {"ablation": "A3", "config": "theta_x10", "label": ""},
        {"ablation": "A4", "config": "trust_all", "label": ""},
        {"ablation": "A8", "config": "remove_slashed", "label": ""},
        {"ablation": "A1", "config": "gamma_variance", "label": "γ on variance (A1)"},
        {"ablation": "A2", "config": "sigma_normalized", "label": "normalized σ (A2)"},
        {"ablation": "A11", "config": "variance_normalized", "label": "A1 + A2 (A11)", "offset": (8, 8)},
    ]
    grid = style.make_grid(1, 1, (8, 4.6))
    ax = grid["axes"][0][0]
    for reading in readings:
        x = phase3_value(lookup, reading["ablation"], reading["config"], "e3", "aewma", "", "recovery_rounds")
        y = phase3_value(lookup, reading["ablation"], reading["config"], "e3", "aewma", "", "stake_lost_w")
        ax.scatter([x], [y], color=style.METHOD_COLORS["aewma"], s=50, edgecolors="white", linewidths=1, zorder=3)
        if reading["label"] != "":
            ax.annotate(reading["label"], (x, y), textcoords="offset points", xytext=reading.get("offset", (8, -22)), fontsize=8, color=style.TEXT_SECONDARY)
    ax.axvspan(0, 5, color=style.NIGHT_GRAY, linewidth=0, zorder=0)
    ax.text(0.3, 50, "paper's claim:\nrecovery in 3-5 rounds", fontsize=8, color=style.TEXT_SECONDARY)
    style.style_axes(ax, "Synthetic flash crash (E3), AEWMA: recovery speed vs honest stake lost, one point per reading", "rounds to recover after the crash (lower = faster)", "honest stake lost (%)")
    ax.set_xlim(0, 11)
    ax.set_ylim(-5, 110)
    ax.text(10.9, 70, "Static never recovers in any\nreading (0 of 30 runs).", ha="right", fontsize=8, color=style.TEXT_SECONDARY)
    return style.save(grid["fig"], SUMMARY_FIGURES_DIR, "3_synthetic_recovery_vs_stake.png")


def scorecard_lookup():
    lookup = {}
    for row in load_scorecard(SCORECARD_PATH):
        lookup["|".join([row["method"], row["window"], row["variable"], row["config"]])] = row
    return lookup


def score(lookup, method, window, variable, config, metric):
    key = "|".join([method, window, variable, config])
    if key not in lookup or lookup[key][metric] == "":
        return None
    return float(lookup[key][metric])


def figure_iot_detection():
    lookup = scorecard_lookup()
    sizes = [2, 5, 10, 20]
    grid = style.make_grid(1, 2, (12, 4.4))
    for index in range(2):
        window = ["A", "B"][index]
        ax = grid["axes"][0][index]
        for method in style.BASELINE_ORDER:
            for sign_entry in [{"text": "+", "style": "-", "label": " (+δ)"}, {"text": "-", "style": "--", "label": " (−δ)"}]:
                values = []
                for size in sizes:
                    values.append(score(lookup, method, window, "temperature", "bias_" + sign_entry["text"] + str(size) + "s", "detection_rate"))
                ax.plot(sizes, values, color=style.METHOD_COLORS[method], linestyle=sign_entry["style"], marker="o", markersize=5, linewidth=2, label=style.METHOD_LABELS[method] + sign_entry["label"])
        ax.set_xscale("log")
        ax.minorticks_off()
        ax.set_xticks(sizes)
        ax.set_xticklabels(["2", "5", "10", "20"])
        ax.axvline(8.7, color=style.REFERENCE_GRAY, linestyle=":", linewidth=1)
        ax.set_ylim(-5, 105)
        style.style_axes(ax, "Window " + window + (" (development)" if window == "A" else " (held-out)") + ": constant bias, |A| = 3, temperature", "bias size |δ| (units of s; dotted = 8.7 s threshold)", "attackers detected (%)")
    grid["axes"][0][0].legend(loc="upper left", frameon=False, fontsize=7)
    return style.save(grid["fig"], SUMMARY_FIGURES_DIR, "4_iot_detection_vs_bias.png")


def figure_iot_drift():
    lookup = scorecard_lookup()
    configs = ["drift_+20s_in_12h", "drift_-20s_in_12h", "drift_+20s_in_48h", "drift_-20s_in_48h"]
    names = ["+, 12 h ramp", "−, 12 h ramp", "+, 48 h ramp", "−, 48 h ramp"]
    width = 0.26
    grid = style.make_grid(1, 2, (12, 4.4))
    for panel in range(2):
        window = ["A", "B"][panel]
        ax = grid["axes"][0][panel]
        for index in range(len(style.BASELINE_ORDER)):
            method = style.BASELINE_ORDER[index]
            for position in range(len(configs)):
                x = position + (index - 1) * width
                value = score(lookup, method, window, "temperature", configs[position], "bias_at_detection_s")
                rate = score(lookup, method, window, "temperature", configs[position], "detection_rate")
                label = None
                if position == 0:
                    label = style.METHOD_LABELS[method]
                if value is None:
                    ax.text(x, 1, "none", ha="center", fontsize=7, color=style.TEXT_SECONDARY, rotation=90)
                    continue
                ax.bar(x, value, width=width - 0.03, color=style.METHOD_COLORS[method], label=label)
                ax.text(x, value + 1, str(int(round(rate))) + "%", ha="center", fontsize=7, color=style.TEXT_SECONDARY)
        ax.axhline(8.7, color=style.REFERENCE_GRAY, linestyle=":", linewidth=1)
        ax.set_xticks([0, 1, 2, 3])
        ax.set_xticklabels(names)
        style.style_axes(ax, "Window " + window + ": drift reaching 20 s (label = % of attackers caught)", "", "bias when first caught (units of s)")
    grid["axes"][0][0].legend(loc="upper right", frameon=False, fontsize=8)
    return style.save(grid["fig"], SUMMARY_FIGURES_DIR, "5_iot_drift_bias_at_detection.png")


def figure_operating():
    lookup = lookup_rows(load_scorecard(OPERATING_PATH))
    grid = style.make_grid(1, 2, (12, 4.4))
    draw_curves(grid["axes"][0][0], lookup, "event_gradient", "bias_+5s", "detection_rate", False)
    grid["axes"][0][0].text(0.3, 0.2, "Static: no false flags and at most 1% detected at every target", transform=grid["axes"][0][0].transAxes, fontsize=8, color=style.TEXT_SECONDARY)
    style.style_axes(grid["axes"][0][0], "Detection of a +5 s bias vs false flags", "honest FPR during a spatial gradient event (%)", "attackers detected (%)")
    draw_curves(grid["axes"][0][1], lookup, "event_gradient", "drift_+20s_in_12h", "bias_at_detection_s", True)
    style.style_axes(grid["axes"][0][1], "Drift bias at detection vs false flags", "honest FPR during a spatial gradient event (%)", "bias when first caught (units of s)")
    grid["axes"][0][0].legend(loc="best", frameon=False, fontsize=8)
    grid["fig"].suptitle("Operating curves, Window A temperature (one point per trust target 0.80-0.97)", x=0.01, ha="left", fontsize=11, color=style.TEXT_PRIMARY)
    return style.save(grid["fig"], SUMMARY_FIGURES_DIR, "6_iot_operating_curve.png", 0.93)


def figure_i0_timeline():
    series = {}
    for row in common.read_rows(os.path.join(PHASE4_RAW, "i0_curves.csv")):
        if row["variable"] != "temperature":
            continue
        if row["method"] not in series:
            series[row["method"]] = {"round": [], "timestamp": [], "sigma": [], "alpha": [], "mis_size": []}
        entry = series[row["method"]]
        entry["round"].append(int(row["round"]))
        entry["timestamp"].append(row["timestamp"])
        entry["sigma"].append(float(row["sigma"]))
        entry["alpha"].append(float(row["alpha"]))
        entry["mis_size"].append(float(row["mis_size"]))
    names = {"aewma_raw": "dtd_aewma_raw", "aewma_norm": "dtd_aewma_norm", "static": "dtd_static_mean"}
    grid = style.make_grid(3, 1, (11, 7.5))
    panels = [
        {"series": "sigma", "title": "Spread across sensors σ_t (°C): low at night, high in the afternoon", "ylabel": "°C", "methods": ["aewma_raw"]},
        {"series": "alpha", "title": "AEWMA forgetting rate α_t (falls when σ_t rises)", "ylabel": "α", "methods": ["aewma_raw", "aewma_norm"]},
        {"series": "mis_size", "title": "Consensus-set size |C_t| (48 sensors)", "ylabel": "sensors", "methods": ["aewma_raw", "aewma_norm", "static"]},
    ]
    first = 576
    for index in range(3):
        panel = panels[index]
        ax = grid["axes"][index][0]
        stamps = series["aewma_raw"]["timestamp"]
        in_night = False
        night_start = first
        for t in range(first, len(stamps)):
            hour = int(stamps[t][11:13])
            night = hour >= 19 or hour < 7
            if night and not in_night:
                night_start = t
                in_night = True
            if in_night and (not night or t == len(stamps) - 1):
                ax.axvspan(night_start / 288.0, t / 288.0, color=style.NIGHT_GRAY, linewidth=0, zorder=0)
                in_night = False
        for method in panel["methods"]:
            values = series[method][panel["series"]]
            xs = []
            ys = []
            for t in range(first, len(values)):
                xs.append(t / 288.0)
                ys.append(values[t])
            color = style.METHOD_COLORS[names[method]]
            label = style.METHOD_LABELS[names[method]]
            if panel["series"] == "sigma":
                color = style.TEXT_SECONDARY
                label = "σ_t"
            ax.plot(xs, ys, color=color, linewidth=1.1, label=label)
        style.style_axes(ax, panel["title"], "", panel["ylabel"])
        if index == 2:
            ax.set_xlabel("day of Window A (evaluation days 3-7; shaded 19:00-07:00)", color=style.TEXT_SECONDARY)
            ax.legend(loc="lower right", frameon=False, fontsize=8, ncol=3)
    return style.save(grid["fig"], SUMMARY_FIGURES_DIR, "7_iot_normal_operation_timeline.png")


def main():
    figure_e1()
    figure_fpr_vs_gamma()
    figure_tradeoff()
    figure_iot_detection()
    figure_iot_drift()
    figure_operating()
    figure_i0_timeline()


if __name__ == "__main__":
    main()
