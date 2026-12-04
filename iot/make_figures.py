import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm

from experiments import common
from iot import experiments as ex
from iot.calibrate_real import PHASE4_DIR, SUMMARY_DIR, load_dataset

FIGURES_DIR = os.path.join(PHASE4_DIR, "figures")
METHOD_COLORS = {"aewma_raw": "#2a78d6", "static": "#eb6834", "aewma_norm": "#1baf7a"}
METHOD_LABELS = {"aewma_raw": "AEWMA, raw σ", "aewma_norm": "AEWMA, normalized σ", "static": "Static (mean)"}
METHOD_ORDER = ["aewma_raw", "aewma_norm", "static"]
TEXT_PRIMARY = "#1f1f1e"
TEXT_SECONDARY = "#5f5e5a"
REFERENCE_GRAY = "#8a8985"
GRID_GRAY = "#e4e3df"
NIGHT_GRAY = "#f1f0ec"
SENSOR_GRAY = "#b9b8b3"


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


def save(fig, name, top=1.0):
    os.makedirs(FIGURES_DIR, exist_ok=True)
    path = os.path.join(FIGURES_DIR, name)
    fig.tight_layout(rect=[0, 0, 1, top])
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


def load_lookup():
    lookup = {}
    for row in common.read_rows(os.path.join(SUMMARY_DIR, "all_summary.csv")):
        parts = [row["experiment"], row["variable"], row["config"], row["method"], row["metric"]]
        lookup["|".join(parts)] = row
    return lookup


def entry(lookup, experiment, variable, config, method, metric):
    return lookup["|".join([experiment, variable, config, method, metric])]


def value_of(lookup, experiment, variable, config, method, metric):
    row = entry(lookup, experiment, variable, config, method, metric)
    if row["mean"] == "":
        return None
    return float(row["mean"])


def half_of(lookup, experiment, variable, config, method, metric):
    row = entry(lookup, experiment, variable, config, method, metric)
    if row["mean"] == "":
        return 0.0
    return float(row["ci_high"]) - float(row["mean"])


def day_positions(count, rounds_per_day):
    days = np.zeros(count)
    for t in range(count):
        days[t] = t / rounds_per_day
    return days


def shade_nights(ax, timestamps, rounds_per_day, first, last):
    in_night = False
    night_start = 0
    for t in range(first, last + 1):
        hour = int(str(timestamps[t])[11:13])
        night = hour >= 19 or hour < 7
        if night and not in_night:
            night_start = t
            in_night = True
        if in_night and (not night or t == last):
            ax.axvspan(night_start / rounds_per_day, t / rounds_per_day, color=NIGHT_GRAY, linewidth=0, zorder=0)
            in_night = False


def figure_data_overview():
    dataset = load_dataset("temperature")
    reports = dataset["reports"]
    rpd = dataset["rounds_per_day"]
    days = day_positions(reports.shape[0], rpd)
    offsets = {}
    for row in common.read_rows(os.path.join(ex.RAW_DIR, "i0_sensors.csv")):
        if row["variable"] == "temperature" and row["method"] == "aewma_raw":
            offsets[int(row["sensor"])] = float(row["signed_offset_from_median"])
    fig = plt.figure(figsize=(12, 4.4))
    ax = fig.add_subplot(1, 2, 1)
    shade_nights(ax, dataset["timestamps"], rpd, 0, reports.shape[0] - 1)
    for node in range(reports.shape[1]):
        ax.plot(days, reports[:, node], color=SENSOR_GRAY, linewidth=0.5, alpha=0.7)
    median = np.full(reports.shape[0], np.nan)
    for t in range(reports.shape[0]):
        row = reports[t][dataset["available"][t]]
        if len(row) > 0:
            median[t] = np.median(row)
    ax.plot(days, median, color=TEXT_PRIMARY, linewidth=1.4, label="round median (reference r_t)")
    split = dataset["training_rounds"] / rpd
    ax.axvline(split, color=REFERENCE_GRAY, linestyle="--", linewidth=1)
    ax.text(split / 2, 0.97, "training (calibration)", transform=ax.get_xaxis_transform(), ha="center", va="top", color=TEXT_SECONDARY, fontsize=8)
    ax.text((split + 7) / 2, 0.97, "evaluation", transform=ax.get_xaxis_transform(), ha="center", va="top", color=TEXT_SECONDARY, fontsize=8)
    style_axes(ax, "Temperature, " + str(reports.shape[1]) + " sensors (start " + str(dataset["timestamps"][0])[:16] + "; shaded 19:00-07:00)", "day of window", "°C")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_xlim(0, 7)

    ax = fig.add_subplot(1, 2, 2)
    xs = []
    ys = []
    colors = []
    for node in range(reports.shape[1]):
        xs.append(dataset["positions"][node][0])
        ys.append(dataset["positions"][node][1])
        colors.append(offsets[int(dataset["sensor_ids"][node])])
    limit = max(abs(min(colors)), abs(max(colors)))
    points = ax.scatter(xs, ys, c=colors, cmap="RdBu_r", norm=TwoSlopeNorm(vcenter=0.0, vmin=-limit, vmax=limit), s=70, edgecolors="white", linewidths=1.0, zorder=3)
    for node in range(reports.shape[1]):
        ax.annotate(str(int(dataset["sensor_ids"][node])), (xs[node], ys[node]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7, color=TEXT_SECONDARY)
    bar = fig.colorbar(points, ax=ax, fraction=0.04)
    bar.set_label("mean offset from round median, training (°C)", color=TEXT_SECONDARY, fontsize=8)
    style_axes(ax, "Sensor positions (Intel Berkeley lab floor)", "x (m)", "y (m)")
    ax.set_aspect("equal")
    save(fig, "data_overview.png")


def load_curves():
    curves = {}
    for row in common.read_rows(os.path.join(ex.RAW_DIR, "i0_curves.csv")):
        key = row["variable"] + "|" + row["method"]
        if key not in curves:
            curves[key] = {"round": [], "timestamp": [], "sigma": [], "alpha": [], "mean_trust": [], "mis_size": []}
        curves[key]["round"].append(int(row["round"]))
        curves[key]["timestamp"].append(row["timestamp"])
        for column in ["sigma", "alpha", "mean_trust", "mis_size"]:
            curves[key][column].append(float(row[column]))
    return curves


def figure_i0_timeline():
    curves = load_curves()
    grid = make_grid(4, 2, (12, 9))
    fig = grid["fig"]
    axes = grid["axes"]
    for column in range(2):
        variable = ["temperature", "humidity"][column]
        dataset = load_dataset(variable)
        rpd = dataset["rounds_per_day"]
        first = dataset["training_rounds"]
        last = dataset["reports"].shape[0] - 1
        unit = dataset["unit"]
        panels = [
            {"series": "sigma", "title": variable + ": σ_t across sensors", "ylabel": unit, "methods": ["aewma_raw"]},
            {"series": "alpha", "title": "α_t", "ylabel": "α", "methods": ["aewma_raw", "aewma_norm"]},
            {"series": "mean_trust", "title": "mean trust (all sensors honest; τ = 0.4)", "ylabel": "trust", "methods": METHOD_ORDER},
            {"series": "mis_size", "title": "consensus set size |C_t| (N = " + str(dataset["reports"].shape[1]) + ")", "ylabel": "sensors", "methods": METHOD_ORDER},
        ]
        for row_index in range(4):
            panel = panels[row_index]
            ax = axes[row_index][column]
            shade_nights(ax, dataset["timestamps"], rpd, first, last)
            for method in panel["methods"]:
                curve = curves[variable + "|" + method]
                xs = []
                ys = []
                for t in range(first, last + 1):
                    xs.append(t / rpd)
                    ys.append(curve[panel["series"]][t])
                if panel["series"] == "sigma":
                    color = TEXT_SECONDARY
                    label = "σ_t (same for all methods)"
                else:
                    color = METHOD_COLORS[method]
                    label = METHOD_LABELS[method]
                ax.plot(xs, ys, color=color, linewidth=1.0, label=label)
            style_axes(ax, panel["title"], "", panel["ylabel"])
            if panel["series"] == "mean_trust":
                ax.axhline(0.4, color=REFERENCE_GRAY, linestyle=":", linewidth=1)
                ax.set_ylim(0.3, 1.0)
            if row_index == 3:
                ax.set_xlabel("day of window (evaluation days 3-7; shaded 19:00-07:00)", color=TEXT_SECONDARY)
    handles = []
    labels = []
    for method in METHOD_ORDER:
        handles.append(plt.Line2D([0], [0], color=METHOD_COLORS[method], linewidth=2))
        labels.append(METHOD_LABELS[method])
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, fontsize=9)
    save(fig, "i0_timeline.png", 0.97)


def figure_i1_detection():
    lookup = load_lookup()
    sizes = [2.0, 5.0, 10.0, 20.0, 50.0]
    grid = make_grid(1, 2, (11, 4.2))
    fig = grid["fig"]
    axes = grid["axes"][0]
    for method in METHOD_ORDER:
        rates = []
        ttds = []
        halves = []
        for size in sizes:
            config = "bias_" + str(int(size)) + "s"
            rates.append(value_of(lookup, "i1", "temperature", config, method, "detection_rate"))
            ttds.append(value_of(lookup, "i1", "temperature", config, method, "ttd_minutes") / 60.0)
            halves.append(half_of(lookup, "i1", "temperature", config, method, "ttd_minutes") / 60.0)
        axes[0].plot(sizes, rates, color=METHOD_COLORS[method], marker="o", markersize=6, linewidth=2, label=METHOD_LABELS[method] + " (temperature)")
        axes[1].errorbar(sizes, ttds, yerr=halves, color=METHOD_COLORS[method], marker="o", markersize=6, linewidth=2, capsize=3, label=METHOD_LABELS[method])
        hum_sizes = [5.0, 20.0]
        hum_rates = []
        hum_ttds = []
        for size in hum_sizes:
            config = "bias_" + str(int(size)) + "s"
            hum_rates.append(value_of(lookup, "i1", "humidity", config, method, "detection_rate"))
            hum_ttds.append(value_of(lookup, "i1", "humidity", config, method, "ttd_minutes") / 60.0)
        axes[0].plot(hum_sizes, hum_rates, color=METHOD_COLORS[method], marker="s", markersize=8, linestyle="none", markerfacecolor="white", markeredgewidth=1.5)
        axes[1].plot(hum_sizes, hum_ttds, color=METHOD_COLORS[method], marker="s", markersize=8, linestyle="none", markerfacecolor="white", markeredgewidth=1.5)
    for ax in axes:
        ax.set_xscale("log")
        ax.minorticks_off()
        ax.set_xticks(sizes)
        ax.set_xticklabels(["2", "5", "10", "20", "50"])
        ax.axvline(8.7, color=REFERENCE_GRAY, linestyle=":", linewidth=1)
    axes[0].text(8.4, 35, "K·ln(1/τ)\n= 8.7 s", color=TEXT_SECONDARY, fontsize=8, ha="right")
    style_axes(axes[0], "Detection rate, constant bias (|A| = 3); squares = humidity", "bias δ (units of s; s = 1.76 °C / 3.87 %)", "attackers detected (%)")
    style_axes(axes[1], "Time to detection (D9; never = rest of run)", "bias δ (units of s)", "hours")
    axes[0].legend(loc="upper left", frameon=False, fontsize=8)
    axes[1].set_yscale("log")
    save(fig, "i1_detection_vs_delta.png")


def figure_i1_inertia():
    rows = common.read_rows(ex.raw_file("i1"))
    grid = make_grid(1, 1, (8, 4.2))
    fig = grid["fig"]
    ax = grid["axes"][0][0]
    markers = {"bias_20s": "o", "bias_50s": "^"}
    for config in ["bias_20s", "bias_50s"]:
        for method in ["static", "aewma_raw"]:
            xs = []
            ys = []
            open_xs = []
            open_ys = []
            for row in rows:
                if row["variable"] == "temperature" and row["config"] == config and row["method"] == method:
                    x = (float(row["start"]) - 576.0) / 288.0
                    y = float(row["ttd_mean"]) * 5.0 / 60.0
                    if float(row["detection_rate"]) == 100.0:
                        xs.append(x)
                        ys.append(y)
                    else:
                        open_xs.append(x)
                        open_ys.append(y)
            ax.scatter(xs, ys, color=METHOD_COLORS[method], marker=markers[config], s=36, edgecolors="white", linewidths=0.8, label=METHOD_LABELS[method] + ", δ = " + config[5:])
            if len(open_xs) > 0:
                ax.scatter(open_xs, open_ys, facecolors="white", edgecolors=METHOD_COLORS[method], marker=markers[config], s=36, linewidths=1.2, label=METHOD_LABELS[method] + ", δ = " + config[5:] + ", not all detected (censored)")
    style_axes(ax, "Time to detection against attack start (temperature, |A| = 3)", "attack start (days into the evaluation window)", "TtD (hours)")
    ax.set_yscale("log")
    ax.legend(loc="center right", frameon=False, fontsize=8)
    save(fig, "i1_static_inertia.png")


def figure_i2():
    lookup = load_lookup()
    configs = ["drift_20s_in_12h", "drift_20s_in_48h"]
    grid = make_grid(1, 1, (8, 4.2))
    fig = grid["fig"]
    ax = grid["axes"][0][0]
    width = 0.26
    for index in range(len(METHOD_ORDER)):
        method = METHOD_ORDER[index]
        for position in range(len(configs)):
            config = configs[position]
            value = value_of(lookup, "i2", "temperature", config, method, "bias_at_detection_s")
            rate = value_of(lookup, "i2", "temperature", config, method, "detection_rate")
            x = position + (index - 1) * width
            if value is None:
                ax.text(x, 0.5, "never\ndetected", ha="center", va="bottom", fontsize=7, color=TEXT_SECONDARY)
                continue
            half = half_of(lookup, "i2", "temperature", config, method, "bias_at_detection_s")
            label = None
            if position == 0:
                label = METHOD_LABELS[method]
            ax.bar(x, value, width=width - 0.03, color=METHOD_COLORS[method], label=label)
            ax.errorbar(x, value, yerr=half, color=TEXT_PRIMARY, capsize=3, linewidth=1)
            ax.text(x, value + half + 0.4, str(int(round(rate))) + "% det.", ha="center", fontsize=7, color=TEXT_SECONDARY)
    ax.axhline(8.7, color=REFERENCE_GRAY, linestyle=":", linewidth=1)
    ax.text(0.5, 12.5, "K·ln(1/τ) = 8.7 s (dotted)", color=TEXT_SECONDARY, fontsize=8, ha="center")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["reaches 20 s after 12 h", "reaches 20 s after 48 h"])
    style_axes(ax, "Drift: bias already injected when first detected (detected attackers only)", "", "bias at detection (units of s)")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    save(fig, "i2_bias_at_detection.png")


def figure_i3():
    lookup = load_lookup()
    configs = ["on_off_k1_m1", "on_off_k1_m3", "on_off_k3_m3", "on_off_k1_m10"]
    names = ["k=1, m=1", "k=1, m=3", "k=3, m=3", "k=1, m=10"]
    grid = make_grid(1, 2, (11, 4.2))
    fig = grid["fig"]
    axes = grid["axes"][0]
    width = 0.26
    metrics = [{"metric": "on_caught_share", "title": "'On' rounds in which the attacker is below τ", "ylabel": "% of on-rounds"}, {"metric": "on_in_mis_share", "title": "'On' rounds in which the attacker is inside C_t", "ylabel": "% of on-rounds"}]
    for panel in range(2):
        ax = axes[panel]
        for index in range(len(METHOD_ORDER)):
            method = METHOD_ORDER[index]
            xs = []
            values = []
            halves = []
            for position in range(len(configs)):
                xs.append(position + (index - 1) * width)
                values.append(value_of(lookup, "i3", "temperature", configs[position], method, metrics[panel]["metric"]))
                halves.append(half_of(lookup, "i3", "temperature", configs[position], method, metrics[panel]["metric"]))
            ax.bar(xs, values, width=width - 0.03, color=METHOD_COLORS[method], label=METHOD_LABELS[method])
            ax.errorbar(xs, values, yerr=halves, color=TEXT_PRIMARY, capsize=2, linewidth=0.8, linestyle="none")
        ax.set_xticks([0, 1, 2, 3])
        ax.set_xticklabels(names)
        ax.set_ylim(0, 105)
        style_axes(ax, metrics[panel]["title"], "on for k rounds, off for m rounds (δ = 10 s)", metrics[panel]["ylabel"])
    axes[0].legend(loc="upper right", frameon=False, fontsize=8)
    save(fig, "i3_on_off.png")


def figure_i5():
    lookup = load_lookup()
    events = ["event_common_mode", "event_gradient", "event_noise_burst"]
    names = ["common mode\n+3 s, 2 h", "spatial gradient\n20 s, 2 h", "noise burst\n5 s, 1 h"]
    grid = make_grid(1, 3, (14, 4.2))
    fig = grid["fig"]
    axes = grid["axes"][0]
    width = 0.26
    panels = [
        {"metric": "fpr_d12c_event", "base": "fpr_d12c_event_base", "title": "FPR D12c during the event", "ylabel": "% of sensor-rounds flagged"},
        {"metric": "stake_lost_event", "base": "stake_lost_event_base", "title": "Honest stake lost, event + 12 h", "ylabel": "% of stake held at event start"},
        {"metric": "max_trust_gap", "base": None, "title": "Largest drop in mean trust vs no event", "ylabel": "trust"},
    ]
    for panel in range(3):
        ax = axes[panel]
        for index in range(len(METHOD_ORDER)):
            method = METHOD_ORDER[index]
            xs = []
            values = []
            halves = []
            bases = []
            for position in range(len(events)):
                xs.append(position + (index - 1) * width)
                values.append(value_of(lookup, "i5", "temperature", events[position], method, panels[panel]["metric"]))
                halves.append(half_of(lookup, "i5", "temperature", events[position], method, panels[panel]["metric"]))
                if panels[panel]["base"] is not None:
                    bases.append(value_of(lookup, "i5", "temperature", events[position], method, panels[panel]["base"]))
            ax.bar(xs, values, width=width - 0.03, color=METHOD_COLORS[method], label=METHOD_LABELS[method])
            ax.errorbar(xs, values, yerr=halves, color=TEXT_PRIMARY, capsize=2, linewidth=0.8, linestyle="none")
            if len(bases) > 0:
                ax.scatter(xs, bases, color=TEXT_PRIMARY, marker="_", s=120, zorder=4)
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(names)
        style_axes(ax, panels[panel]["title"], "", panels[panel]["ylabel"])
    axes[0].legend(loc="upper left", frameon=False, fontsize=8)
    axes[0].text(0.0, -0.22, "Black dashes: the same rounds without the event (0 everywhere).", transform=axes[0].transAxes, fontsize=8, color=TEXT_SECONDARY)
    save(fig, "i5_events.png")


def main():
    figure_data_overview()
    figure_i0_timeline()
    figure_i1_detection()
    figure_i1_inertia()
    figure_i2()
    figure_i3()
    figure_i5()


if __name__ == "__main__":
    main()
