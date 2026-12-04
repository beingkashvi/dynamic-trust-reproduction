import argparse
import csv
import io
import json
import os
import platform
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import numpy as np

from dtd.journal_metrics import first_recovery, restricted_mean_ttd, summary_stats
from experiments.published import comparisons, runner, validate_results
from experiments.published.comparisons import paired_comparison, value_at
from experiments.published.validate_results import ResultIntegrityError

INCOMPLETE_LABEL = "INCOMPLETE \u2014 NOT A REPRODUCTION RESULT"
OFFICIAL_LABEL = "OFFICIAL \u2014 VALIDATED COMPLETE"
UNVALIDATED_LABEL = "UNVALIDATED \u2014 NOT AN OFFICIAL RESULT"
PRIMARY_ROLE = "PRIMARY"
SENSITIVITY_ROLE = "SCORING-WINDOW-SENSITIVITY"
WINDOW_FIELDS = ["ever_pct", "end_pct", "node_round_pct", "fresh_pct", "conditional_pct", "honest_stake_lost_window_pct", "honest_stake_lost_cumulative_pct"]
WINDOW_TOTALS = ["ever_count", "end_count", "node_round_count", "node_round_total", "preexisting_count", "fresh_count", "conditional_denominator", "denominator", "slashed_nodes_in_window"]
ANALYSIS_SENTINEL_NOTE = "baseline_graph_degenerate is a conservative sentinel (any complete graph or singleton consensus set before the first perturbation), not proof of unsound consensus"
SOURCE_HASH_NOTE = "EXPERIMENT_REGISTRY.json keeps journal_source_hash 76b3a002a428a960... from freeze F2; the authorized raw source hash from freeze F2b is 563027245b710312... (one approval-gate fix in runner.py, decision J2-14); the difference is not data corruption"

DEGENERACY_COLUMNS = [
    "experiment", "cell_id", "run_label", "method", "beta_mode", "gamma_mode", "attacker_state", "identity_policy",
    "theta_policy", "theta_multiplier", "event_start", "event_end", "gamma", "trials_found",
    "baseline_graph_degenerate_runs", "baseline_graph_degenerate_defined_runs", "frac_rounds_complete_graph_mean",
    "frac_rounds_singleton_mis_mean", "singleton_ids_runs", "node0_designated_runs", "singleton_attacker_rounds_mean",
    "attacker_in_mis_rounds_post_switch_mean", "baseline_honest_ever_flagged_total", "total_preflag_any_count",
    "total_preflag_last_count",
]


def load_cell_records(run_root, cell):
    found = []
    missing = []
    for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
        path = runner.seed_path(run_root, cell, seed)
        if os.path.exists(path):
            found.append(runner.read_json(path))
        else:
            missing.append(seed)
    return {"records": found, "missing_seeds": missing}


def values_at(records, path):
    values = []
    for record in records:
        values.append(value_at(record, path))
    return values


def add_stats(row, prefix, values):
    stats = summary_stats(values)
    row[prefix + "_n"] = stats["n"]
    row[prefix + "_n_undefined"] = stats["n_undefined"]
    row[prefix + "_mean"] = stats["mean"]
    row[prefix + "_sd"] = stats["sd"]
    row[prefix + "_ci_low"] = stats["ci_low"]
    row[prefix + "_ci_high"] = stats["ci_high"]


def total_of(records, path):
    total = 0
    for value in values_at(records, path):
        if value is not None:
            total = total + value
    return total


def count_true(records, path):
    count = 0
    defined = 0
    for value in values_at(records, path):
        if value is not None:
            defined = defined + 1
            if value:
                count = count + 1
    return {"count": count, "defined": defined}


def identity_columns(cell, records):
    row = {}
    row["experiment"] = cell["experiment"]
    row["cell_id"] = cell["cell_id"]
    row["run_label"] = ";".join(cell["labels"])
    row["method"] = cell["method"]
    row["profile"] = cell["profile"]
    row["beta_mode"] = "not_applicable"
    if cell["beta_applicable"]:
        row["beta_mode"] = cell["beta_mode"]
    row["gamma_mode"] = "not_applicable"
    if cell["gamma_applicable"]:
        row["gamma_mode"] = cell["gamma_mode"]
    overrides = cell["overrides"]
    row["attacker_state"] = overrides.get("attacker_state", "active")
    row["N"] = overrides.get("N", 20)
    row["n_attackers"] = overrides.get("n_attackers", 3)
    row["theta_policy"] = overrides.get("theta_policy", "shared")
    row["theta_multiplier"] = overrides.get("theta_multiplier", 3.0)
    row["identity_policy"] = overrides.get("identity_policy", "highest")
    row["first_malicious_round"] = overrides.get("first_malicious_round", 100)
    row["attack_noise"] = overrides.get("attack_noise", "none")
    row["calibration_source"] = overrides.get("calibration_source", "independent")
    row["trust_average"] = overrides.get("trust_average", "literal")
    row["beta_value"] = overrides.get("beta_value", 1.0)
    row["mis_solver"] = "greedy"
    row["audit_exact"] = cell["audit_exact"]
    row["event_start"] = None
    row["event_end"] = None
    row["gamma"] = None
    if cell["schedule"] is not None:
        row["event_start"] = cell["schedule"]["start"]
        row["event_end"] = cell["schedule"]["end"]
        row["gamma"] = cell["schedule"]["gamma"]
    row["primary_window"] = cell["primary_window"]
    row["fpr_window_start"] = None
    row["fpr_window_end"] = None
    if len(records) > 0:
        bounds = records[0]["scoring_windows"][cell["primary_window"]]
        row["fpr_window_start"] = bounds[0]
        row["fpr_window_end"] = bounds[1]
        key = records[0]["provenance"]["key"]
        row["config_hash"] = key["config_hash"]
        row["source_hash"] = key["source_hash"]
        row["pdf_sha256"] = key["pdf_sha256"]
        row["registry_version"] = key["registry_version"]
    return row


def graph_columns(row, records):
    degenerate = count_true(records, ["graph", "baseline_graph_degenerate"])
    row["baseline_graph_degenerate_runs"] = degenerate["count"]
    row["baseline_graph_degenerate_defined_runs"] = degenerate["defined"]
    add_stats(row, "frac_rounds_complete_graph", values_at(records, ["graph", "frac_complete"]))
    add_stats(row, "frac_rounds_singleton_mis", values_at(records, ["graph", "frac_singleton"]))
    add_stats(row, "attacker_in_mis_rounds_post_switch", values_at(records, ["graph", "attacker_in_mis_rounds_post_switch"]))
    add_stats(row, "singleton_attacker_rounds", values_at(records, ["graph", "singleton_attacker_rounds"]))
    identities = {}
    for value in values_at(records, ["graph", "singleton_ids"]):
        if value is None:
            continue
        for node in value:
            key = str(node)
            identities[key] = identities.get(key, 0) + 1
    parts = []
    for key in sorted(identities, key=int):
        parts.append(key + ":" + str(identities[key]))
    row["singleton_ids_runs"] = ";".join(parts)
    node0 = count_true(records, ["graph", "node0_designated"])
    row["node0_designated_runs"] = node0["count"]


def detection_columns(row, records):
    if len(records) == 0 or records[0]["detection"] is None:
        return
    add_stats(row, "fresh_ttd_run_mean", values_at(records, ["detection", "run_ttd_mean"]))
    statuses = {}
    for value in values_at(records, ["detection", "run_ttd_status"]):
        statuses[value] = statuses.get(value, 0) + 1
    for status in ["complete", "partial_censored", "none_eligible", "no_attackers"]:
        row["runs_status_" + status] = statuses.get(status, 0)
    for name in ["attackers_total", "preflag_any_count", "preflag_last_count", "eligible_count", "detected_fresh_count", "censored_count", "detected_any_post_count"]:
        row["total_" + name] = total_of(records, ["detection", name])
    row["coverage_all_pooled_pct"] = None
    if row["total_attackers_total"] > 0:
        row["coverage_all_pooled_pct"] = 100.0 * row["total_detected_any_post_count"] / row["total_attackers_total"]
    pooled = []
    for value in values_at(records, ["detection", "fresh_ttd_values"]):
        for item in value:
            pooled.append(item)
    add_stats(row, "fresh_ttd_per_attacker", pooled)
    horizon = records[0]["detection"]["at_risk_rounds"]
    row["fresh_ttd_km_restricted_mean"] = restricted_mean_ttd(pooled, row["total_censored_count"], horizon)
    row["fresh_ttd_km_horizon"] = horizon
    strict = comparisons.arm_summary(records, True)
    row["never_preflagged_eligible"] = strict["eligible"]
    row["never_preflagged_detected"] = strict["detected_fresh"]
    row["never_preflagged_censored"] = strict["censored"]
    row["never_preflagged_runs_complete"] = strict["runs_complete"]
    row["never_preflagged_runs_none_eligible"] = strict["runs_none_eligible"]
    row["never_preflagged_restricted_mean_ttd"] = strict["restricted_mean_ttd"]


def fpr_columns(row, records, window_names):
    for name in window_names:
        prefix = "fpr_" + name
        for field in WINDOW_FIELDS:
            add_stats(row, prefix + "_" + field, values_at(records, ["fpr", name, field]))
        for field in WINDOW_TOTALS:
            row[prefix + "_total_" + field] = total_of(records, ["fpr", name, field])


def parameter_columns(row, records):
    if len(records) == 0:
        return
    row["alpha_role"] = records[0]["parameters"]["alpha_role"]
    add_stats(row, "alpha_primary_window_mean__" + row["alpha_role"], values_at(records, ["parameters", "alpha_primary_window", "mean"]))
    add_stats(row, "alpha_at_first_malicious_round__" + row["alpha_role"], values_at(records, ["parameters", "alpha_at_first_malicious_round"]))
    add_stats(row, "sigma_primary_window_mean", values_at(records, ["parameters", "sigma_primary_window", "mean"]))
    row["sigma_normal_first_run0"] = records[0]["parameters"]["sigma_normal_first"]
    row["beta_effective_first_run0"] = records[0]["parameters"]["beta_effective_first"]
    row["beta_star_first_run0"] = records[0]["parameters"]["beta_star_first"]
    row["theta_first_run0"] = records[0]["parameters"]["theta_first"]


def baseline_columns(row, records):
    add_stats(row, "baseline_honest_ever_flagged_pct", values_at(records, ["baseline_flags", "ever_pct"]))
    row["baseline_honest_ever_flagged_total"] = total_of(records, ["baseline_flags", "ever_count"])
    add_stats(row, "honest_stake_lost_at_horizon_pct", values_at(records, ["stake", "honest_stake_lost_at_horizon_pct"]))
    add_stats(row, "attacker_stake_lost_at_horizon_pct", values_at(records, ["stake", "attacker_stake_lost_at_horizon_pct"]))


def recovery_columns(row, records, cell):
    if cell["recovery"] is None:
        return
    add_stats(row, "run_recovery", values_at(records, ["recovery", "run_recovery"]))
    add_stats(row, "run_recovery_sustained3", values_at(records, ["recovery", "run_recovery_sustained3"]))
    for limit in ["3", "4", "5", "10"]:
        add_stats(row, "node_recovered_within_" + limit + "_pct", values_at(records, ["recovery", "node_recovered_share_pct", "within_" + limit]))
    row["node_never_recovered_total"] = total_of(records, ["recovery", "node_never_recovered"])
    for field in ["min_honest_trust_during_event", "min_mean_honest_trust_during_event", "honest_nodes_flagged_during_event", "honest_flag_node_rounds_during_event", "max_penalties_per_honest_node_during_event", "honest_stake_lost_at_event_end_pct", "honest_stake_lost_at_horizon_pct", "nodes_trust_recovered_but_stake_not_restored"]:
        add_stats(row, "harm_" + field, values_at(records, ["recovery", "harm", field]))
    trajectory = mean_trajectory(records, "honest_mean_trust")
    row["mean_trajectory_recovery"] = None
    if trajectory is not None:
        spec = cell["recovery"]
        row["mean_trajectory_reference"] = trajectory[spec["start"] - 1]
        row["mean_trajectory_recovery"] = first_recovery(trajectory, trajectory[spec["start"] - 1], spec["end"], spec["epsilon"], 1)


def audit_columns(row, records):
    if len(records) == 0 or records[0]["audit"] is None:
        return
    for field in ["rounds", "certified_rounds", "uncertified_rounds", "size_equal_rounds", "size_mismatch_rounds", "membership_differs_rounds"]:
        row["audit_total_" + field] = total_of(records, ["audit", field])


def mean_trajectory(records, field):
    if len(records) == 0 or field not in records[0]["trace"]:
        return None
    rounds = len(records[0]["trace"][field])
    trajectory = []
    for t in range(rounds):
        total = 0.0
        for record in records:
            total = total + record["trace"][field][t]
        trajectory.append(total / len(records))
    return trajectory


def row_from_records(cell, records, missing, window_names):
    row = identity_columns(cell, records)
    row["trials_expected"] = cell["trials"]
    row["trials_found"] = len(records)
    row["missing_seeds"] = missing
    if len(records) == 0:
        return row
    graph_columns(row, records)
    detection_columns(row, records)
    fpr_columns(row, records, window_names)
    parameter_columns(row, records)
    baseline_columns(row, records)
    recovery_columns(row, records, cell)
    audit_columns(row, records)
    return row


def cell_row(cell, run_root):
    loaded = load_cell_records(run_root, cell)
    records = loaded["records"]
    windows = []
    if len(records) > 0:
        for name in records[0]["scoring_windows"]:
            windows.append(name)
    row = {"validation_status": UNVALIDATED_LABEL}
    computed = row_from_records(cell, records, len(loaded["missing_seeds"]), windows)
    for key in computed:
        row[key] = computed[key]
    return row


def scoring_window_rows(cell, records):
    rows = []
    if len(records) == 0:
        return rows
    for name in records[0]["scoring_windows"]:
        bounds = records[0]["scoring_windows"][name]
        row = {}
        row["experiment"] = cell["experiment"]
        row["cell_id"] = cell["cell_id"]
        row["run_label"] = ";".join(cell["labels"])
        row["window"] = name
        row["scoring_role"] = SENSITIVITY_ROLE
        if name == cell["primary_window"]:
            row["scoring_role"] = PRIMARY_ROLE
        row["window_start"] = bounds[0]
        row["window_end"] = bounds[1]
        row["n_independent_runs"] = len(records)
        row["same_report_streams_as_primary_window"] = True
        for field in WINDOW_FIELDS:
            add_stats(row, field, values_at(records, ["fpr", name, field]))
        for field in WINDOW_TOTALS:
            row["total_" + field] = total_of(records, ["fpr", name, field])
        rows.append(row)
    return rows


def comparison_factor_key(cell):
    overrides = {}
    for key in cell["overrides"]:
        if key != "beta_value":
            overrides[key] = cell["overrides"][key]
    gamma = "not_applicable"
    if cell["gamma_applicable"]:
        gamma = cell["gamma_mode"]
    return json.dumps({"experiment": cell["experiment"], "schedule": cell["schedule"], "gamma": gamma, "overrides": overrides, "seed_start": cell["seed_start"], "trials": cell["trials"], "primary_window": cell["primary_window"]}, sort_keys=True)


def comparison_pairs(cells):
    statics = {}
    for cell in cells:
        if cell["method"] == "static" and not cell["audit_exact"]:
            statics[comparison_factor_key(cell)] = cell
    pairs = []
    for cell in cells:
        if cell["method"] == "aewma" and not cell["audit_exact"]:
            key = comparison_factor_key(cell)
            if key in statics:
                pairs.append({"aewma": cell, "static": statics[key]})
    return pairs


def comparison_identity(pair):
    row = {}
    row["experiment"] = pair["aewma"]["experiment"]
    row["aewma_cell"] = pair["aewma"]["cell_id"]
    row["static_cell"] = pair["static"]["cell_id"]
    row["run_label"] = ";".join(pair["aewma"]["labels"])
    row["beta_mode"] = pair["aewma"]["beta_mode"]
    row["beta_value"] = pair["aewma"]["overrides"].get("beta_value", 1.0)
    row["gamma_mode"] = "not_applicable"
    if pair["aewma"]["gamma_applicable"]:
        row["gamma_mode"] = pair["aewma"]["gamma_mode"]
    row["attacker_state"] = pair["aewma"]["overrides"].get("attacker_state", "active")
    row["identity_policy"] = pair["aewma"]["overrides"].get("identity_policy", "highest")
    row["schedule"] = json.dumps(pair["aewma"]["schedule"], sort_keys=True)
    return row


def degenerate_count(records):
    return count_true(records, ["graph", "baseline_graph_degenerate"])["count"]


def fpr_comparison_rows(pair, records_a, records_b):
    rows = []
    window = pair["aewma"]["primary_window"]
    if pair["static"]["primary_window"] != window:
        raise comparisons.NonComparableError("the arms have different primary scoring windows")
    for field in comparisons.FPR_FIELDS:
        result = paired_comparison(records_a, records_b, ["fpr", window, field])
        row = comparison_identity(pair)
        row["metric"] = "fpr:" + field
        row["scoring_window"] = window
        row["scoring_role"] = PRIMARY_ROLE
        row["denominator_per_run"] = records_a[0]["fpr"][window]["denominator"]
        row["seeds"] = result["pairs"]
        row["seeds_defined"] = result["pairs_defined"]
        row["mean_aewma"] = result["mean_first_arm"]
        row["mean_static"] = result["mean_second_arm"]
        row["paired_mean_difference"] = result["mean"]
        row["paired_sd"] = result["sd"]
        row["paired_ci_low"] = result["ci_low"]
        row["paired_ci_high"] = result["ci_high"]
        row["improvement_pct"] = result["improvement_from_means_pct"]
        row["improvement_status"] = result["improvement_status"]
        row["preexisting_flags_aewma"] = total_of(records_a, ["fpr", window, "preexisting_count"])
        row["preexisting_flags_static"] = total_of(records_b, ["fpr", window, "preexisting_count"])
        row["baseline_graph_degenerate_runs_aewma"] = degenerate_count(records_a)
        row["baseline_graph_degenerate_runs_static"] = degenerate_count(records_b)
        rows.append(row)
    return rows


def ttd_comparison_rows(pair, records_a, records_b):
    if len(records_a) == 0 or records_a[0]["detection"] is None:
        return []
    result = comparisons.paired_ttd_comparison(records_a, records_b)
    rows = []
    for name in ["primary", "never_preflagged_sensitivity"]:
        block = result[name]
        row = comparison_identity(pair)
        row["metric"] = "ttd"
        row["eligibility_rule"] = name
        row["status"] = block["status"]
        for arm in [["aewma", "first_arm"], ["static", "second_arm"]]:
            for field in ["attackers", "coverage_all_pct", "preflag_any", "preflag_last", "eligible", "detected_fresh", "censored", "coverage_eligible_pct", "runs_complete", "runs_partial_censored", "runs_none_eligible", "restricted_mean_ttd"]:
                row[arm[0] + "_" + field] = block[arm[1]][field]
        row["restricted_horizon"] = block["first_arm"]["restricted_horizon"]
        row["seeds"] = block["seeds"]
        row["seeds_same_eligible_attackers"] = block["seeds_same_eligible_attackers"]
        row["restricted_paired_difference"] = block["restricted_mean_paired_difference"]["mean"]
        row["restricted_paired_ci_low"] = block["restricted_mean_paired_difference"]["ci_low"]
        row["restricted_paired_ci_high"] = block["restricted_mean_paired_difference"]["ci_high"]
        row["seeds_comparable_complete"] = block["seeds_comparable_complete"]
        row["complete_mean_aewma"] = block["complete_mean_first_arm"]
        row["complete_mean_static"] = block["complete_mean_second_arm"]
        row["complete_paired_difference"] = block["complete_paired_difference"]["mean"]
        row["complete_paired_ci_low"] = block["complete_paired_difference"]["ci_low"]
        row["complete_paired_ci_high"] = block["complete_paired_difference"]["ci_high"]
        row["paper_style_reduction_pct"] = block["paper_style_reduction_pct"]
        row["conditional_reduction_pct"] = block["conditional_reduction_pct"]
        rows.append(row)
    return rows


def write_rows(path, rows):
    write_text(path, csv_text(rows))


def degeneracy_rows(rows):
    selected = []
    for row in rows:
        entry = {}
        for column in DEGENERACY_COLUMNS:
            entry[column] = row.get(column)
        selected.append(entry)
    return selected


def csv_text(rows):
    columns = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buffer.getvalue()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp-" + str(os.getpid())
    with open(temporary, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(temporary, path)


def valid_version(version):
    if version is None or len(version) == 0:
        return False
    for character in version:
        if not (character.isalnum() or character in "._-"):
            return False
    return True


def official_folder(run_root, experiment, version, analysis_hash):
    return os.path.join(run_root, "official", experiment, "analysis_" + version + "__" + analysis_hash[:12])


def refuse_reused_version(run_root, experiment, version, analysis_hash):
    parent = os.path.join(run_root, "official", experiment)
    if not os.path.isdir(parent):
        return
    prefix = "analysis_" + version + "__"
    for name in sorted(os.listdir(parent)):
        if name.startswith(prefix) and name != prefix + analysis_hash[:12]:
            raise ResultIntegrityError(["analysis version " + version + " already exists with different analysis code (" + name + "); use a new version label"])


def comparison_view(record, window):
    view = {}
    provenance = record["provenance"]
    view["provenance"] = {"seed": provenance["seed"], "experiment": provenance["experiment"], "report_hash": provenance["report_hash"], "schedule": provenance["schedule"]}
    groups = record["groups"]
    view["groups"] = {"attacker_state": groups["attacker_state"], "designated": groups["designated"], "truly_malicious": groups["truly_malicious"], "honest_counted": groups["honest_counted"]}
    view["scoring_windows"] = {window: record["scoring_windows"][window]}
    view["fpr"] = {window: record["fpr"][window]}
    view["detection"] = record["detection"]
    view["graph"] = {"baseline_graph_degenerate": record["graph"]["baseline_graph_degenerate"]}
    return view


def validated_tables(run_root, experiment, cells, context, replay_seeds, version):
    problems = validate_results.unregistered_cell_folders(run_root, cells)
    cache = {}
    file_hashes = {}
    cell_rows = []
    window_rows = []
    replayed = 0
    records_total = 0
    pairs = comparison_pairs(cells)
    paired_cell_ids = []
    for pair in pairs:
        paired_cell_ids.append(pair["aewma"]["cell_id"])
        paired_cell_ids.append(pair["static"]["cell_id"])
    validated_views = {}
    for cell in cells:
        outcome = validate_results.validate_cell(run_root, cell, context, replay_seeds, cache)
        for problem in outcome["problems"]:
            problems.append(problem)
        for path in outcome["file_hashes"]:
            file_hashes[path] = outcome["file_hashes"][path]
        replayed = replayed + outcome.get("replayed_seeds", 0)
        records_total = records_total + len(outcome["records"])
        if len(outcome["problems"]) > 0:
            continue
        row = {"validation_status": OFFICIAL_LABEL, "analysis_version": version, "analysis_hash": context["analysis_hash"]}
        computed = row_from_records(cell, outcome["records"], 0, [cell["primary_window"]])
        for key in computed:
            row[key] = computed[key]
        cell_rows.append(row)
        for entry in scoring_window_rows(cell, outcome["records"]):
            window_rows.append(entry)
        if cell["cell_id"] in paired_cell_ids:
            views = []
            for record in outcome["records"]:
                views.append(comparison_view(record, cell["primary_window"]))
            validated_views[cell["cell_id"]] = views
    if len(problems) > 0:
        raise ResultIntegrityError(problems)
    comparison_rows = []
    ttd_rows = []
    for pair in pairs:
        records_a = validated_views[pair["aewma"]["cell_id"]]
        records_b = validated_views[pair["static"]["cell_id"]]
        try:
            for row in fpr_comparison_rows(pair, records_a, records_b):
                comparison_rows.append(row)
            for row in ttd_comparison_rows(pair, records_a, records_b):
                ttd_rows.append(row)
        except comparisons.NonComparableError as error:
            problems.append(pair["aewma"]["cell_id"] + " vs " + pair["static"]["cell_id"] + ": " + str(error))
    if len(problems) > 0:
        raise ResultIntegrityError(problems)
    tables = {}
    tables[experiment + "_cells.csv"] = csv_text(cell_rows)
    tables[experiment + "_graph_degeneracy.csv"] = csv_text(degeneracy_rows(cell_rows))
    tables[experiment + "_scoring_windows.csv"] = csv_text(window_rows)
    if len(comparison_rows) > 0:
        tables[experiment + "_paired_fpr.csv"] = csv_text(comparison_rows)
    if len(ttd_rows) > 0:
        tables[experiment + "_paired_ttd.csv"] = csv_text(ttd_rows)
    return {"tables": tables, "file_hashes": file_hashes, "replayed": replayed, "records": records_total}


COMPARED_MANIFEST_FIELDS = ["status", "experiment", "run_id", "analysis_version", "analysis_hash", "analysis_files", "raw_source_hash", "registry_version", "registry_sha256", "registry_yaml_sha256", "pdf_sha256", "relation_to_frozen_baseline", "analysis_metadata", "input_digest", "input_records", "cells", "tables"]


def build_manifest(experiment, run_id, version, context, built, cells, replay_seeds):
    table_hashes = {}
    for name in built["tables"]:
        table_hashes[name] = validate_results.sha256_bytes(built["tables"][name].encode("utf-8"))
    manifest = {}
    manifest["status"] = OFFICIAL_LABEL
    manifest["experiment"] = experiment
    manifest["run_id"] = run_id
    manifest["analysis_version"] = version
    manifest["analysis_hash"] = context["analysis_hash"]
    manifest["analysis_files"] = context["analysis_files"]
    manifest["raw_source_hash"] = context["expected_source_hash"]
    manifest["registry_version"] = context["registry_version"]
    manifest["registry_sha256"] = context["registry_sha256"]
    manifest["registry_yaml_sha256"] = context["registry_yaml_sha256"]
    manifest["pdf_sha256"] = context["pdf_sha256"]
    manifest["pdf_file_verified"] = context["pdf_file_verified"]
    manifest["relation_to_frozen_baseline"] = context["relation"]
    manifest["changes_from_baseline"] = context["changes_from_baseline"]
    manifest["analysis_metadata"] = context["metadata"]
    manifest["input_digest"] = validate_results.input_digest(built["file_hashes"])
    manifest["input_records"] = built["records"]
    manifest["cells"] = len(cells)
    manifest["tables"] = table_hashes
    manifest["validation"] = {"outcome": "PASS", "registered_cells_present": len(cells), "records_validated": built["records"], "replay_seeds_per_cell": replay_seeds, "seeds_replayed": built["replayed"]}
    manifest["notes"] = [ANALYSIS_SENTINEL_NOTE, "secondary scoring windows are within-run sensitivities on the same report streams, not additional Monte Carlo runs", SOURCE_HASH_NOTE]
    manifest["generation_context"] = {"git": runner.git_state(), "python": platform.python_version(), "numpy": np.__version__}
    return manifest


def write_official(settings):
    run_root = settings["run_root"]
    experiment = settings["experiment"]
    version = settings["analysis_version"]
    context = settings["context"]
    if context.get("pdf_file_verified") is not True:
        raise ResultIntegrityError(["official summaries need the published PDF verified against its pinned hash"])
    if not valid_version(version):
        raise ResultIntegrityError(["official summaries need --analysis-version made of letters, digits, dot, underscore or dash"])
    if context["metadata"] is not None and context["metadata"]["analysis_version"] != version:
        raise ResultIntegrityError(["analysis metadata declares version " + str(context["metadata"]["analysis_version"]) + " but the run asked for " + version])
    refuse_reused_version(run_root, experiment, version, context["analysis_hash"])
    built = validated_tables(run_root, experiment, settings["cells"], context, settings["replay_seeds"], version)
    manifest = build_manifest(experiment, settings["run_id"], version, context, built, settings["cells"], settings["replay_seeds"])
    target = official_folder(run_root, experiment, version, context["analysis_hash"])
    if os.path.exists(target):
        existing = verify_official(target, settings["cells"], context, run_root)
        for field in COMPARED_MANIFEST_FIELDS:
            if existing.get(field) != manifest[field]:
                raise ResultIntegrityError(["official summary " + target + " already exists and differs in " + field + "; refusing to overwrite"])
        return {"status": "identical", "folder": target, "manifest": existing}
    temporary = target + ".tmp-" + str(os.getpid())
    os.makedirs(temporary)
    for name in built["tables"]:
        write_text(os.path.join(temporary, name), built["tables"][name])
    write_text(os.path.join(temporary, "summary_manifest.json"), json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    os.replace(temporary, target)
    return {"status": "written", "folder": target, "manifest": manifest}


def verify_official(folder, cells, context, run_root):
    problems = []
    manifest_path = os.path.join(folder, "summary_manifest.json")
    if not os.path.exists(manifest_path):
        raise ResultIntegrityError([folder + ": summary_manifest.json is missing"])
    try:
        with open(manifest_path) as handle:
            manifest = json.load(handle)
    except ValueError:
        raise ResultIntegrityError([folder + ": summary_manifest.json is malformed"])
    required = ["tables", "analysis_hash", "raw_source_hash", "registry_sha256", "input_digest", "validation", "pdf_file_verified"]
    missing = []
    if isinstance(manifest, dict):
        for field in required:
            if field not in manifest:
                missing.append(folder + ": summary_manifest.json lacks " + field)
        if len(missing) == 0 and (not isinstance(manifest["tables"], dict) or not isinstance(manifest["validation"], dict)):
            missing.append(folder + ": summary_manifest.json has a malformed tables or validation block")
    else:
        missing.append(folder + ": summary_manifest.json is not an object")
    if len(missing) > 0:
        raise ResultIntegrityError(missing)
    if manifest["validation"].get("outcome") != "PASS" or manifest["pdf_file_verified"] is not True:
        problems.append("summary manifest does not record a passed validation with a verified PDF")
    for name in manifest["tables"]:
        path = os.path.join(folder, name)
        if not os.path.exists(path):
            problems.append("table missing: " + name)
        elif validate_results.sha256_file(path) != manifest["tables"][name]:
            problems.append("table edited after generation: " + name)
    for name in sorted(os.listdir(folder)):
        if name != "summary_manifest.json" and name != ".DS_Store" and name not in manifest["tables"]:
            problems.append("unexpected file in the official summary folder: " + name)
    if manifest["analysis_hash"] != context["analysis_hash"]:
        problems.append("stale summary: it was produced by analysis code " + manifest["analysis_hash"][:12] + ", current analysis code is " + context["analysis_hash"][:12])
    if manifest["raw_source_hash"] != context["expected_source_hash"]:
        problems.append("stale summary: raw source hash differs from the expected one")
    if manifest["registry_sha256"] != context["registry_sha256"]:
        problems.append("stale summary: registry hash differs")
    inputs = validate_results.hash_registered_inputs(run_root, cells)
    for problem in inputs["problems"]:
        problems.append(problem)
    if validate_results.input_digest(inputs["hashes"]) != manifest["input_digest"]:
        problems.append("stale summary: raw records changed after the summary was generated")
    if len(problems) > 0:
        raise ResultIntegrityError(problems)
    return manifest


def write_preview(settings):
    run_root = settings["run_root"]
    experiment = settings["experiment"]
    context = settings["context"]
    problems = validate_results.unregistered_cell_folders(run_root, settings["cells"])
    cache = {}
    rows = []
    for cell in settings["cells"]:
        outcome = validate_results.validate_cell(run_root, cell, context, 0, cache)
        for problem in outcome["problems"]:
            problems.append(problem)
        row = {"status": INCOMPLETE_LABEL}
        computed = row_from_records(cell, outcome["records"], cell["trials"] - len(outcome["records"]), [cell["primary_window"]])
        for key in computed:
            row[key] = computed[key]
        rows.append(row)
    folder = os.path.join(run_root, "preview", experiment)
    prefix = "INCOMPLETE_NOT_A_REPRODUCTION_RESULT__" + experiment
    write_text(os.path.join(folder, prefix + "_cells.csv"), csv_text(rows))
    lines = [INCOMPLETE_LABEL, "analysis hash " + context["analysis_hash"], str(len(problems)) + " problem(s):"]
    for problem in problems:
        lines.append(problem)
    write_text(os.path.join(folder, prefix + "_problems.txt"), "\n".join(lines) + "\n")
    return {"folder": folder, "problems": problems}


def load_metadata(path):
    if path is None:
        return None
    with open(path) as handle:
        return json.load(handle)


def preview_context():
    context = {}
    context["analysis_hash"] = validate_results.analysis_content_hash(ROOT)
    context["current_source_hash"] = runner.source_content_hash()
    context["expected_source_hash"] = validate_results.load_baseline()["raw_source_hash"]
    return context


def main(arguments):
    parser = argparse.ArgumentParser(description="Summarise stored journal-reproduction runs; official tables fail closed on any integrity problem")
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--analysis-version", default=None, help="version label of the official tables, required unless previewing")
    parser.add_argument("--analysis-metadata", default=None, help="JSON declaring a re-analysis under changed code or registry")
    parser.add_argument("--allow-partial-preview", action="store_true", help="diagnostic tables labelled INCOMPLETE, written under preview/, never official")
    parser.add_argument("--replay-seeds-per-cell", type=int, default=1)
    parser.add_argument("--verify", default=None, help="check an existing official summary folder against current code, registry and raw records")
    parsed = parser.parse_args(arguments)
    run_root = os.path.join(runner.RESULTS_ROOT, parsed.run_id)
    cells = runner.select_cells(parsed.experiment, None, None)
    settings = {"run_root": run_root, "run_id": parsed.run_id, "experiment": parsed.experiment, "cells": cells, "analysis_version": parsed.analysis_version, "replay_seeds": parsed.replay_seeds_per_cell}
    try:
        if parsed.allow_partial_preview:
            settings["context"] = preview_context()
            result = write_preview(settings)
            print(INCOMPLETE_LABEL)
            print("wrote", result["folder"], "with", len(result["problems"]), "problem(s) listed")
            return 0
        context = validate_results.build_context(load_metadata(parsed.analysis_metadata))
        if parsed.verify is not None:
            manifest = verify_official(parsed.verify, cells, context, run_root)
            print("verified", parsed.verify, "analysis", manifest["analysis_version"], "records", manifest["input_records"])
            return 0
        settings["context"] = context
        result = write_official(settings)
        print(result["status"], result["folder"])
        print("validated records:", result["manifest"]["input_records"], "| analysis hash:", result["manifest"]["analysis_hash"])
        return 0
    except ResultIntegrityError as error:
        print("REFUSED: no official summary was produced or accepted.")
        for problem in error.problems:
            print("  ", problem)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
