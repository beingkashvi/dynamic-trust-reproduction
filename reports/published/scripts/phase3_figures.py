import csv
import gzip
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RUN_ROOT = os.path.join(ROOT, "results", "published", "journal_R2")
EVIDENCE = os.path.join(ROOT, "reports", "published", "phase3_evidence")
OUT = os.path.join(EVIDENCE, "figures")
FOLDER = "analysis_A1__ba3f93a4a343"
COLORS = {"raw": "#0072B2", "normalized": "#D55E00", "static": "#3B3B3B", "paper": "#CC79A7", "attacker": "#D55E00", "honest": "#0072B2", "muted": "#8A8A8A"}
MARKERS = {"raw": "o", "normalized": "s", "static": "^"}
LABELS = {"raw": "AEWMA raw β", "normalized": "AEWMA normalized β", "static": "Static"}
INK = "#222222"


def style(axis):
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.spines["left"].set_color("#BBBBBB")
    axis.spines["bottom"].set_color("#BBBBBB")
    axis.tick_params(colors=INK, labelsize=9)
    axis.grid(True, axis="y", color="#EEEEEE", linewidth=0.8)
    axis.set_axisbelow(True)


def read_table(experiment, name):
    path = os.path.join(RUN_ROOT, "official", experiment, FOLDER, experiment + "_" + name + ".csv")
    with open(path, newline="") as handle:
        rows = []
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def read_trace(experiment, cell_id, seed):
    path = os.path.join(RUN_ROOT, "traces", experiment, cell_id, "seed_" + str(seed).zfill(6) + ".json.gz")
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return json.load(handle)


def e1_figure():
    panels = [["E1-f9670c8db5", "AEWMA, raw β: TtD 1 round"], ["E1-cc818a5b33", "AEWMA, normalized β: TtD 12 rounds"], ["E1-bc74d50328", "Static: TtD 8 rounds"]]
    figure, axes = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
    for index in range(3):
        trace = read_trace("E1", panels[index][0], 0)
        trust = np.array(trace["log"]["trust"])
        attackers = [17, 18, 19]
        honest = []
        for node in range(17):
            honest.append(node)
        rounds = np.arange(trust.shape[0])
        axis = axes[index]
        style(axis)
        axis.plot(rounds, np.mean(trust[:, honest], axis=1), color=COLORS["honest"], linewidth=2, label="Honest mean (17)")
        axis.plot(rounds, np.mean(trust[:, attackers], axis=1), color=COLORS["attacker"], linewidth=2, linestyle="--", label="Attacker mean (3)")
        axis.axhline(0.4, color=COLORS["muted"], linewidth=1, linestyle=":")
        axis.axvline(100, color=COLORS["muted"], linewidth=1)
        axis.text(139, 0.42, "τ = 0.4", color=INK, fontsize=8, ha="right")
        axis.set_xlim(90, 139)
        axis.set_ylim(0, 1.02)
        axis.set_title(panels[index][1], fontsize=10, color=INK, loc="left")
        axis.set_xlabel("Round (attack starts at 100)", fontsize=9, color=INK)
    axes[0].set_ylabel("Trust", fontsize=9, color=INK)
    axes[0].legend(frameon=False, fontsize=8, loc="center left")
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_E1_trust_seed0.png"), dpi=160)
    plt.close(figure)


def primary_rows(reading):
    selected = {}
    for row in read_table("E2", "cells"):
        if not row["run_label"].startswith("PRIMARY-BY-PROVENANCE") or row["gamma_mode"] != reading:
            continue
        key = row["beta_mode"]
        if row["method"] == "static":
            key = "static"
        if key not in selected:
            selected[key] = []
        selected[key].append(row)
    return selected


def e2_figure():
    titles = {"std": "SD × γ (textual anchor)", "variance": "Variance × γ (cross-reading)"}
    figure, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    position = 0
    offsets = {"raw": -0.08, "normalized": 0.0, "static": 0.08}
    for reading in ["std", "variance"]:
        axis = axes[position]
        style(axis)
        rows = primary_rows(reading)
        for key in ["raw", "normalized", "static"]:
            ordered = sorted(rows[key], key=sort_gamma)
            xs = []
            ys = []
            low = []
            high = []
            for row in ordered:
                xs.append(float(row["gamma"]) + offsets[key])
                mean = float(row["fpr_event_ever_pct_mean"])
                ys.append(mean)
                low.append(mean - max(0.0, float(row["fpr_event_ever_pct_ci_low"])))
                high.append(min(100.0, float(row["fpr_event_ever_pct_ci_high"])) - mean)
            axis.errorbar(xs, ys, yerr=[low, high], color=COLORS[key], marker=MARKERS[key], markersize=6, linewidth=1.8, capsize=3, label=LABELS[key])
        axis.errorbar([5.22], [6.9], yerr=[[1.7], [1.7]], color=COLORS["paper"], marker="D", markersize=6, linestyle="none", capsize=3, label="Paper static at 5×")
        axis.errorbar([5.34], [0.06], yerr=[[0.06], [0.14]], color=COLORS["paper"], marker="P", markersize=7, linestyle="none", capsize=3, label="Paper AEWMA at 5×")
        axis.set_title(titles[reading], fontsize=10, color=INK, loc="left")
        axis.set_xlabel("Volatility factor γ", fontsize=9, color=INK)
        axis.set_xticks([1, 2, 3, 4, 5])
        axis.set_ylim(-3, 100)
        position = position + 1
    axes[0].set_ylabel("Honest nodes ever flagged, % (95% CI)", fontsize=9, color=INK)
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_E2_fpr_primary.png"), dpi=160)
    plt.close(figure)


def sort_gamma(row):
    return float(row["gamma"])


def capture_figure():
    path = os.path.join(EVIDENCE, "mechanism", "E2_replayed_round_traces.csv")
    scenarios = ["AEWMA raw, SD x5, flagged run", "AEWMA normalized, SD x5, flagged run"]
    figure, axes = plt.subplots(2, 2, figsize=(10, 5), sharex=True)
    with open(path, newline="") as handle:
        rows = []
        for row in csv.DictReader(handle):
            rows.append(row)
    for column in range(2):
        rounds = []
        honest_degree = []
        attacker_degree = []
        honest_flags = []
        attackers_in = []
        seed = ""
        for row in rows:
            if row["scenario"] == scenarios[column]:
                seed = row["seed"]
                rounds.append(int(row["round"]))
                honest_degree.append(int(row["honest_degree_min"]))
                attacker_degree.append(int(row["attacker_degree_max"]))
                honest_flags.append(int(row["honest_flagged"]))
                attackers_in.append(int(row["attackers_in_consensus_set"]))
        top = axes[0][column]
        style(top)
        top.step(rounds, honest_degree, where="mid", color=COLORS["honest"], linewidth=2, label="Lowest honest-node degree")
        top.step(rounds, attacker_degree, where="mid", color=COLORS["attacker"], linewidth=2, linestyle="--", label="Attacker degree")
        top.set_title(scenarios[column].replace("x5", "× 5") + ", seed " + seed, fontsize=10, color=INK, loc="left")
        top.set_ylabel("Conflict-graph degree", fontsize=9, color=INK)
        bottom = axes[1][column]
        style(bottom)
        bottom.step(rounds, honest_flags, where="mid", color=COLORS["honest"], linewidth=2, label="Honest nodes flagged (of 17)")
        bottom.step(rounds, attackers_in, where="mid", color=COLORS["attacker"], linewidth=2, linestyle="--", label="Attackers in consensus set")
        bottom.set_xlabel("Round", fontsize=9, color=INK)
        bottom.set_ylabel("Nodes", fontsize=9, color=INK)
    axes[0][0].legend(frameon=False, fontsize=8, loc="lower right")
    axes[1][0].legend(frameon=False, fontsize=8, loc="upper left")
    figure.tight_layout()
    figure.savefig(os.path.join(OUT, "fig_E2_consensus_capture.png"), dpi=160)
    plt.close(figure)


def main():
    os.makedirs(OUT, exist_ok=True)
    e1_figure()
    e2_figure()
    capture_figure()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
