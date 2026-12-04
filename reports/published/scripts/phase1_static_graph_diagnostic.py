import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from dtd.journal_calibration import calibrate
from dtd.journal_config import config_hash, journal_params
from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports

OUT = os.path.join(ROOT, "results", "published", "phase1_diagnostics")
SEEDS = [0, 1, 2, 3, 4]
HORIZON = 100
CHECK_ROUNDS = [0, 1, 2, 3, 5, 10, 25, 50, 99]
CASES = [
    {"label": "static, shared theta (assumption A-04)", "profile": "journal_raw_beta__variance_gamma", "method": "static", "theta_policy": "shared", "run_label": "PRIMARY ASSUMPTION"},
    {"label": "static, K-scaled theta", "profile": "journal_raw_beta__variance_gamma", "method": "static", "theta_policy": "k_scaled", "run_label": "DIAGNOSTIC - NOT THE PAPER'S DEFINED CONFIGURATION"},
    {"label": "static, elapsed-rounds-scaled theta", "profile": "journal_raw_beta__variance_gamma", "method": "static", "theta_policy": "horizon_scaled", "run_label": "DIAGNOSTIC - NOT THE PAPER'S DEFINED CONFIGURATION"},
    {"label": "AEWMA, raw beta, shared theta", "profile": "journal_raw_beta__variance_gamma", "method": "aewma", "theta_policy": "shared", "run_label": "PRIMARY ASSUMPTION"},
    {"label": "AEWMA, normalized beta, shared theta", "profile": "journal_normalized_beta__variance_gamma", "method": "aewma", "theta_policy": "shared", "run_label": "PRIMARY ASSUMPTION"},
]
COLORS = ["#2a6fdb", "#7aa6ec", "#b9cdf2", "#d1495b", "#edae49"]


def first_round_at_least(values, level):
    for t in range(len(values)):
        if values[t] >= level:
            return t
    return None


def members_text(members):
    parts = []
    for node in members:
        parts.append(str(node))
    return ";".join(parts)


def main():
    os.makedirs(OUT, exist_ok=True)
    summary_rows = []
    trace_rows = []
    curves = {}
    for case in CASES:
        params = calibrate(journal_params(case["profile"], {"T": HORIZON, "first_malicious_round": HORIZON, "theta_policy": case["theta_policy"]}))
        for seed in SEEDS:
            generated = generate_reports(params, seed, None)
            assert int(generated["malicious"].sum()) == 0
            log = run_journal(generated["reports"], params, case["method"], None)
            honest = generated["honest"]
            attackers = generated["designated"]
            honest_flag_rounds = 0
            honest_ever = 0
            attacker_ever = 0
            for node in honest:
                count = int(log["flagged"][:, node].sum())
                honest_flag_rounds = honest_flag_rounds + count
                if count > 0:
                    honest_ever = honest_ever + 1
            for node in attackers:
                if int(log["flagged"][:, node].sum()) > 0:
                    attacker_ever = attacker_ever + 1
            attackers_flagged_99 = 0
            for node in attackers:
                if log["flagged"][HORIZON - 1, node]:
                    attackers_flagged_99 = attackers_flagged_99 + 1
            attacker_in_mis_rounds = 0
            for t in range(HORIZON):
                for node in attackers:
                    if node in log["mis_members"][t]:
                        attacker_in_mis_rounds = attacker_in_mis_rounds + 1
                        break
            row = {}
            row["case"] = case["label"]
            row["run_label"] = case["run_label"]
            row["method"] = case["method"]
            row["beta_mode"] = params["beta_mode"]
            row["theta_policy"] = case["theta_policy"]
            row["seed"] = seed
            row["config_hash"] = config_hash(params)
            row["theta_base"] = params["theta"]
            row["first_round_density_ge_0.99"] = first_round_at_least(log["density"], 0.99)
            for t in CHECK_ROUNDS:
                row["density_r" + str(t)] = round(float(log["density"][t]), 4)
                row["mis_size_r" + str(t)] = int(log["mis_size"][t])
            row["mis_members_r99"] = members_text(log["mis_members"][HORIZON - 1])
            row["rounds_with_attacker_in_mis"] = attacker_in_mis_rounds
            row["honest_ever_flagged_0_99"] = honest_ever
            row["honest_flagged_node_rounds_0_99"] = honest_flag_rounds
            row["attackers_ever_flagged_0_99"] = attacker_ever
            row["attackers_flagged_round_99"] = attackers_flagged_99
            row["honest_trust_r99_min"] = round(float(np.min(log["trust"][HORIZON - 1, honest])), 4)
            row["honest_trust_r99_mean"] = round(float(np.mean(log["trust"][HORIZON - 1, honest])), 4)
            row["alpha_mean"] = round(float(np.mean(log["alpha"])), 4)
            summary_rows.append(row)
            if seed == 0:
                curves[case["label"]] = {"density": log["density"], "mis_size": log["mis_size"]}
                for t in range(HORIZON):
                    trace = {}
                    trace["case"] = case["label"]
                    trace["round"] = t
                    trace["sigma"] = float(log["sigma"][t])
                    trace["sigma_normal"] = float(log["sigma_normal"][t])
                    trace["beta_effective"] = float(log["beta_effective"][t])
                    trace["beta_star"] = float(log["beta_star"][t])
                    trace["alpha"] = float(log["alpha"][t])
                    trace["theta"] = float(log["theta"][t])
                    trace["density"] = float(log["density"][t])
                    trace["mis_size"] = int(log["mis_size"][t])
                    trace["mis_members"] = members_text(log["mis_members"][t])
                    trace["mis_order"] = members_text(log["mis_order"][t])
                    trace["honest_flagged"] = int(log["flagged"][t, honest].sum())
                    trace["attackers_flagged"] = int(log["flagged"][t, attackers].sum())
                    trace["honest_trust_min"] = float(np.min(log["trust"][t, honest]))
                    trace["attacker_trust_min"] = float(np.min(log["trust"][t, attackers]))
                    trace_rows.append(trace)
    write_csv(os.path.join(OUT, "pre_attack_graph_summary.csv"), summary_rows)
    write_csv(os.path.join(OUT, "pre_attack_graph_trace_seed0.csv"), trace_rows)
    plot(curves)
    for row in summary_rows:
        if row["seed"] == 0:
            print(row["case"], "| first round density >= 0.99:", row["first_round_density_ge_0.99"], "| |C| r0,r1,r2,r5,r99:", row["mis_size_r0"], row["mis_size_r1"], row["mis_size_r2"], row["mis_size_r5"], row["mis_size_r99"], "| C at r99:", row["mis_members_r99"], "| honest ever flagged:", row["honest_ever_flagged_0_99"], "| attackers ever flagged:", row["attackers_ever_flagged_0_99"])


def write_csv(path, rows):
    columns = []
    for key in rows[0]:
        columns.append(key)
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print("wrote", path, len(rows), "rows")


def plot(curves):
    figure = plt.figure(figsize=(10, 4.2))
    left = figure.add_subplot(1, 2, 1)
    right = figure.add_subplot(1, 2, 2)
    rounds = np.arange(HORIZON)
    position = 0
    for case in CASES:
        label = case["label"]
        left.plot(rounds, curves[label]["density"], color=COLORS[position], linewidth=2, label=label)
        right.plot(rounds, curves[label]["mis_size"], color=COLORS[position], linewidth=2, label=label)
        position = position + 1
    left.set_title("Conflict-graph density, rounds 0-99 (seed 0)", fontsize=10)
    left.set_xlabel("round")
    left.set_ylabel("edges / (N(N-1)/2)")
    left.set_ylim(-0.02, 1.02)
    right.set_title("Greedy consensus-set size |C_t|", fontsize=10)
    right.set_xlabel("round")
    right.set_ylabel("|C_t|")
    right.set_ylim(0, 21)
    for axis in [left, right]:
        axis.grid(color="#e5e5e5", linewidth=0.8)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
    right.legend(fontsize=7, frameon=False, loc="center right")
    figure.text(0.01, 0.01, "Pre-attack diagnostic only (no malicious reports). K-scaled and elapsed-rounds-scaled theta: DIAGNOSTIC - NOT THE PAPER'S DEFINED CONFIGURATION.", fontsize=7, color="#555555")
    figure.tight_layout(rect=[0, 0.04, 1, 1])
    path = os.path.join(OUT, "pre_attack_graph_density.png")
    figure.savefig(path, dpi=130)
    print("wrote", path)


if __name__ == "__main__":
    main()
