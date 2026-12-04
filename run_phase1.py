import os
import time

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from dtd.calibration import calibrate
from dtd.config import default_params
from dtd.metrics import fpr_end, fpr_ever, mean_trust_over, recovery_rounds, time_to_detection
from dtd.simulation import make_volatility_schedule, run_simulation

RESULTS_DIR = "results"
SEED = 42
METHODS = ["aewma", "static"]
METHOD_LABELS = {"aewma": "AEWMA", "static": "Static (mean)"}
METHOD_COLORS = {"aewma": "#2a78d6", "static": "#eb6834"}
DETECT_LABEL_OFFSETS = {"aewma": (10, 6), "static": (10, -16)}
TEXT_PRIMARY = "#1f1f1e"
TEXT_SECONDARY = "#5f5e5a"
REFERENCE_GRAY = "#8a8985"
GRID_GRAY = "#e4e3df"


def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(REFERENCE_GRAY)
    ax.spines["bottom"].set_color(REFERENCE_GRAY)
    ax.tick_params(colors=TEXT_SECONDARY)
    ax.grid(True, axis="y", color=GRID_GRAY, linewidth=0.8)
    ax.set_axisbelow(True)


def label_line_end(ax, x, y, text, color):
    ax.plot([x], [y], marker="o", markersize=4, color=color)
    ax.annotate(text, xy=(x, y), xytext=(6, 0), textcoords="offset points", va="center", color=TEXT_PRIMARY, fontsize=9)


def round4(value):
    return round(float(value), 4)


def print_section(title):
    print("")
    print("==== " + title + " ====")


def step_calibration():
    print_section("1. Calibration (D1, D4)")
    params = calibrate(default_params())
    print("mu (mean honest-honest AEWMA weight):", round4(params["mu"]))
    print("expected mu = 2 * sigma_noise / sqrt(pi):", round4(2.0 * params["sigma_noise"] / np.sqrt(np.pi)))
    print("K:", round4(params["K"]))
    print("theta:", round4(params["theta"]))
    print("lambda_penalty = 1/K:", round4(params["lambda_penalty"]))
    print("sigma_calm:", round4(params["sigma_calm"]))
    return params


def step_whitewashing(params):
    print_section("2. Whitewashing run (seed 42)")
    T_switch = params["T_switch"]
    runs = {}
    for method in METHODS:
        result = run_simulation(params, method, SEED, {}, True)
        runs[method] = result
        trust = result["trust"]
        ttds = []
        for node in result["attackers"]:
            ttds.append(time_to_detection(trust, node, T_switch, params["tau"]))
        honest_flagged = 0
        for node in result["honest"]:
            if np.any(result["flagged"][T_switch:, node]):
                honest_flagged = honest_flagged + 1
        honest_mean = mean_trust_over(trust, result["honest"])
        print("")
        print("Method:", METHOD_LABELS[method])
        print("  attackers:", result["attackers"])
        print("  TtD per attacker:", ttds)
        print("  mean TtD:", round4(np.mean(ttds)))
        for t in [99, 100, 101, 105]:
            print("  attacker 17 trust at round", t, ":", round4(trust[t, 17]))
        print("  mean honest trust at round 99:", round4(honest_mean[99]))
        print("  alpha at round 50:", round4(result["alpha"][50]), " alpha at round 110:", round4(result["alpha"][110]))
        print("  sigma at round 50:", round4(result["sigma"][50]), " sigma at round 110:", round4(result["sigma"][110]))
        print("  MIS size at round 50:", int(result["mis_size"][50]), " MIS size at round 110:", int(result["mis_size"][110]))
        print("  honest nodes flagged during the attack:", honest_flagged, "of", len(result["honest"]))
        print("  final stake of attacker 17:", round4(result["stake"][-1, 17]))
    plot_whitewashing(params, runs)
    return runs


def plot_whitewashing(params, runs):
    fig = plt.figure(figsize=(8, 4.5))
    ax = fig.add_subplot(1, 1, 1)
    rounds = np.arange(80, params["T"])
    for method in METHODS:
        trust = runs[method]["trust"]
        values = trust[80:, 17]
        ax.plot(rounds, values, color=METHOD_COLORS[method], linewidth=2, label=METHOD_LABELS[method])
        ttd = time_to_detection(trust, 17, params["T_switch"], params["tau"])
        detect_round = params["T_switch"] + ttd - 1
        if detect_round < params["T"]:
            detect_text = METHOD_LABELS[method] + ": below tau at round " + str(detect_round) + " (TtD " + str(ttd) + ")"
            ax.plot([detect_round], [trust[detect_round, 17]], marker="o", markersize=6, color=METHOD_COLORS[method])
            ax.annotate(detect_text, xy=(detect_round, trust[detect_round, 17]), xytext=DETECT_LABEL_OFFSETS[method], textcoords="offset points", color=TEXT_PRIMARY, fontsize=9)
    ax.axhline(params["tau"], color=REFERENCE_GRAY, linewidth=1, linestyle="--")
    ax.annotate("tau = " + str(params["tau"]), xy=(81, params["tau"]), xytext=(0, 4), textcoords="offset points", color=TEXT_SECONDARY, fontsize=9)
    ax.axvline(params["T_switch"], color=REFERENCE_GRAY, linewidth=1, linestyle=":")
    ax.annotate("T_switch = " + str(params["T_switch"]), xy=(params["T_switch"], 1.02), xytext=(4, 0), textcoords="offset points", color=TEXT_SECONDARY, fontsize=9)
    ax.set_xlim(80, params["T"])
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("Round", color=TEXT_SECONDARY)
    ax.set_ylabel("Trust score of attacker 17", color=TEXT_SECONDARY)
    ax.set_title("Whitewashing attack: attacker 17 trust (seed 42)", color=TEXT_PRIMARY, loc="left")
    style_axes(ax)
    ax.legend(frameon=False, loc="center right")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, "phase1_whitewashing.png"), dpi=150)
    plt.close(fig)


def step_flash_crash(params):
    print_section("3. Flash crash (50x in rounds 75-85, no attackers, T = 120, seed 42)")
    crash_params = dict(params)
    crash_params["n_attackers"] = 0
    crash_params["T"] = 120
    crash_start = 75
    crash_end = 85
    schedule = make_volatility_schedule(crash_params["T"], crash_start, crash_end, 50.0)
    curves = {}
    for method in METHODS:
        result = run_simulation(crash_params, method, SEED, schedule, False)
        honest_mean = mean_trust_over(result["trust"], result["honest"])
        curves[method] = honest_mean
        recovery = recovery_rounds(honest_mean, crash_start, crash_end, 0.01)
        print("")
        print("Method:", METHOD_LABELS[method])
        for t in [70, 80, 85, 90, 100, 119]:
            print("  mean honest trust at round", t, ":", round4(honest_mean[t]))
        print("  min mean honest trust during crash:", round4(min(honest_mean[crash_start:crash_end + 1])))
        print("  MIS size at rounds 70, 80, 90:", int(result["mis_size"][70]), int(result["mis_size"][80]), int(result["mis_size"][90]))
        print("  alpha at round 80:", round4(result["alpha"][80]))
        if recovery is None:
            print("  recovery rounds: not recovered")
        else:
            print("  recovery rounds:", recovery)
    plot_flash_crash(crash_params, curves, crash_start, crash_end)
    return curves


def plot_flash_crash(crash_params, curves, crash_start, crash_end):
    fig = plt.figure(figsize=(8, 4.5))
    ax = fig.add_subplot(1, 1, 1)
    rounds = np.arange(crash_params["T"])
    ax.axvspan(crash_start - 0.5, crash_end + 0.5, color="#f1efe9", linewidth=0)
    ax.annotate("50x volatility (rounds 75-85)", xy=(crash_start, 1.02), xytext=(0, 0), textcoords="offset points", color=TEXT_SECONDARY, fontsize=9)
    for method in METHODS:
        values = curves[method]
        ax.plot(rounds, values, color=METHOD_COLORS[method], linewidth=2, label=METHOD_LABELS[method])
        label_line_end(ax, rounds[-1], values[-1], METHOD_LABELS[method], METHOD_COLORS[method])
    ax.axhline(crash_params["tau"], color=REFERENCE_GRAY, linewidth=1, linestyle="--")
    ax.annotate("tau = " + str(crash_params["tau"]), xy=(1, crash_params["tau"]), xytext=(0, 4), textcoords="offset points", color=TEXT_SECONDARY, fontsize=9)
    ax.set_xlim(0, crash_params["T"] + 14)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("Round", color=TEXT_SECONDARY)
    ax.set_ylabel("Mean honest trust", color=TEXT_SECONDARY)
    ax.set_title("Flash crash: mean honest trust (seed 42)", color=TEXT_PRIMARY, loc="left")
    style_axes(ax)
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, "phase1_flash_crash.png"), dpi=150)
    plt.close(fig)


def step_volatility(params):
    print_section("4. 5x volatility from T_switch, no attack (seed 42)")
    schedule = make_volatility_schedule(params["T"], params["T_switch"], params["T"] - 1, 5.0)
    last = params["T"] - 1
    for method in METHODS:
        result = run_simulation(params, method, SEED, schedule, False)
        ever = fpr_ever(result["trust"], result["honest"], params["tau"], params["T_switch"], last)
        end = fpr_end(result["trust"], result["honest"], params["tau"], last)
        honest_mean = mean_trust_over(result["trust"], result["honest"])
        window_mis = result["mis_size"][params["T_switch"]:]
        print("")
        print("Method:", METHOD_LABELS[method])
        print("  FPR ever flagged (D12a), rounds 100-139:", round(ever, 1), "%")
        print("  FPR flagged at end (D12b), round 139:", round(end, 1), "%")
        print("  mean honest trust at rounds 99 and 139:", round4(honest_mean[99]), round4(honest_mean[last]))
        print("  alpha at round 120:", round4(result["alpha"][120]), " sigma at round 120:", round4(result["sigma"][120]))
        print("  MIS size during window: min", int(np.min(window_mis)), " mean", round(float(np.mean(window_mis)), 1), " max", int(np.max(window_mis)))


def step_paper_targets(whitewashing_runs, params):
    print_section("5. Paper targets (for information only, single seed, not a reproduction)")
    for method in METHODS:
        result = whitewashing_runs[method]
        ttds = []
        for node in result["attackers"]:
            ttds.append(time_to_detection(result["trust"], node, params["T_switch"], params["tau"]))
        if method == "aewma":
            paper = 1.7
        else:
            paper = 9.0
        print(METHOD_LABELS[method], " ours TtD:", round4(np.mean(ttds)), " paper TtD:", paper)


def main():
    start = time.time()
    os.makedirs(RESULTS_DIR, exist_ok=True)
    params = step_calibration()
    whitewashing_runs = step_whitewashing(params)
    step_flash_crash(params)
    step_volatility(params)
    step_paper_targets(whitewashing_runs, params)
    print("")
    print("Saved results/phase1_whitewashing.png and results/phase1_flash_crash.png")
    print("Total time (s):", round(time.time() - start, 1))


if __name__ == "__main__":
    main()
