import collections
import csv
import gzip
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import numpy as np

from dtd.journal_engine import run_journal
from dtd.journal_reports import generate_reports
from experiments.published import records, runner

RUN_ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2")
OUT = os.path.join(ROOT, "reports", "published", "phase3_evidence", "review_response")
PACKET = os.path.join(OUT, "mechanism_packet")


def read_record(cell, seed):
    with gzip.open(runner.seed_path(RUN_ROOT, cell, seed), "rt", encoding="utf-8") as handle:
        return json.load(handle)


def replay(cell, seed, stored):
    params = runner.cell_params(cell)
    generated = generate_reports(params, seed, cell["schedule"])
    log = run_journal(generated["reports"], params, cell["method"], {"audit_exact": False, "keep_weights": False})
    if generated["report_hash"] != stored["provenance"]["report_hash"]:
        raise ValueError("report hash differs for " + cell["cell_id"] + " seed " + str(seed))
    rebuilt = records.build_record(cell, params, seed, generated, log, stored["provenance"])
    if json.dumps(json.loads(json.dumps(rebuilt)), sort_keys=True) != json.dumps(stored, sort_keys=True):
        raise ValueError("replay differs from the stored record for " + cell["cell_id"] + " seed " + str(seed))
    return {"params": params, "generated": generated, "log": log}


def membership(log, designated, t):
    members = log["mis_members"][t]
    attackers = 0
    for node in members:
        if node in designated:
            attackers = attackers + 1
    return {"size": len(members), "attackers": attackers}


def audit_run(cell, seed, stored):
    played = replay(cell, seed, stored)
    log = played["log"]
    honest = played["generated"]["honest"]
    designated = played["generated"]["designated"]
    T = played["params"]["T"]
    first = played["params"]["first_malicious_round"]
    flag_rounds = []
    full_flag_rounds = 0
    flag_rounds_attacker_only_set = 0
    flag_rounds_mixed_set = 0
    flag_rounds_no_attacker = 0
    only_rounds = 0
    only_rounds_all_flagged = 0
    mixed_rounds = 0
    mixed_rounds_with_flag = 0
    for t in range(first, T):
        seen = membership(log, designated, t)
        count = int(np.sum(log["flagged"][t, honest]))
        only = seen["attackers"] > 0 and seen["attackers"] == seen["size"]
        mixed = seen["attackers"] > 0 and seen["attackers"] < seen["size"]
        if only:
            only_rounds = only_rounds + 1
            if count == len(honest):
                only_rounds_all_flagged = only_rounds_all_flagged + 1
        if mixed:
            mixed_rounds = mixed_rounds + 1
            if count > 0:
                mixed_rounds_with_flag = mixed_rounds_with_flag + 1
        if count > 0:
            flag_rounds.append(t)
            if count == len(honest):
                full_flag_rounds = full_flag_rounds + 1
            if only:
                flag_rounds_attacker_only_set = flag_rounds_attacker_only_set + 1
            elif mixed:
                flag_rounds_mixed_set = flag_rounds_mixed_set + 1
            else:
                flag_rounds_no_attacker = flag_rounds_no_attacker + 1
    row = {}
    row["cell_id"] = cell["cell_id"]
    row["seed"] = seed
    row["beta_mode"] = cell["beta_mode"]
    row["gamma_mode"] = cell["gamma_mode"]
    row["gamma"] = cell["schedule"]["gamma"]
    row["event_start"] = cell["schedule"]["start"]
    row["identity_policy"] = cell["overrides"].get("identity_policy", "highest")
    row["theta_multiplier"] = cell["overrides"].get("theta_multiplier", 3.0)
    row["honest_flag_rounds"] = len(flag_rounds)
    row["first_flag_round"] = None
    row["attackers_in_set_at_first_flag"] = None
    row["set_size_at_first_flag"] = None
    row["honest_flagged_at_first_flag"] = None
    row["honest_denominator"] = len(honest)
    row["consensus_error_at_first_flag"] = None
    if len(flag_rounds) > 0:
        t = flag_rounds[0]
        seen = membership(log, designated, t)
        row["first_flag_round"] = t
        row["attackers_in_set_at_first_flag"] = seen["attackers"]
        row["set_size_at_first_flag"] = seen["size"]
        row["honest_flagged_at_first_flag"] = int(np.sum(log["flagged"][t, honest]))
        row["consensus_error_at_first_flag"] = float(log["consensus"][t] - played["generated"]["truth"][t])
    row["flag_rounds_all_honest"] = full_flag_rounds
    row["flag_rounds_set_only_attackers"] = flag_rounds_attacker_only_set
    row["flag_rounds_set_mixed"] = flag_rounds_mixed_set
    row["flag_rounds_set_no_attackers"] = flag_rounds_no_attacker
    row["rounds_set_only_attackers"] = only_rounds
    row["rounds_set_only_attackers_all_flagged"] = only_rounds_all_flagged
    row["rounds_set_mixed"] = mixed_rounds
    row["rounds_set_mixed_with_honest_flag"] = mixed_rounds_with_flag
    return row


def write_rows(name, rows):
    columns = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    with gzip.GzipFile(os.path.join(OUT, name), "wb", mtime=0) as raw:
        text = csv_text(columns, rows)
        raw.write(text.encode("utf-8"))


def csv_text(columns, rows):
    lines = [",".join(columns)]
    for row in rows:
        cells = []
        for column in columns:
            value = row.get(column)
            if value is None:
                cells.append("")
            else:
                cells.append(str(value))
        lines.append(",".join(cells))
    return "\n".join(lines) + "\n"


def write_packet(label, cell, seed):
    stored = read_record(cell, seed)
    played = replay(cell, seed, stored)
    log = played["log"]
    rounds = []
    for t in range(96, 140):
        entry = {}
        entry["round"] = t
        entry["truth"] = float(played["generated"]["truth"][t])
        entry["reports"] = played["generated"]["reports"][t].tolist()
        entry["sigma"] = float(log["sigma"][t])
        entry["alpha"] = float(log["alpha"][t])
        entry["density"] = float(log["density"][t])
        entry["consensus_set_members"] = [int(node) for node in log["mis_members"][t]]
        entry["greedy_order"] = [int(node) for node in log["mis_order"][t]]
        entry["consensus"] = float(log["consensus"][t])
        entry["trust"] = log["trust"][t].tolist()
        entry["flagged_nodes"] = np.flatnonzero(log["flagged"][t]).tolist()
        entry["stake"] = log["stake"][t].tolist()
        rounds.append(entry)
    payload = {"label": label, "cell_id": cell["cell_id"], "seed": seed, "designated_attackers": [int(node) for node in played["generated"]["designated"]], "honest_nodes": [int(node) for node in played["generated"]["honest"]], "theta": played["params"]["theta"], "report_hash": played["generated"]["report_hash"], "status": "POST-HOC EXPLANATORY AUDIT, replay of a registered seed with frozen code; generated by the reproduction code, not independent verification", "rounds": rounds}
    folder = os.path.join(PACKET, label)
    os.makedirs(folder, exist_ok=True)
    with gzip.GzipFile(os.path.join(folder, "replayed_rounds_96_139.json.gz"), "wb", mtime=0) as raw:
        raw.write(json.dumps(payload, sort_keys=True).encode("utf-8"))
    shutil.copy2(runner.seed_path(RUN_ROOT, cell, seed), os.path.join(folder, "original_raw_record_seed_" + str(seed).zfill(6) + ".json.gz"))
    shutil.copy2(os.path.join(RUN_ROOT, "raw_trials", "E2", cell["cell_id"], "cell.json"), os.path.join(folder, "cell.json"))


def primary_cell(beta_mode, gamma):
    for cell in runner.select_cells("E2", "PRIMARY-BY-PROVENANCE", None):
        if cell["method"] == "aewma" and cell["beta_mode"] == beta_mode and cell["gamma_mode"] == "std" and cell["schedule"]["gamma"] == gamma:
            return cell
    raise ValueError("no primary cell")


def first_seed(cell, flagged, present):
    for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
        record = read_record(cell, seed)
        is_flagged = record["fpr"]["event"]["ever_count"] > 0
        is_present = record["graph"]["attacker_in_mis_rounds_post_switch"] > 0
        if is_flagged == flagged and is_present == present:
            return seed
    return None


def main():
    os.makedirs(PACKET, exist_ok=True)
    flagged_rows = []
    present_rows = []
    runs_checked = 0
    for cell in runner.select_cells("E2", None, None):
        if cell["method"] != "aewma" or cell["overrides"].get("attacker_state", "active") != "active":
            continue
        for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
            stored = read_record(cell, seed)
            runs_checked = runs_checked + 1
            flagged = stored["fpr"][cell["primary_window"]]["ever_count"] > 0
            present = stored["graph"]["attacker_in_mis_rounds_post_switch"] > 0
            if not flagged and not present:
                continue
            row = audit_run(cell, seed, stored)
            if flagged:
                flagged_rows.append(row)
            else:
                present_rows.append(row)
    write_rows("capture_audit_flagged_runs.csv.gz", flagged_rows)
    write_rows("capture_audit_present_not_flagged_runs.csv.gz", present_rows)
    lines = []
    lines.append("POST-HOC EXPLANATORY AUDIT. Round-by-round replay of registered seeds with frozen code and parameters; each replay is required to equal its stored record exactly. Generated by the reproduction code; not independent verification.")
    lines.append("AEWMA E2 active-attacker runs inspected: " + str(runs_checked))
    lines.append("Runs with an honest flag in the primary window: " + str(len(flagged_rows)))
    lines.append("Runs with an attacker in the consensus set after the switch and no honest flag in the primary window: " + str(len(present_rows)))
    counters = collections.OrderedDict()
    counters["first flag: consensus set is only attackers"] = 0
    counters["first flag: all honest nodes flagged in that round"] = 0
    counters["first flag: consensus error within 0.5 of delta (+3)"] = 0
    counters["every honest-flag round has an attackers-only set"] = 0
    counters["some honest-flag round has a mixed set"] = 0
    counters["some honest-flag round has no attacker in the set"] = 0
    counters["some attackers-only round fails to flag all honest nodes"] = 0
    sizes = collections.Counter()
    flag_round_counts = collections.Counter()
    for row in flagged_rows:
        if row["attackers_in_set_at_first_flag"] == row["set_size_at_first_flag"]:
            counters["first flag: consensus set is only attackers"] = counters["first flag: consensus set is only attackers"] + 1
        if row["honest_flagged_at_first_flag"] == row["honest_denominator"]:
            counters["first flag: all honest nodes flagged in that round"] = counters["first flag: all honest nodes flagged in that round"] + 1
        if abs(row["consensus_error_at_first_flag"] - 3.0) < 0.5:
            counters["first flag: consensus error within 0.5 of delta (+3)"] = counters["first flag: consensus error within 0.5 of delta (+3)"] + 1
        if row["flag_rounds_set_only_attackers"] == row["honest_flag_rounds"]:
            counters["every honest-flag round has an attackers-only set"] = counters["every honest-flag round has an attackers-only set"] + 1
        if row["flag_rounds_set_mixed"] > 0:
            counters["some honest-flag round has a mixed set"] = counters["some honest-flag round has a mixed set"] + 1
        if row["flag_rounds_set_no_attackers"] > 0:
            counters["some honest-flag round has no attacker in the set"] = counters["some honest-flag round has no attacker in the set"] + 1
        if row["rounds_set_only_attackers_all_flagged"] < row["rounds_set_only_attackers"]:
            counters["some attackers-only round fails to flag all honest nodes"] = counters["some attackers-only round fails to flag all honest nodes"] + 1
        sizes[row["set_size_at_first_flag"]] = sizes[row["set_size_at_first_flag"]] + 1
        flag_round_counts[row["honest_flag_rounds"]] = flag_round_counts[row["honest_flag_rounds"]] + 1
    lines.append("Flagged runs:")
    for key in counters:
        lines.append("  " + key + ": " + str(counters[key]) + " of " + str(len(flagged_rows)))
    lines.append("  consensus-set size at first flag: " + str(sorted(sizes.items())))
    lines.append("  honest-flag rounds per run: " + str(sorted(flag_round_counts.items())))
    only = 0
    mixed = 0
    mixed_flag = 0
    for row in present_rows:
        if row["rounds_set_only_attackers"] > 0:
            only = only + 1
        if row["rounds_set_mixed"] > 0:
            mixed = mixed + 1
        mixed_flag = mixed_flag + row["rounds_set_mixed_with_honest_flag"]
    lines.append("Attacker present, no honest flag in the primary window:")
    lines.append("  runs with an attackers-only round after the switch: " + str(only) + " of " + str(len(present_rows)))
    lines.append("  runs with a mixed-set round after the switch: " + str(mixed) + " of " + str(len(present_rows)))
    lines.append("  mixed-set rounds with an honest flag: " + str(mixed_flag))
    text = "\n".join(lines) + "\n"
    with open(os.path.join(OUT, "capture_audit_summary.txt"), "w") as handle:
        handle.write(text)
    print(text)
    write_packet("raw_beta_sd5_seed9_flagged", primary_cell("raw", 5), 9)
    write_packet("normalized_beta_sd5_seed0_flagged", primary_cell("normalized", 5), 0)
    raw_cell = primary_cell("raw", 5)
    write_packet("raw_beta_sd5_control_unflagged", raw_cell, first_seed(raw_cell, False, False))
    normalized_cell = primary_cell("normalized", 5)
    write_packet("normalized_beta_sd5_control_unflagged", normalized_cell, first_seed(normalized_cell, False, False))
    write_packet("normalized_beta_sd5_control_present_not_flagged", normalized_cell, first_seed(normalized_cell, False, True))


if __name__ == "__main__":
    main()
