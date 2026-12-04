import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2_phase4")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase4_evidence")
OUT = os.path.join(EVIDENCE, "figures")
FOLDER = "analysis_A1__ba3f93a4a343"
COLORS = {"raw": "#0072B2", "normalized": "#D55E00", "not_applicable": "#3B3B3B"}
STYLES = {"raw": "-", "normalized": "-.", "not_applicable": "--"}
LABELS = {"raw": "AEWMA raw β", "normalized": "AEWMA normalized β", "not_applicable": "Static"}
INK = "#222222"
BETAS = []
for index in range(1, 21):
    BETAS.append(format(index / 10.0, ".1f"))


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


def e3_figure():
    rows = read_rows(os.path.join(EVIDENCE, "derived", "E3_mean_trust_curves.csv"))
    titles = {"variance": "Variance × 50 (textual anchor)", "std": "SD × 50 (cross-reading)"}
    figure, axes = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True)
    position = 0
    for reading in ["variance", "std"]:
        axis = axes[position]
        style(axis)
        axis.axvspan(75, 85, color="#F5E6C8", linewidth=0)
        axis.axhline(0.4, color="#8A8A8A", linewidth=1, linestyle=":")
        axis.text(119, 0.415, "τ = 0.4", fontsize=8, color=INK, ha="right")
        for beta in ["raw", "normalized", "not_applicable"]:
            rounds = []
            mean = []
            low = []
            high = []
            for row in rows:
                if row["gamma_mode"] == reading and row["beta_mode"] == beta and int(row["round"]) <= 119:
                    rounds.append(int(row["round"]))
                    mean.append(float(row["honest_mean_trust_mean"]))
                    low.append(float(row["honest_mean_trust_ci_low"]))
                    high.append(float(row["honest_mean_trust_ci_high"]))
            axis.fill_between(rounds, low, high, color=COLORS[beta], alpha=0.2, linewidth=0)
            axis.plot(rounds, mean, color=COLORS[beta], linestyle=STYLES[beta], linewidth=1.9, label=LABELS[beta])
        axis.set_title(titles[reading], fontsize=10, color=INK, loc="left")
        axis.set_xlabel("Round (crash at 75–85)", fontsize=9, color=INK)
        axis.set_xlim(60, 119)
        axis.set_ylim(0, 1.02)
        position = position + 1
    axes[0].set_ylabel("Honest mean trust (95% CI over 100 runs)", fontsize=9, color=INK)
    axes[0].legend(frameon=False, fontsize=8, loc="lower left")
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_E3_trust_recovery.png"), dpi=160)
    plt.close(figure)


def grid_values(rows, reading, beta_mode, field):
    values = np.full((5, 20), np.nan)
    for row in rows:
        if not row["run_label"].startswith("E4-GRID") or row["gamma_mode"] != reading or row["beta_mode"] != beta_mode:
            continue
        column = BETAS.index(row["beta_value"])
        line = int(float(row["gamma"])) - 1
        values[line, column] = float(row[field])
    return values


def e4_heatmaps():
    rows = read_rows(os.path.join(RUN_ROOT, "official", "E4", FOLDER, "E4_cells.csv"))
    figure, axes = plt.subplots(2, 2, figsize=(11, 4.8), sharex=True, sharey=True)
    specs = [["std", "raw", "SD × γ, raw β"], ["std", "normalized", "SD × γ, β*"], ["variance", "raw", "Variance × γ, raw β"], ["variance", "normalized", "Variance × γ, β*"]]
    image = None
    for index in range(4):
        axis = axes[index // 2][index % 2]
        values = grid_values(rows, specs[index][0], specs[index][1], "fpr_event_ever_pct_mean")
        image = axis.imshow(values, origin="lower", aspect="auto", cmap="Blues", vmin=0, vmax=100, extent=[0.05, 2.05, 0.5, 5.5])
        axis.axvline(1.0, color="#D55E00", linewidth=1, linestyle="--")
        axis.set_title(specs[index][2], fontsize=10, color=INK, loc="left")
        axis.set_yticks([1, 2, 3, 4, 5])
        axis.tick_params(labelsize=9, colors=INK)
        for line in range(5):
            for column in range(20):
                if values[line, column] > 0:
                    shade = "white"
                    if values[line, column] < 50:
                        shade = INK
                    axis.text(0.1 + column * 0.1, line + 1, format(values[line, column], ".0f"), ha="center", va="center", fontsize=6.5, color=shade)
    for index in range(2):
        axes[index][0].set_ylabel("γ", fontsize=9, color=INK)
        axes[1][index].set_xlabel("β (raw β or β*, see panel)", fontsize=9, color=INK)
    bar = figure.colorbar(image, ax=axes, fraction=0.025, pad=0.02)
    bar.set_label("Honest nodes ever flagged, %", fontsize=9, color=INK)
    figure.savefig(os.path.join(OUT, "fig_E4_fpr_heatmaps.png"), dpi=160, bbox_inches="tight")
    plt.close(figure)


def e4_detection():
    rows = read_rows(os.path.join(RUN_ROOT, "official", "E4", FOLDER, "E4_cells.csv"))
    figure, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharex=True)
    names = {"raw": "Raw β (axis is β)", "normalized": "Normalized (axis is β*)"}
    position = 0
    for beta in ["raw", "normalized"]:
        axis = axes[position]
        style(axis)
        xs = []
        ys = []
        low = []
        high = []
        for row in rows:
            if row["run_label"].startswith("E4-DETECTION") and row["beta_mode"] == beta:
                xs.append(float(row["beta_value"]))
                mean = float(row["fresh_ttd_run_mean_mean"])
                ys.append(mean)
                low.append(mean - float(row["fresh_ttd_run_mean_ci_low"]))
                high.append(float(row["fresh_ttd_run_mean_ci_high"]) - mean)
        order = np.argsort(xs)
        axis.errorbar(np.array(xs)[order], np.array(ys)[order], yerr=[np.array(low)[order], np.array(high)[order]], color=COLORS[beta], marker="o", markersize=4, linewidth=1.6, capsize=2)
        axis.axhline(1.7, color="#CC79A7", linewidth=1, linestyle="--")
        axis.text(2.0, 1.7, " Paper 1.7", fontsize=8, color=INK, va="bottom", ha="right")
        axis.set_title(names[beta], fontsize=10, color=INK, loc="left")
        axis.set_xlabel("β setting", fontsize=9, color=INK)
        position = position + 1
    axes[0].set_ylabel("TtD, rounds (95% CI, 50 runs)", fontsize=9, color=INK)
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_E4_detection_vs_beta.png"), dpi=160)
    plt.close(figure)


def main():
    os.makedirs(OUT, exist_ok=True)
    e3_figure()
    e4_heatmaps()
    e4_detection()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
