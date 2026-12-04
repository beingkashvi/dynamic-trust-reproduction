import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from final_published import aggregate, compare

ROOT = aggregate.ROOT
FIGURES = os.path.join(ROOT, "reports", "published", "phase8_evidence", "figures")
INK = "#222222"
MUTED = "#666666"
GRID = "#DDDDDD"
SERIES = {
    "raw": {"color": "#0072B2", "marker": "o", "label": "Ours: AEWMA raw beta"},
    "normalized": {"color": "#E69F00", "marker": "s", "label": "Ours: AEWMA normalized beta"},
    "static": {"color": "#009E73", "marker": "^", "label": "Ours: static (Eq. 2)"},
    "paper": {"color": "#000000", "marker": "D", "label": "Paper: AEWMA"},
    "paper_static": {"color": "#555555", "marker": "v", "label": "Paper: static"},
}
FOOTER = "Synthetic ground truth; simulation only; frozen assumptions A-01 to A-33. Data: phase8_evidence/derived/recomputed_cells.csv"


def style(axis):
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.spines["left"].set_color(MUTED)
    axis.spines["bottom"].set_color(MUTED)
    axis.tick_params(colors=INK, labelsize=9)
    axis.yaxis.grid(True, color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)


def value(cell, field):
    return compare.number(cell[field])


def ttd_figure(cells, path):
    groups = [
        ["E1 / E6\n|A| = 3", "E1-f9670c8db5", "E1-cc818a5b33", "E1-bc74d50328", 1.7, 0.5, 8.5],
        ["E6\n|A| = 5", "E6-74816f2264", "E6-d5bf1eb62d", "E6-78c2ed2ecc", 2.0, None, None],
        ["E6\n|A| = 7", "E6-844c64792c", "E6-2c411ec7b4", "E6-9a64a01135", 2.0, None, 10.7],
        ["E5\nN = 10", "E5-3b60640786", "E5-d1cb59e91e", "E5-53bbcf282c", 1.0, 0.0, None],
        ["E5\nN = 20", "E5-02588ec9ec", "E5-1a69092a06", "E5-c9bd3d4d5e", 1.8, 0.4, None],
        ["E5\nN = 50", "E5-6f0089acfa", "E5-e5f0b6808f", "E5-5f7d228b59", 1.7, 0.5, None],
        ["E5\nN = 100", "E5-ac96b3a5a8", "E5-cba86c2ff6", "E5-a4a57db505", 1.9, 0.3, None],
    ]
    figure, axis = plt.subplots(figsize=(9.0, 4.6))
    offsets = {"paper": -0.27, "paper_static": -0.27, "raw": -0.09, "normalized": 0.09, "static": 0.27}
    seen = []
    for index in range(len(groups)):
        group = groups[index]
        entries = [["raw", group[1]], ["normalized", group[2]], ["static", group[3]]]
        for entry in entries:
            cell = cells[entry[1]]
            spec = SERIES[entry[0]]
            label = None
            if entry[0] not in seen:
                label = spec["label"]
                seen.append(entry[0])
            sd = value(cell, "ttd_run_sd")
            axis.errorbar(index + offsets[entry[0]], value(cell, "ttd_run_mean"), yerr=sd, fmt=spec["marker"], color=spec["color"], markersize=7, elinewidth=1.2, capsize=3, label=label, markeredgecolor="white", markeredgewidth=0.8)
        spec = SERIES["paper"]
        label = None
        if "paper" not in seen:
            label = spec["label"]
            seen.append("paper")
        error = group[5]
        if error is None:
            error = 0.0
        axis.errorbar(index + offsets["paper"], group[4], yerr=error, fmt=spec["marker"], color=spec["color"], markersize=7, elinewidth=1.2, capsize=3, label=label, markerfacecolor="white", markeredgewidth=1.4)
        if group[6] is not None:
            spec = SERIES["paper_static"]
            label = None
            if "paper_static" not in seen:
                label = spec["label"]
                seen.append("paper_static")
            axis.plot(index + offsets["paper_static"], group[6], spec["marker"], color=spec["color"], markersize=7, label=label, markerfacecolor="white", markeredgewidth=1.4)
    axis.set_xticks(range(len(groups)))
    labels = []
    for group in groups:
        labels.append(group[0])
    axis.set_xticklabels(labels)
    axis.set_ylabel("Time to detection (rounds, inclusive)", color=INK, fontsize=10)
    axis.set_ylim(0, 18)
    axis.set_title("Detection time: paper values against this reproduction (mean ± SD over runs)", color=INK, fontsize=11, loc="left")
    style(axis)
    axis.legend(frameon=False, fontsize=8.5, ncol=3, loc="upper left")
    figure.text(0.01, 0.01, FOOTER + ". Runs: 100 (E1, E6), 50 (E5)", fontsize=7, color=MUTED)
    figure.tight_layout(rect=[0, 0.04, 1, 1])
    figure.savefig(path, dpi=150)
    plt.close(figure)


def fpr_figure(cells, path):
    sizes = ["10", "20", "50", "100"]
    readings = [["std", "SD x 5 (paper text: '5x standard deviation')", ["E5-ba4f26d737", "E5-f660393051", "E5-b5acbdbe26", "E5-65395ddf02"], ["E5-a9beb68e17", "E5-59c1ad793a", "E5-38c434315b", "E5-7a60383681"], ["E5-e1208bf02d", "E5-f932eb2d78", "E5-5eb38ca4fa", "E5-1606532614"]], ["variance", "variance x 5 (Eq. 5)", ["E5-836278b749", "E5-7a8016b66d", "E5-d52043ad04", "E5-0f13f7749b"], ["E5-259ad53f84", "E5-39e8775bde", "E5-b0b0a9b27e", "E5-09de07583e"], ["E5-875fa72329", "E5-7f1cae206a", "E5-3d16092af7", "E5-0977da4a98"]]]
    figure, axes = plt.subplots(1, 2, figsize=(10.0, 4.4), sharey=True)
    for panel in range(2):
        axis = axes[panel]
        reading = readings[panel]
        axis.axhspan(5.4, 8.7, color="#BBBBBB", alpha=0.35, linewidth=0)
        axis.text(3.12, 13.5, "band: paper\nstatic 5.4-8.7%", fontsize=7.5, color=MUTED, va="center")
        axis.axhline(0.15, color="#000000", linewidth=1.0, linestyle="--")
        axis.text(3.12, 26.0, "dashed: paper\nAEWMA < 0.15%", fontsize=7.5, color=INK, va="center")
        series = [["raw", reading[2]], ["normalized", reading[3]], ["static", reading[4]]]
        for entry in series:
            spec = SERIES[entry[0]]
            ys = []
            for cell_id in entry[1]:
                ys.append(value(cells[cell_id], "fpr_ever_mean"))
            axis.plot(range(4), ys, marker=spec["marker"], color=spec["color"], linewidth=2, markersize=7, label=spec["label"], markeredgecolor="white", markeredgewidth=0.8)
        axis.set_xticks(range(4))
        axis.set_xticklabels(sizes)
        axis.set_xlim(-0.3, 3.9)
        axis.set_xlabel("Network size N (active attackers 2, 3, 8, 15)", color=INK, fontsize=9)
        axis.set_title(reading[1], color=INK, fontsize=10, loc="left")
        style(axis)
    axes[0].set_ylabel("Honest oracles ever flagged, % (run mean)", color=INK, fontsize=10)
    axes[0].set_ylim(-3, 103)
    axes[0].legend(frameon=False, fontsize=8.5, loc="center left")
    axes[1].text(0.0, 45, "All three series are 0% at every N", fontsize=9, color=INK)
    figure.suptitle("E5 false positives at 5x volatility under both gamma readings (50 runs per point)", color=INK, fontsize=11, x=0.01, ha="left")
    figure.text(0.01, 0.01, FOOTER + ". Flags cluster by run; exact intervals: FINAL_COMPARISON_TABLES.csv", fontsize=7, color=MUTED)
    figure.tight_layout(rect=[0, 0.04, 1, 0.95])
    figure.savefig(path, dpi=150)
    plt.close(figure)


def recovery_figure(cells, path):
    profiles = [["variance x 50, raw beta", "E3-08b8edf6bd", "raw"], ["variance x 50, normalized beta", "E3-82124cd3d3", "normalized"], ["SD x 50, raw beta", "E3-c5ab4e42f9", "raw"], ["SD x 50, normalized beta", "E3-9598282076", "normalized"]]
    figure, axes = plt.subplots(1, 2, figsize=(10.0, 4.2))
    axis = axes[0]
    axis.axvspan(4.5, 4.9, color="#BBBBBB", alpha=0.45, linewidth=0)
    axis.axvline(4.7, color="#000000", linewidth=1.0)
    axis.text(5.0, -0.55, "paper 4.7 [4.5, 4.9] (band)", fontsize=8, color=INK)
    for index in range(len(profiles)):
        profile = profiles[index]
        cell = cells[profile[1]]
        spec = SERIES[profile[2]]
        mean = value(cell, "recovery_run_mean")
        low = value(cell, "recovery_run_ci_low")
        high = value(cell, "recovery_run_ci_high")
        axis.errorbar(mean, index, xerr=[[mean - low], [high - mean]], fmt=spec["marker"], color=spec["color"], markersize=7, capsize=3, elinewidth=1.4)
    axis.set_yticks(range(len(profiles)))
    labels = []
    for profile in profiles:
        labels.append(profile[0])
    axis.set_yticklabels(labels, fontsize=9)
    axis.set_ylim(3.5, -0.8)
    axis.set_xlim(0, 10)
    axis.set_xlabel("Per-run recovery, rounds (mean, 95% t-CI)", color=INK, fontsize=9)
    axis.set_title("Trust recovery after the crash", color=INK, fontsize=10, loc="left")
    style(axis)
    axis.yaxis.grid(False)
    axis.xaxis.grid(True, color=GRID, linewidth=0.8)
    axis = axes[1]
    for index in range(len(profiles)):
        profile = profiles[index]
        cell = cells[profile[1]]
        spec = SERIES[profile[2]]
        lost = value(cell, "honest_stake_lost_horizon_mean")
        axis.barh(index, lost, color=spec["color"], height=0.55)
        axis.text(lost + 1.5, index, format(lost, ".2f") + "%", va="center", fontsize=8.5, color=INK)
    axis.set_yticks(range(len(profiles)))
    axis.set_yticklabels([])
    axis.set_ylim(3.5, -0.8)
    axis.set_xlim(0, 110)
    axis.set_xlabel("Honest stake lost by round 139, % (assumption A-15)", color=INK, fontsize=9)
    axis.set_title("Stake lost, which trust recovery does not restore", color=INK, fontsize=10, loc="left")
    style(axis)
    axis.yaxis.grid(False)
    axis.xaxis.grid(True, color=GRID, linewidth=0.8)
    figure.suptitle("E3 flash crash: trust recovery and economic loss are different outcomes (100 runs per profile)", color=INK, fontsize=11, x=0.01, ha="left")
    figure.text(0.01, 0.01, FOOTER, fontsize=7, color=MUTED)
    figure.tight_layout(rect=[0, 0.04, 1, 0.94])
    figure.savefig(path, dpi=150)
    plt.close(figure)


def e4_figure(cells, path):
    figure, axes = plt.subplots(1, 2, figsize=(10.0, 4.2))
    for axis_name in ["raw", "normalized"]:
        chosen = compare.select(cells, {"experiment": "E4", "label": "E4-GRID", "beta_mode": axis_name, "gamma_mode": "std", "gamma": "5"})
        points = []
        for cell in chosen:
            points.append([compare.number(cell["beta_value_configured"]), value(cell, "fpr_ever_mean"), value(cell, "ttd_run_mean")])
        points.sort()
        xs = []
        fprs = []
        ttds = []
        for point in points:
            xs.append(point[0])
            fprs.append(point[1])
            ttds.append(point[2])
        spec = SERIES[axis_name]
        label = "raw beta axis"
        if axis_name == "normalized":
            label = "beta* axis (effective beta about 19.9 beta*)"
        axes[0].plot(xs, fprs, marker=spec["marker"], color=spec["color"], linewidth=2, markersize=5, label=label)
        axes[1].plot(xs, ttds, marker=spec["marker"], color=spec["color"], linewidth=2, markersize=5, label=label)
    axes[0].axvspan(0.8, 1.3, color="#BBBBBB", alpha=0.35, linewidth=0)
    axes[0].text(0.82, 92, "paper plateau\nbeta* 0.8-1.3", fontsize=7.5, color=MUTED)
    axes[0].set_ylabel("Honest oracles ever flagged, % (run mean)", color=INK, fontsize=9)
    axes[0].set_ylim(-3, 103)
    axes[1].set_ylabel("Time to detection, rounds", color=INK, fontsize=9)
    axes[1].set_ylim(0, 26)
    axes[0].set_title("FPR at 5x volatility (SD reading)", color=INK, fontsize=10, loc="left")
    axes[1].set_title("Detection time in the same cells", color=INK, fontsize=10, loc="left")
    for axis in axes:
        axis.set_xlabel("Horizontal-axis value of Fig. 6 (raw beta or beta*)", color=INK, fontsize=9)
        style(axis)
    axes[0].legend(frameon=False, fontsize=8.5, loc="center right")
    figure.suptitle("E4 sensitivity at gamma = 5, SD reading (50 runs per point); the variance-reading grid is 0% everywhere", color=INK, fontsize=11, x=0.01, ha="left")
    figure.text(0.01, 0.01, FOOTER + ". Descriptive grid on shared seeds, no multiplicity adjustment", fontsize=7, color=MUTED)
    figure.tight_layout(rect=[0, 0.04, 1, 0.94])
    figure.savefig(path, dpi=150)
    plt.close(figure)


def run(derived):
    cells = compare.load_cells(derived)
    os.makedirs(FIGURES, exist_ok=True)
    outputs = [["fig_final_ttd_vs_paper.png", ttd_figure], ["fig_final_fpr_e5_both_readings.png", fpr_figure], ["fig_final_e3_recovery_and_stake.png", recovery_figure], ["fig_final_e4_beta_sensitivity.png", e4_figure]]
    for output in outputs:
        output[1](cells, os.path.join(FIGURES, output[0]))
        print("wrote", output[0])
