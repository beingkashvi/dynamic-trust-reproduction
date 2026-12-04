import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2_phase5")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase5_evidence")
OUT = os.path.join(EVIDENCE, "figures")
FOLDER = "analysis_A1__ba3f93a4a343"
COLORS = {"raw": "#0072B2", "normalized": "#D55E00", "not_applicable": "#3B3B3B", "paper": "#CC79A7"}
MARKERS = {"raw": "o", "normalized": "s", "not_applicable": "^"}
LABELS = {"raw": "AEWMA raw β", "normalized": "AEWMA normalized β", "not_applicable": "Static"}
INK = "#222222"
PRIMARY_N = [10, 20, 50, 100]


def style(axis):
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.spines["left"].set_color("#BBBBBB")
    axis.spines["bottom"].set_color("#BBBBBB")
    axis.tick_params(colors=INK, labelsize=9)
    axis.grid(True, axis="y", color="#EEEEEE", linewidth=0.8)
    axis.set_axisbelow(True)


def read_rows(path):
    rows = []
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def official(experiment):
    return read_rows(os.path.join(RUN_ROOT, "official", experiment, FOLDER, experiment + "_cells.csv"))


def primary_series(rows, beta, field, event):
    series = []
    for n in PRIMARY_N:
        for row in rows:
            if not row["run_label"].startswith("PRIMARY") or row["beta_mode"] != beta or int(row["N"]) != n:
                continue
            if event and (row["primary_window"] != "event" or row["attacker_state"] != "active" or row["gamma_mode"] != "std"):
                continue
            if not event and row["primary_window"] != "post_switch":
                continue
            series.append(row)
    return series


def e5_figure():
    rows = official("E5")
    figure, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    axis = axes[0]
    style(axis)
    for beta in ["raw", "normalized", "not_applicable"]:
        selected = primary_series(rows, beta, "fresh_ttd_run_mean_mean", False)
        ys = []
        for row in selected:
            ys.append(float(row["fresh_ttd_run_mean_mean"]))
        axis.plot(PRIMARY_N, ys, color=COLORS[beta], marker=MARKERS[beta], markersize=6, linewidth=1.8, label=LABELS[beta])
    axis.plot(PRIMARY_N, [1.0, 1.8, 1.7, 1.9], color=COLORS["paper"], marker="D", markersize=6, linewidth=1.2, linestyle="--", label="Paper AEWMA")
    axis.set_xscale("log")
    axis.set_xticks(PRIMARY_N)
    axis.set_xticklabels(["10", "20", "50", "100"])
    axis.minorticks_off()
    axis.set_title("Time to detect (no volatility)", fontsize=10, color=INK, loc="left")
    axis.set_xlabel("N (with 2, 3, 8, 15 attackers)", fontsize=9, color=INK)
    axis.set_ylabel("TtD, rounds", fontsize=9, color=INK)
    axis.legend(frameon=False, fontsize=8, loc="center right", bbox_to_anchor=(1.0, 0.3))
    axis = axes[1]
    style(axis)
    for beta in ["raw", "normalized", "not_applicable"]:
        selected = primary_series(rows, beta, "fpr_event_ever_pct_mean", True)
        ys = []
        for row in selected:
            ys.append(float(row["fpr_event_ever_pct_mean"]))
        axis.plot(PRIMARY_N, ys, color=COLORS[beta], marker=MARKERS[beta], markersize=6, linewidth=1.8, label=LABELS[beta])
    axis.set_xscale("log")
    axis.set_xticks(PRIMARY_N)
    axis.set_xticklabels(["10", "20", "50", "100"])
    axis.minorticks_off()
    axis.set_ylim(-3, 103)
    axis.set_title("Honest nodes ever flagged at SD × 5, active attackers", fontsize=10, color=INK, loc="left")
    axis.set_xlabel("N", fontsize=9, color=INK)
    axis.set_ylabel("FPR ever, %", fontsize=9, color=INK)
    axis.text(100, 8, "Paper: AEWMA < 0.15%, static 5.4–8.7%", fontsize=8, color=INK, ha="right")
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_E5_scaling_ttd_fpr.png"), dpi=160)
    plt.close(figure)


def e6_figure():
    rows = official("E6")
    figure, axis = plt.subplots(figsize=(6.4, 3.8))
    style(axis)
    counts = [3, 5, 7]
    for beta in ["raw", "normalized", "not_applicable"]:
        ys = []
        low = []
        high = []
        for count in counts:
            for row in rows:
                if row["run_label"].startswith("PRIMARY") and row["beta_mode"] == beta and int(row["n_attackers"]) == count:
                    mean = float(row["fresh_ttd_run_mean_mean"])
                    ys.append(mean)
                    low.append(mean - float(row["fresh_ttd_run_mean_ci_low"]))
                    high.append(float(row["fresh_ttd_run_mean_ci_high"]) - mean)
        axis.errorbar(counts, ys, yerr=[low, high], color=COLORS[beta], marker=MARKERS[beta], markersize=6, linewidth=1.8, capsize=3, label=LABELS[beta])
    axis.plot(counts, [1.7, 2.0, 2.0], color=COLORS["paper"], marker="D", markersize=6, linewidth=1.2, linestyle="--", label="Paper AEWMA")
    axis.plot([3, 7], [8.4, 10.7], color=COLORS["paper"], marker="P", markersize=7, linewidth=1.2, linestyle=":", label="Paper static")
    axis.set_xticks(counts)
    axis.set_xlabel("Coordinated attackers |A|, N = 20", fontsize=9, color=INK)
    axis.set_ylabel("TtD, rounds (95% CI)", fontsize=9, color=INK)
    axis.legend(frameon=False, fontsize=8, loc="center", bbox_to_anchor=(0.5, 0.25), ncol=2)
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_E6_coordinated_ttd.png"), dpi=160)
    plt.close(figure)


def timing_figure():
    rows = read_rows(os.path.join(EVIDENCE, "derived", "timing_profile_by_N.csv"))
    figure, axis = plt.subplots(figsize=(6.4, 3.8))
    style(axis)
    for method in [["aewma", "raw", "AEWMA raw β, whole round"], ["static", "not_applicable", "Static, whole round"]]:
        points = []
        for row in rows:
            if row["method"] == method[0]:
                points.append([int(row["N"]), float(row["microseconds_per_round"]), float(row["microseconds_per_round__greedy_MIS"])])
        points.sort()
        xs = []
        ys = []
        mis = []
        for point in points:
            xs.append(point[0])
            ys.append(point[1])
            mis.append(point[2])
        axis.plot(xs, ys, color=COLORS[method[1]], marker=MARKERS[method[1]], markersize=5, linewidth=1.8, label=method[2])
        if method[0] == "aewma":
            axis.plot(xs, mis, color=COLORS[method[1]], linewidth=1.2, linestyle="--", label="AEWMA raw β, greedy MIS only")
    guide = []
    for n in [10, 100]:
        guide.append(136.5 * (n / 100.0) ** 2)
    axis.plot([10, 100], guide, color="#8A8A8A", linewidth=1, linestyle=":", label="Slope of N²")
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_xlabel("N", fontsize=9, color=INK)
    axis.set_ylabel("Microseconds per round", fontsize=9, color=INK)
    axis.legend(frameon=False, fontsize=8, loc="upper left")
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_timing_vs_N.png"), dpi=160)
    plt.close(figure)


def main():
    os.makedirs(OUT, exist_ok=True)
    e5_figure()
    e6_figure()
    timing_figure()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
