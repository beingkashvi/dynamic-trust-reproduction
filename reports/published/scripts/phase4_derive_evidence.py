import collections
import csv
import gzip
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

import phase3_capture_audit
from dtd.journal_metrics import first_recovery, summary_stats
from experiments.published import runner

RUN_ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2_phase4")
PHASE3_ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2")
OUT = os.path.join(ROOT, "reports", "published", "phase4_evidence", "derived")
CHECKPOINTS = [74, 75, 80, 85, 86, 87, 88, 89, 90, 95, 100, 119, 139]


def read_cell(cell, root):
    rows = []
    for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
        with gzip.open(runner.seed_path(root, cell, seed), "rt", encoding="utf-8") as handle:
            rows.append(json.load(handle))
    return rows


def write_csv(name, rows):
    columns = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    with open(os.path.join(OUT, name), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def identity(cell):
    row = {}
    row["cell_id"] = cell["cell_id"]
    row["run_label"] = ";".join(cell["labels"])
    row["method"] = cell["method"]
    row["beta_mode"] = "not_applicable"
    if cell["beta_applicable"]:
        row["beta_mode"] = cell["beta_mode"]
    row["gamma_mode"] = cell["gamma_mode"]
    return row


def add_stat(row, prefix, values):
    stats = summary_stats(values)
    row[prefix + "_n"] = stats["n"]
    row[prefix + "_mean"] = stats["mean"]
    row[prefix + "_sd"] = stats["sd"]
    row[prefix + "_ci_low"] = stats["ci_low"]
    row[prefix + "_ci_high"] = stats["ci_high"]


def e3_cells():
    return runner.select_cells("E3", None, None)


def plain_e3(cell):
    return cell["schedule"]["end"] == 85 and len(cell["overrides"]) == 1


def excluding_node0(curve):
    values = []
    for value in curve:
        values.append((value * 20.0 - 1.0) / 19.0)
    return values


def e3_checkpoints():
    rows = []
    curves = {}
    for cell in e3_cells():
        if not plain_e3(cell) or "PRIMARY-BY-PROVENANCE" not in cell["labels"]:
            continue
        records = read_cell(cell, RUN_ROOT)
        table = []
        for record in records:
            table.append(record["trace"]["honest_mean_trust"])
        data = np.array(table)
        curves[cell["cell_id"]] = data
        for t in CHECKPOINTS:
            row = identity(cell)
            row["round"] = t
            add_stat(row, "honest_mean_trust", data[:, t].tolist())
            if cell["method"] == "static":
                values = []
                for run in range(data.shape[0]):
                    values.append((data[run, t] * 20.0 - 1.0) / 19.0)
                add_stat(row, "excluding_node0", values)
            rows.append(row)
        row = identity(cell)
        row["round"] = "trough_75_85"
        add_stat(row, "honest_mean_trust", np.min(data[:, 75:86], axis=1).tolist())
        rows.append(row)
    write_csv("E3_trust_checkpoints.csv", rows)
    return curves


def e3_curve_file(curves):
    rows = []
    for cell in e3_cells():
        if cell["cell_id"] not in curves:
            continue
        data = curves[cell["cell_id"]]
        for t in range(data.shape[1]):
            row = identity(cell)
            row["round"] = t
            add_stat(row, "honest_mean_trust", data[:, t].tolist())
            rows.append(row)
    write_csv("E3_mean_trust_curves.csv", rows)


def e3_recovery():
    distribution = []
    per_node = []
    parameters = []
    for cell in e3_cells():
        records = read_cell(cell, RUN_ROOT)
        spec = cell["recovery"]
        runs = []
        alternative = []
        alternative_uncensored = 0
        node_values = []
        never = 0
        sustained_never = 0
        histogram = collections.Counter()
        for record in records:
            value = record["recovery"]["run_recovery"]
            if value is not None:
                runs.append(value)
            curve = record["trace"]["honest_mean_trust"]
            reference = float(np.mean(curve[spec["start"] - 10:spec["start"]]))
            found = None
            for t in range(spec["end"] + 1, len(curve)):
                if abs(curve[t] - reference) <= spec["epsilon"]:
                    found = t - spec["end"]
                    break
            if found is not None:
                alternative.append(found)
                alternative_uncensored = alternative_uncensored + 1
            for item in record["recovery"]["node_recovery_rounds"]:
                if item is None:
                    never = never + 1
                else:
                    node_values.append(item)
                    histogram[item] = histogram[item] + 1
            for item in record["recovery"]["node_recovery_sustained3"]:
                if item is None:
                    sustained_never = sustained_never + 1
        row = identity(cell)
        row["overrides"] = json.dumps(cell["overrides"], sort_keys=True)
        row["runs_recovered"] = len(runs)
        row["runs_total"] = len(records)
        if len(runs) > 0:
            row["run_recovery_min"] = min(runs)
            row["run_recovery_q1"] = float(np.percentile(runs, 25))
            row["run_recovery_median"] = float(np.median(runs))
            row["run_recovery_q3"] = float(np.percentile(runs, 75))
            row["run_recovery_max"] = max(runs)
        row["alt_runs_recovered"] = alternative_uncensored
        if len(alternative) > 0:
            add_stat(row, "alt_recovery_ref_mean_65_74_le_eps", alternative)
        distribution.append(row)
        entry = identity(cell)
        entry["overrides"] = json.dumps(cell["overrides"], sort_keys=True)
        entry["node_runs_total"] = len(records) * len(records[0]["recovery"]["node_recovery_rounds"])
        entry["node_never_recovered"] = never
        entry["node_never_recovered_sustained3"] = sustained_never
        if len(node_values) > 0:
            add_stat(entry, "node_recovery", node_values)
            entry["node_recovery_median"] = float(np.median(node_values))
            entry["node_recovery_p95"] = float(np.percentile(node_values, 95))
        entry["rounds_to_recovery_histogram"] = json.dumps(sorted(histogram.items()))
        per_node.append(entry)
        if plain_e3(cell) and "PRIMARY-BY-PROVENANCE" in cell["labels"]:
            shown = identity(cell)
            during = []
            after = []
            sigma_during = []
            sigma_after = []
            for record in records:
                during.append(float(np.mean(record["trace"]["alpha"][75:86])))
                after.append(float(np.mean(record["trace"]["alpha"][100:140])))
                sigma_during.append(float(np.mean(record["trace"]["sigma"][75:86])))
                sigma_after.append(float(np.mean(record["trace"]["sigma"][100:140])))
            add_stat(shown, "alpha_during_crash", during)
            add_stat(shown, "alpha_rounds_100_139", after)
            add_stat(shown, "sigma_during_crash", sigma_during)
            add_stat(shown, "sigma_rounds_100_139", sigma_after)
            parameters.append(shown)
    write_csv("E3_run_recovery_distribution.csv", distribution)
    write_csv("E3_per_node_recovery.csv", per_node)
    write_csv("E3_alpha_sigma.csv", parameters)


def e3_flagged_nodes():
    rows = []
    for cell in e3_cells():
        if not plain_e3(cell) or "PRIMARY-BY-PROVENANCE" not in cell["labels"]:
            continue
        counts = collections.Counter()
        post_event = []
        at_horizon = []
        ends = []
        for record in read_cell(cell, RUN_ROOT):
            block = record["fpr"]["event"]
            counts[block["ever_count"]] = counts[block["ever_count"]] + 1
            ends.append(block["end_count"])
            post_event.append(record["fpr"]["post_event"]["ever_count"])
            at_horizon.append(record["trace"]["honest_flagged_count"][139])
        row = identity(cell)
        row["event_ever_count_by_runs"] = json.dumps(sorted(counts.items()))
        row["event_end_flagged_mean"] = float(np.mean(ends))
        row["post_event_ever_flagged_mean"] = float(np.mean(post_event))
        row["flagged_at_round_139_mean"] = float(np.mean(at_horizon))
        rows.append(row)
    write_csv("E3_flag_counts.csv", rows)


def e4_audit():
    phase3_capture_audit.RUN_ROOT = RUN_ROOT
    flagged = []
    present = []
    level = []
    screened = 0
    for cell in runner.select_cells("E4", None, None):
        if cell["method"] != "aewma" or cell["schedule"] is None:
            continue
        none_flagged = 0
        all_flagged = 0
        partly_flagged = 0
        presence = 0
        for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
            stored = phase3_capture_audit.read_record(cell, seed)
            screened = screened + 1
            block = stored["fpr"][cell["primary_window"]]
            count = block["ever_count"]
            here = stored["graph"]["attacker_in_mis_rounds_post_switch"] > 0
            if count == 0:
                none_flagged = none_flagged + 1
            elif count == block["denominator"]:
                all_flagged = all_flagged + 1
            else:
                partly_flagged = partly_flagged + 1
            if here:
                presence = presence + 1
            if count == 0 and not here:
                continue
            row = phase3_capture_audit.audit_run(cell, seed, stored)
            row["beta_value"] = cell["overrides"].get("beta_value", 1.0)
            if count > 0:
                flagged.append(row)
            else:
                present.append(row)
        entry = identity(cell)
        entry["beta_value"] = cell["overrides"].get("beta_value", 1.0)
        entry["gamma"] = cell["schedule"]["gamma"]
        entry["runs_none_flagged"] = none_flagged
        entry["runs_all_flagged"] = all_flagged
        entry["runs_partly_flagged"] = partly_flagged
        entry["runs_attacker_in_set_after_switch"] = presence
        level.append(entry)
    write_csv("E4_run_level_flagging_by_cell.csv", level)
    write_rows_gz("E4_capture_audit_flagged_runs.csv.gz", flagged)
    write_rows_gz("E4_capture_audit_present_not_flagged_runs.csv.gz", present)
    only_every = 0
    all_first = 0
    near = 0
    mixed = 0
    no_attacker = 0
    only_no_flag = 0
    for row in flagged:
        if row["flag_rounds_set_only_attackers"] == row["honest_flag_rounds"]:
            only_every = only_every + 1
        if row["honest_flagged_at_first_flag"] == row["honest_denominator"]:
            all_first = all_first + 1
        if abs(row["consensus_error_at_first_flag"] - 3.0) < 0.5:
            near = near + 1
        if row["flag_rounds_set_mixed"] > 0:
            mixed = mixed + 1
        if row["flag_rounds_set_no_attackers"] > 0:
            no_attacker = no_attacker + 1
        if row["rounds_set_only_attackers"] > row["honest_flag_rounds"]:
            only_no_flag = only_no_flag + 1
    present_only = 0
    present_mixed_flags = 0
    for row in present:
        if row["rounds_set_only_attackers"] > 0:
            present_only = present_only + 1
        present_mixed_flags = present_mixed_flags + row["rounds_set_mixed_with_honest_flag"]
    lines = []
    lines.append("POST-HOC EXPLANATORY AUDIT. Round-by-round replay of registered E4 grid seeds with frozen code and parameters; each replay must equal its stored record. Generated by the reproduction code; not independent verification.")
    lines.append("AEWMA E4 grid runs screened: " + str(screened))
    lines.append("Runs with an honest flag in the primary window: " + str(len(flagged)))
    lines.append("  every honest-flag round has an attackers-only set: " + str(only_every))
    lines.append("  all honest nodes flagged in the first flag round: " + str(all_first))
    lines.append("  consensus error at first flag within 0.5 of +3: " + str(near))
    lines.append("  some honest-flag round has a mixed set: " + str(mixed))
    lines.append("  some honest-flag round has no attacker in the set: " + str(no_attacker))
    lines.append("  some attackers-only round has no honest flag: " + str(only_no_flag))
    lines.append("Runs with an attacker in the set after the switch and no honest flag: " + str(len(present)))
    lines.append("  with an attackers-only round: " + str(present_only))
    lines.append("  mixed-set rounds with an honest flag: " + str(present_mixed_flags))
    text = "\n".join(lines) + "\n"
    with open(os.path.join(OUT, "E4_capture_audit_summary.txt"), "w") as handle:
        handle.write(text)
    print(text)


def write_rows_gz(name, rows):
    columns = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    text = phase3_capture_audit.csv_text(columns, rows)
    with gzip.GzipFile(os.path.join(OUT, name), "wb", mtime=0) as raw:
        raw.write(text.encode("utf-8"))


def cross_experiment():
    rows = []
    for cell in runner.select_cells("E4", None, None):
        if cell["method"] != "aewma" or cell["overrides"].get("beta_value") != 1.0:
            continue
        matches = []
        if cell["schedule"] is None:
            for other in runner.select_cells("E1", "PRIMARY-BY-PROVENANCE", None):
                if other["method"] == "aewma" and other["beta_mode"] == cell["beta_mode"]:
                    matches.append(other)
        else:
            for other in runner.select_cells("E2", "PRIMARY-BY-PROVENANCE", None):
                if other["method"] == "aewma" and other["beta_mode"] == cell["beta_mode"] and other["gamma_mode"] == cell["gamma_mode"] and other["schedule"] == cell["schedule"]:
                    matches.append(other)
        if len(matches) != 1:
            raise ValueError("no unique Phase 3 partner for " + cell["cell_id"])
        other = matches[0]
        agree = 0
        differ = 0
        for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
            first = read_seed(cell, seed, RUN_ROOT)
            second = read_seed(other, seed, PHASE3_ROOT)
            same = first["provenance"]["report_hash"] == second["provenance"]["report_hash"]
            same = same and first["fpr"] == second["fpr"] and first["detection"] == second["detection"]
            if same:
                agree = agree + 1
            else:
                differ = differ + 1
        row = {"e4_cell": cell["cell_id"], "phase3_cell": other["cell_id"], "beta_mode": cell["beta_mode"], "seeds_0_49_equal": agree, "seeds_0_49_different": differ}
        rows.append(row)
    write_csv("E4_vs_Phase3_seed_agreement.csv", rows)
    total_differ = 0
    for row in rows:
        total_differ = total_differ + row["seeds_0_49_different"]
    print("E4 vs Phase 3 pairs", len(rows), "seeds differing", total_differ)


def read_seed(cell, seed, root):
    with gzip.open(runner.seed_path(root, cell, seed), "rt", encoding="utf-8") as handle:
        return json.load(handle)


def main():
    os.makedirs(OUT, exist_ok=True)
    curves = e3_checkpoints()
    e3_curve_file(curves)
    e3_recovery()
    e3_flagged_nodes()
    cross_experiment()
    e4_audit()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
