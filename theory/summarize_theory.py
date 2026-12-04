import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments import common
from theory.run_theory import THEORY_DIR, write


def read(name):
    return common.read_rows(os.path.join(THEORY_DIR, name))


def truthy(text):
    return text in ["True", "1", "true"]


def attack_summary():
    rows = read("theorem2_property1_per_attacker.csv")
    groups = {}
    order = []
    for row in rows:
        key = row["delta"]
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(row)
    output = []
    for key in order:
        group = groups[key]
        detected = 0
        bound_total = 0.0
        bound_count = 0
        violated_t2 = 0
        violated_p1_0 = 0
        violated_p1_1 = 0
        domains = {}
        trust_end_total = 0.0
        for row in group:
            if truthy(row["detected"]):
                detected = detected + 1
            if row["theorem2_bound"] != "":
                bound_total = bound_total + float(row["theorem2_bound"])
                bound_count = bound_count + 1
            if truthy(row["theorem2_violated"]):
                violated_t2 = violated_t2 + 1
            if truthy(row["property1_violated_eps0"]):
                violated_p1_0 = violated_p1_0 + 1
            if truthy(row["property1_violated_eps1"]):
                violated_p1_1 = violated_p1_1 + 1
            domains[row["theorem2_domain"]] = domains.get(row["theorem2_domain"], 0) + 1
            trust_end_total = trust_end_total + float(row["trust_end"])
        out = {}
        out["delta"] = key
        out["attackers"] = len(group)
        out["detected_pct"] = 100.0 * detected / len(group)
        out["theorem2_bound_mean"] = None
        if bound_count > 0:
            out["theorem2_bound_mean"] = bound_total / bound_count
        out["theorem2_violated_pct"] = 100.0 * violated_t2 / len(group)
        out["property1_eps0_violated_pct"] = 100.0 * violated_p1_0 / len(group)
        out["property1_eps1_violated_pct"] = 100.0 * violated_p1_1 / len(group)
        out["attacker_trust_end_mean"] = trust_end_total / len(group)
        out["floor_K_ln_1_over_tau"] = float(group[0]["floor_K_ln_1_over_tau"])
        text = ""
        for domain in domains:
            text = text + domain + ": " + str(domains[domain]) + "; "
        out["theorem2_domains"] = text
        output.append(out)
    write("theorem2_property1_summary.csv", output)
    return output


def recovery_summary():
    rows = read("property3_theorem4_per_node_recovery.csv")
    groups = {}
    order = []
    for row in rows:
        key = row["profile"] + "|" + row["control_no_crash"]
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(row)
    output = []
    for key in order:
        group = groups[key]
        recovered = 0
        within = 0
        rounds_total = 0.0
        predicted_total = 0.0
        excess_total = 0.0
        for row in group:
            if truthy(row["recovered"]):
                recovered = recovered + 1
                rounds_total = rounds_total + float(row["recovery_rounds"])
            if truthy(row["within_bound"]):
                within = within + 1
            predicted_total = predicted_total + float(row["corrected_prediction"])
            excess_total = excess_total + float(row["excess_weight_at_end"])
        out = {}
        out["profile"] = group[0]["profile"]
        out["control_no_crash"] = group[0]["control_no_crash"]
        out["node_runs"] = len(group)
        out["recovered_pct"] = 100.0 * recovered / len(group)
        out["within_theorem4_bound_pct"] = 100.0 * within / len(group)
        out["recovery_rounds_mean_if_recovered"] = None
        if recovered > 0:
            out["recovery_rounds_mean_if_recovered"] = rounds_total / recovered
        out["excess_weight_mean"] = excess_total / len(group)
        out["corrected_prediction_mean"] = predicted_total / len(group)
        output.append(out)
    write("property3_theorem4_summary.csv", output)
    return output


def theorem3_summary():
    rows = read("theorem3_fpr_suppression.csv")
    counts = {}
    order = []
    for row in rows:
        key = row["profile"] + "|" + row["static"] + "|" + row["sigma_normal_reading"] + "|" + row["metric"]
        if key not in counts:
            counts[key] = {"holds": 0, "violated": 0, "inconclusive": 0, "row": row}
            order.append(key)
        counts[key][row["verdict"]] = counts[key][row["verdict"]] + 1
    output = []
    for key in order:
        entry = counts[key]
        out = {}
        out["profile"] = entry["row"]["profile"]
        out["static"] = entry["row"]["static"]
        out["sigma_normal_reading"] = entry["row"]["sigma_normal_reading"]
        out["metric"] = entry["row"]["metric"]
        out["gammas_holds"] = entry["holds"]
        out["gammas_violated"] = entry["violated"]
        out["gammas_inconclusive"] = entry["inconclusive"]
        output.append(out)
    write("theorem3_summary.csv", output)
    return output


def main():
    for row in attack_summary():
        print("delta", row["delta"], "detected", round(row["detected_pct"], 1), "% | T2 bound", row["theorem2_bound_mean"], "violated", round(row["theorem2_violated_pct"], 1), "% | P1 eps0", round(row["property1_eps0_violated_pct"], 1), "% eps1", round(row["property1_eps1_violated_pct"], 1), "% | trust end", round(row["attacker_trust_end_mean"], 3), "|", row["theorem2_domains"])
    for row in recovery_summary():
        print(row["profile"], "control_no_crash =", row["control_no_crash"], "recovered", round(row["recovered_pct"], 1), "% within bound", round(row["within_theorem4_bound_pct"], 1), "% mean rounds", row["recovery_rounds_mean_if_recovered"], "excess", round(row["excess_weight_mean"], 3), "corrected", round(row["corrected_prediction_mean"], 2))
    for row in theorem3_summary():
        print(row["profile"], row["static"], row["sigma_normal_reading"], row["metric"], "holds", row["gammas_holds"], "violated", row["gammas_violated"], "inconclusive", row["gammas_inconclusive"])


if __name__ == "__main__":
    main()
