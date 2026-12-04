import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import numpy as np

from benchmark import plot_style as style
from dtd.config import profile_params
from experiments import common
from experiments.v2 import common_v2 as v2
from experiments.v2 import paper_experiments as pe
from experiments.v2.summarize_v2 import PROFILES_RUN, stats_for

COLORS = {"aewma": "#2a78d6", "static_raw": "#8a8985", "static_mean": "#eb6834"}
LINESTYLES = {"aewma": "-", "static_raw": ":", "static_mean": "--"}
SHORT_LABELS = {"aewma": "AEWMA", "static_raw": "Static, Eq. 2 sums (track A)", "static_mean": "Static, time-averaged (track B)"}
TAU = 0.4


def gamma_label(profile):
    if profile_params(profile)["gamma_mode"] == "variance":
        return "γ (multiplies the honest report variance, Eq. 5)"
    return "γ (multiplies the honest noise standard deviation, Sec. 7.1 prose)"


def figure_dir(profile):
    return v2.folder(profile, "figures")


def load_trace(profile, key, method, seed):
    return v2.load_trace(profile, key, {"method": method, "seed": seed}, ["method", "seed"])


def km_curve(profile, group):
    points = {"time": [0], "share": [1.0]}
    path = os.path.join(v2.folder(profile, "summary"), "detection_km.csv")
    for row in common.read_rows(path):
        if row["experiment"] == "e1" and row["group"] == group:
            points["time"].append(int(row["time"]))
            points["share"].append(float(row["undetected_share"]))
    points["time"].append(41)
    points["share"].append(points["share"][-1])
    return points


def fig3(profile):
    grid = style.make_grid(1, 2, (12, 4.4))
    left = grid["axes"][0][0]
    for method in v2.ALL_METHODS:
        trace = load_trace(profile, "e1", method, 0)
        left.plot(np.arange(trace["trust"].shape[0]), trace["trust"][:, pe.TRACKED_ATTACKER], color=COLORS[method], linestyle=LINESTYLES[method], linewidth=2, label=SHORT_LABELS[method])
    left.axhline(TAU, color=style.REFERENCE_GRAY, linewidth=1)
    left.text(81, TAU + 0.02, "τ = 0.4", color=style.TEXT_SECONDARY, fontsize=8)
    left.axvline(100, color=style.GRID_GRAY, linewidth=1)
    left.set_xlim(80, 125)
    left.set_ylim(-0.02, 1.02)
    style.style_axes(left, "Attacker 17, seed 0 (same reports, all methods)", "round (attack from round 100)", "trust S")
    left.legend(loc="lower left", frameon=False, fontsize=8)
    right = grid["axes"][0][1]
    for method in v2.ALL_METHODS:
        points = km_curve(profile, method)
        right.step(points["time"], points["share"], where="post", color=COLORS[method], linestyle=LINESTYLES[method], linewidth=2, label=SHORT_LABELS[method])
    style.style_axes(right, "Attackers not yet flagged (300 attackers)", "rounds since the attack began", "undetected share")
    right.set_xlim(0, 41)
    right.set_ylim(-0.02, 1.02)
    grid["fig"].suptitle("Fig. 3 regenerated: whitewashing attack (" + profile + ")", x=0.01, ha="left", fontsize=11, color=style.TEXT_PRIMARY)
    return style.save(grid["fig"], figure_dir(profile), "fig3_whitewashing.png", 0.92)


def fig4(profile):
    rows = common.read_rows(v2.raw_file(profile, "e2"))
    grid = style.make_grid(1, 2, (12, 4.4))
    panels = [["fpr_d12a", "D12a: honest nodes ever flagged, rounds 100-139 (%)"], ["fpr_d12c", "D12c: honest node-rounds flagged, rounds 100-139 (%)"]]
    for index in range(2):
        ax = grid["axes"][0][index]
        metric = panels[index][0]
        for method in v2.ALL_METHODS:
            means = []
            lows = []
            highs = []
            for gamma in pe.GAMMAS:
                stats = stats_for(rows, {"method": method, "gamma": gamma}, metric)
                means.append(stats["mean"])
                lows.append(stats["mean"] - stats["ci_low"])
                highs.append(stats["ci_high"] - stats["mean"])
            ax.errorbar(pe.GAMMAS, means, yerr=[lows, highs], color=COLORS[method], linestyle=LINESTYLES[method], marker="o", markersize=6, linewidth=2, capsize=3, label=SHORT_LABELS[method])
        style.style_axes(ax, panels[index][1], gamma_label(profile), "FPR (%)")
        ax.set_xticks(pe.GAMMAS)
    grid["axes"][0][0].legend(loc="center left", frameon=False, fontsize=8)
    grid["fig"].suptitle("Fig. 4 regenerated: false positives vs volatility, no attack, 100 runs per point, 95% intervals (" + profile + ")", x=0.01, ha="left", fontsize=11, color=style.TEXT_PRIMARY)
    return style.save(grid["fig"], figure_dir(profile), "fig4_fpr_vs_gamma.png", 0.92)


def fig5(profile):
    curves = {}
    for row in common.read_rows(v2.curves_file(profile, "e3")):
        values = []
        t = 0
        while ("t" + str(t)) in row:
            values.append(float(row["t" + str(t)]))
            t = t + 1
        if row["method"] not in curves:
            curves[row["method"]] = []
        curves[row["method"]].append(values)
    grid = style.make_grid(1, 1, (9, 4.4))
    ax = grid["axes"][0][0]
    ax.axvspan(pe.CRASH_START - 0.5, pe.CRASH_END + 0.5, color=style.NIGHT_GRAY)
    ax.text(pe.CRASH_START, 1.0, "crash, rounds 75-85 (11 rounds), γ = 50", color=style.TEXT_SECONDARY, fontsize=8)
    for method in v2.ALL_METHODS:
        averaged = np.mean(np.array(curves[method]), axis=0)
        ax.plot(np.arange(len(averaged)), averaged, color=COLORS[method], linestyle=LINESTYLES[method], linewidth=2, label=SHORT_LABELS[method])
    ax.axhline(TAU, color=style.REFERENCE_GRAY, linewidth=1)
    ax.set_xlim(55, 119)
    ax.set_ylim(-0.02, 1.05)
    style.style_axes(ax, "Mean honest trust, averaged over 30 runs; first possible recovery round is 86", "round", "mean honest trust")
    ax.legend(loc="center right", frameon=False, fontsize=8)
    grid["fig"].suptitle("Fig. 5 regenerated: flash crash (" + profile + "; " + gamma_label(profile) + ")", x=0.01, ha="left", fontsize=10, color=style.TEXT_PRIMARY)
    return style.save(grid["fig"], figure_dir(profile), "fig5_flash_crash.png", 0.92)


def fig6(profile):
    rows = common.read_rows(v2.raw_file(profile, "e4"))
    betas = pe.beta_values()
    grid = style.make_grid(1, 3, (15, 4.6))
    panels = [["fpr_d12a", "D12a (%)"], ["fpr_d12c", "D12c (%)"]]
    for index in range(2):
        ax = grid["axes"][0][index]
        matrix = np.zeros((len(pe.GAMMAS), len(betas)))
        for a in range(len(pe.GAMMAS)):
            for b in range(len(betas)):
                matrix[a, b] = stats_for(rows, {"sweep": "fpr", "beta": betas[b], "gamma": pe.GAMMAS[a]}, panels[index][0])["mean"]
        image = ax.imshow(matrix, aspect="auto", origin="lower", cmap="Blues", extent=[0.05, 2.05, 0.5, 5.5])
        grid["fig"].colorbar(image, ax=ax, label=panels[index][1])
        ax.axvline(1.0, color=style.TEXT_PRIMARY, linestyle="--", linewidth=1)
        ax.set_title("AEWMA " + panels[index][1] + ", 50 runs per cell", loc="left", fontsize=10, color=style.TEXT_PRIMARY)
        ax.set_xlabel("β", color=style.TEXT_SECONDARY)
        ax.set_ylabel("γ", color=style.TEXT_SECONDARY)
    ax = grid["axes"][0][2]
    delays = []
    rates = []
    for beta in betas:
        delays.append(stats_for(rows, {"sweep": "detection", "beta": beta}, "detect_delay_mean")["mean"])
        rates.append(stats_for(rows, {"sweep": "detection", "beta": beta}, "detect_rate")["mean"])
    ax.plot(betas, delays, color=COLORS["aewma"], marker="o", markersize=5, linewidth=2, label="mean delay of detected attackers")
    style.style_axes(ax, "Detection sweep (γ = 1, δ = 3)", "β", "rounds")
    ax.text(0.1, max(delays) + 0.05, "detection rate: " + str(round(min(rates), 1)) + "-" + str(round(max(rates), 1)) + "%", color=style.TEXT_SECONDARY, fontsize=8)
    ax.set_ylim(0, max(delays) + 0.5)
    grid["fig"].suptitle("Fig. 6 regenerated: β sensitivity (" + profile + "; " + gamma_label(profile) + ")", x=0.01, ha="left", fontsize=10, color=style.TEXT_PRIMARY)
    return style.save(grid["fig"], figure_dir(profile), "fig6_beta_sensitivity.png", 0.9)


def main():
    for profile in PROFILES_RUN:
        if not os.path.exists(v2.raw_file(profile, "e1")):
            continue
        fig3(profile)
        fig4(profile)
        fig5(profile)
        fig6(profile)


if __name__ == "__main__":
    main()
