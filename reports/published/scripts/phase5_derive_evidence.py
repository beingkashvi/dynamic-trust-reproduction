import csv
import gzip
import json
import math
import os
import platform
import subprocess
import sys
import time
import tracemalloc

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

import phase3_capture_audit
import phase3_review_crosscheck as tools
from dtd import core, journal_engine
from dtd.journal_reports import generate_reports
from experiments.published import runner

RUN_ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2_phase5")
PHASE3_ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2")
PHASE4_ROOT = os.path.join(runner.RESULTS_ROOT, "journal_R2_phase4")
OUT = os.path.join(ROOT, "reports", "published", "phase5_evidence", "derived")
FOLDER = "analysis_A1__ba3f93a4a343"


def read_seed(cell, seed, root):
    with gzip.open(runner.seed_path(root, cell, seed), "rt", encoding="utf-8") as handle:
        return json.load(handle)


def seeds_of(cell):
    return range(cell["seed_start"], cell["seed_start"] + cell["trials"])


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


def write_gz(name, rows):
    columns = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    with gzip.GzipFile(os.path.join(OUT, name), "wb", mtime=0) as raw:
        raw.write(phase3_capture_audit.csv_text(columns, rows).encode("utf-8"))


def identity(cell):
    row = {}
    row["cell_id"] = cell["cell_id"]
    row["run_label"] = ";".join(cell["labels"])
    row["method"] = cell["method"]
    row["beta_mode"] = "not_applicable"
    if cell["beta_applicable"]:
        row["beta_mode"] = cell["beta_mode"]
    row["N"] = cell["overrides"].get("N", 20)
    row["n_attackers"] = cell["overrides"].get("n_attackers", 3)
    row["attacker_state"] = cell["overrides"].get("attacker_state", "active")
    row["identity_policy"] = cell["overrides"].get("identity_policy", "highest")
    row["gamma_mode"] = "not_applicable"
    row["gamma"] = None
    if cell["schedule"] is not None:
        row["gamma_mode"] = cell["gamma_mode"]
        row["gamma"] = cell["schedule"]["gamma"]
    return row


def run_level():
    rows = []
    flagged_rows = []
    present_rows = []
    phase3_capture_audit.RUN_ROOT = RUN_ROOT
    for experiment in ["E5", "E6"]:
        for cell in runner.select_cells(experiment, None, None):
            window = cell["primary_window"]
            none_flagged = 0
            all_flagged = 0
            partly = 0
            present = 0
            present_no_flag = 0
            node0_attacker_flagged = 0
            node0_attacker_not_flagged = 0
            node0_honest_flagged = 0
            node0_honest_not_flagged = 0
            first_flags = []
            denominator = 0
            for seed in seeds_of(cell):
                record = read_seed(cell, seed, RUN_ROOT)
                block = record["fpr"][window]
                denominator = block["denominator"]
                count = block["ever_count"]
                node0 = record["graph"]["node0_designated"]
                here = record["graph"]["attacker_in_mis_rounds_post_switch"] is not None and record["graph"]["attacker_in_mis_rounds_post_switch"] > 0
                if count == 0:
                    none_flagged = none_flagged + 1
                elif count == denominator:
                    all_flagged = all_flagged + 1
                else:
                    partly = partly + 1
                if here:
                    present = present + 1
                if here and count == 0:
                    present_no_flag = present_no_flag + 1
                if node0 and count > 0:
                    node0_attacker_flagged = node0_attacker_flagged + 1
                if node0 and count == 0:
                    node0_attacker_not_flagged = node0_attacker_not_flagged + 1
                if not node0 and count > 0:
                    node0_honest_flagged = node0_honest_flagged + 1
                if not node0 and count == 0:
                    node0_honest_not_flagged = node0_honest_not_flagged + 1
                if count > 0:
                    start = record["scoring_windows"][window][0]
                    series = record["trace"]["honest_flagged_count"]
                    for t in range(start, len(series)):
                        if series[t] > 0:
                            first_flags.append(t)
                            break
                if experiment == "E5" and cell["method"] == "aewma" and cell["schedule"] is not None and cell["overrides"].get("attacker_state") == "active" and (count > 0 or here):
                    audited = phase3_capture_audit.audit_run(cell, seed, record)
                    audited["N"] = cell["overrides"]["N"]
                    audited["n_attackers"] = cell["overrides"]["n_attackers"]
                    if count > 0:
                        flagged_rows.append(audited)
                    else:
                        present_rows.append(audited)
            row = identity(cell)
            row["honest_denominator"] = denominator
            row["runs_total"] = cell["trials"]
            row["runs_none_flagged"] = none_flagged
            row["runs_all_flagged"] = all_flagged
            row["runs_partly_flagged"] = partly
            row["runs_attacker_in_set_after_switch"] = present
            row["runs_attacker_in_set_no_flag"] = present_no_flag
            row["node0_attacker_runs_flagged"] = node0_attacker_flagged
            row["node0_attacker_runs_not_flagged"] = node0_attacker_not_flagged
            row["node0_honest_runs_flagged"] = node0_honest_flagged
            row["node0_honest_runs_not_flagged"] = node0_honest_not_flagged
            affected = all_flagged + partly
            exact = tools.clopper_pearson(affected, cell["trials"])
            row["posthoc_exact_affected_run_low_pct"] = exact[0]
            row["posthoc_exact_affected_run_high_pct"] = exact[1]
            row["first_honest_flag_min"] = None
            row["first_honest_flag_median"] = None
            row["first_honest_flag_max"] = None
            if len(first_flags) > 0:
                row["first_honest_flag_min"] = min(first_flags)
                row["first_honest_flag_median"] = float(np.median(first_flags))
                row["first_honest_flag_max"] = max(first_flags)
            rows.append(row)
    write_csv("run_level_flagging_by_cell.csv", rows)
    write_gz("E5_capture_audit_flagged_runs.csv.gz", flagged_rows)
    write_gz("E5_capture_audit_present_not_flagged_runs.csv.gz", present_rows)
    every = 0
    first_all = 0
    near = 0
    mixed = 0
    none_in_set = 0
    only_no_flag = 0
    for row in flagged_rows:
        if row["flag_rounds_set_only_attackers"] == row["honest_flag_rounds"]:
            every = every + 1
        if row["honest_flagged_at_first_flag"] == row["honest_denominator"]:
            first_all = first_all + 1
        if abs(row["consensus_error_at_first_flag"] - 3.0) < 0.5:
            near = near + 1
        if row["flag_rounds_set_mixed"] > 0:
            mixed = mixed + 1
        if row["flag_rounds_set_no_attackers"] > 0:
            none_in_set = none_in_set + 1
        if row["rounds_set_only_attackers"] > row["honest_flag_rounds"]:
            only_no_flag = only_no_flag + 1
    present_only = 0
    mixed_flags = 0
    for row in present_rows:
        if row["rounds_set_only_attackers"] > 0:
            present_only = present_only + 1
        mixed_flags = mixed_flags + row["rounds_set_mixed_with_honest_flag"]
    lines = []
    lines.append("PROJECT-GENERATED / NOT INDEPENDENTLY REPLAYED. Round-by-round replay of registered E5 seeds with frozen code and parameters; each replay must equal its stored record.")
    lines.append("Runs with an honest flag in the primary window: " + str(len(flagged_rows)))
    lines.append("  every honest-flag round has an attackers-only set: " + str(every))
    lines.append("  all honest nodes flagged in the first flag round: " + str(first_all))
    lines.append("  consensus error at first flag within 0.5 of +3: " + str(near))
    lines.append("  some honest-flag round has a mixed set: " + str(mixed))
    lines.append("  some honest-flag round has no attacker in the set: " + str(none_in_set))
    lines.append("  some attackers-only round has no honest flag: " + str(only_no_flag))
    lines.append("Runs with an attacker in the set after the switch and no honest flag: " + str(len(present_rows)))
    lines.append("  with an attackers-only round: " + str(present_only))
    lines.append("  mixed-set rounds with an honest flag: " + str(mixed_flags))
    text = "\n".join(lines) + "\n"
    with open(os.path.join(OUT, "E5_capture_audit_summary.txt"), "w") as handle:
        handle.write(text)
    print(text)


def same_cell(first, second):
    keys = ["method", "beta_mode"]
    for key in keys:
        if first.get(key) != second.get(key):
            return False
    return True


def compare_seeds(cell, other, root):
    agree = 0
    differ = 0
    for seed in seeds_of(cell):
        first = read_seed(cell, seed, RUN_ROOT)
        second = read_seed(other, seed, root)
        same = first["provenance"]["report_hash"] == second["provenance"]["report_hash"]
        same = same and first["fpr"] == second["fpr"] and first["detection"] == second["detection"]
        if same:
            agree = agree + 1
        else:
            differ = differ + 1
    return {"agree": agree, "differ": differ}


def cross_phase():
    rows = []
    e1 = runner.select_cells("E1", "PRIMARY-BY-PROVENANCE", None)
    e2 = runner.select_cells("E2", "PRIMARY-BY-PROVENANCE", None)
    for cell in runner.select_cells("E6", "PRIMARY-BY-PROVENANCE", None):
        if cell["overrides"]["n_attackers"] != 3:
            continue
        for other in e1:
            if same_cell(cell, other):
                seen = compare_seeds(cell, other, PHASE3_ROOT)
                rows.append({"phase5_cell": cell["cell_id"], "partner": other["cell_id"], "partner_phase": "E1", "method": cell["method"], "seeds_equal": seen["agree"], "seeds_different": seen["differ"]})
    for cell in runner.select_cells("E5", "PRIMARY-BY-PROVENANCE", None):
        if cell["overrides"]["N"] != 20:
            continue
        if cell["schedule"] is None:
            for other in e1:
                if same_cell(cell, other):
                    seen = compare_seeds(cell, other, PHASE3_ROOT)
                    rows.append({"phase5_cell": cell["cell_id"], "partner": other["cell_id"], "partner_phase": "E1", "method": cell["method"], "seeds_equal": seen["agree"], "seeds_different": seen["differ"]})
        elif cell["overrides"].get("attacker_state") == "active":
            for other in e2:
                if same_cell(cell, other) and other["schedule"] == cell["schedule"] and other["gamma_mode"] == cell["gamma_mode"]:
                    seen = compare_seeds(cell, other, PHASE3_ROOT)
                    rows.append({"phase5_cell": cell["cell_id"], "partner": other["cell_id"], "partner_phase": "E2", "method": cell["method"], "seeds_equal": seen["agree"], "seeds_different": seen["differ"]})
    write_csv("cross_phase_seed_agreement.csv", rows)
    different = 0
    for row in rows:
        different = different + row["seeds_different"]
    print("cross-phase pairs", len(rows), "different seeds", different)


COMPONENTS = {}


def timed(name, function):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = function(*args, **kwargs)
        COMPONENTS[name] = COMPONENTS.get(name, 0.0) + time.perf_counter() - start
        return result
    return wrapper


def profile_cells():
    wanted = []
    for cell in runner.select_cells("E5", None, None):
        if cell["schedule"] is not None or cell["method"] == "aewma" and cell["beta_mode"] != "raw":
            continue
        if "SENSITIVITY" in cell["labels"]:
            continue
        wanted.append(cell)
    return wanted


def timing_profile():
    originals = []
    patches = [[core, "update_aewma_weights", "edge weight update"], [core, "update_static_sums", "edge weight update"], [core, "build_conflict_matrix", "graph thresholding"], [journal_engine, "select_consensus", "greedy MIS"], [core, "trust_averages", "trust averages"], [journal_engine, "apply_slashing", "slashing"], [core, "consensus_value", "consensus value"]]
    for patch in patches:
        originals.append([patch[0], patch[1], getattr(patch[0], patch[1])])
        setattr(patch[0], patch[1], timed(patch[2], getattr(patch[0], patch[1])))
    rows = []
    seeds = [0, 1, 2, 3, 4]
    for cell in profile_cells():
        params = runner.cell_params(cell)
        inputs = []
        for seed in seeds:
            inputs.append(generate_reports(params, seed, cell["schedule"])["reports"])
        for reports in inputs:
            journal_engine.run_journal(reports, params, cell["method"], {"audit_exact": False, "keep_weights": False})
        COMPONENTS.clear()
        start = time.perf_counter()
        for repeat in range(3):
            for reports in inputs:
                journal_engine.run_journal(reports, params, cell["method"], {"audit_exact": False, "keep_weights": False})
        total = time.perf_counter() - start
        runs = 3 * len(inputs)
        rounds = runs * params["T"]
        row = {}
        row["N"] = params["N"]
        row["method"] = cell["method"]
        row["pairwise_updates_per_round"] = params["N"] * (params["N"] - 1) // 2
        row["seconds_per_run"] = total / runs
        row["microseconds_per_round"] = 1e6 * total / rounds
        counted = 0.0
        for name in ["edge weight update", "graph thresholding", "greedy MIS", "trust averages", "slashing", "consensus value"]:
            value = COMPONENTS.get(name, 0.0)
            counted = counted + value
            row["microseconds_per_round__" + name.replace(" ", "_")] = 1e6 * value / rounds
        row["microseconds_per_round__other"] = 1e6 * (total - counted) / rounds
        tracemalloc.start()
        journal_engine.run_journal(inputs[0], params, cell["method"], {"audit_exact": False, "keep_weights": False})
        row["peak_traced_mib_one_run"] = tracemalloc.get_traced_memory()[1] / (1024.0 * 1024.0)
        tracemalloc.stop()
        rows.append(row)
    for original in originals:
        setattr(original[0], original[1], original[2])
    write_csv("timing_profile_by_N.csv", rows)
    fits = []
    for method in ["aewma", "static"]:
        columns = ["seconds_per_run", "microseconds_per_round__edge_weight_update", "microseconds_per_round__graph_thresholding", "microseconds_per_round__greedy_MIS", "microseconds_per_round__trust_averages", "microseconds_per_round__slashing", "microseconds_per_round__consensus_value", "microseconds_per_round__other"]
        for column in columns:
            xs = []
            ys = []
            for row in rows:
                if row["method"] == method and row[column] > 0.0:
                    xs.append(math.log(row["N"]))
                    ys.append(math.log(row[column]))
            fits.append({"method": method, "quantity": column, "points": len(xs), "log_log_slope_on_N": float(np.polyfit(xs, ys, 1)[0])})
    write_csv("timing_loglog_slopes.csv", fits)
    info = {}
    info["python"] = platform.python_version()
    info["numpy"] = np.__version__
    info["platform"] = platform.platform()
    info["cpu"] = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
    info["memory_bytes"] = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout.strip()
    info["method"] = "Post-hoc profile, not an official table. 5 registered seeds, E5 TtD design, 3 timed passes after one warm-up pass, single process. Timing wrappers add small overhead. Results are not stored or compared."
    with open(os.path.join(OUT, "timing_environment.json"), "w") as handle:
        json.dump(info, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print(info["cpu"], info["memory_bytes"])


def bounded():
    rows = []
    for experiment in ["E5", "E6"]:
        cells = tools.read_csv(os.path.join(RUN_ROOT, "official", experiment, FOLDER, experiment + "_cells.csv"))
        for row in cells:
            prefix = "fpr_" + row["primary_window"] + "_ever_pct"
            low = float(row[prefix + "_ci_low"])
            high = float(row[prefix + "_ci_high"])
            if low >= 0.0 and high <= 100.0:
                continue
            rows.append({"experiment": experiment, "cell_id": row["cell_id"], "fpr_ever_mean_pct": row[prefix + "_mean"], "frozen_t_ci_low": low, "frozen_t_ci_high": high})
    write_csv("fpr_t_intervals_outside_0_100.csv", rows)
    print("cells with a t-interval outside 0-100:", len(rows))


def main():
    os.makedirs(OUT, exist_ok=True)
    bounded()
    cross_phase()
    run_level()
    timing_profile()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
