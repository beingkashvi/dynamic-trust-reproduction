import gzip
import hashlib
import json
import os
import zlib

import numpy as np

from dtd.journal_config import PDF_SHA256, theta_for
from dtd.journal_engine import run_journal
from dtd.journal_metrics import baseline_end, scoring_windows
from dtd.journal_reports import generate_reports
from experiments.published import records, registry, runner

ROOT = runner.ROOT
BASELINE_PATH = os.path.join(ROOT, "reports", "published", "ANALYSIS_BASELINE.json")
REGISTRY_JSON = os.path.join(ROOT, "reports", "published", "EXPERIMENT_REGISTRY.json")
REGISTRY_YAML = os.path.join(ROOT, "reports", "published", "PRE_REGISTERED_EXPERIMENTS.yaml")
PDF_PATH = os.path.join(ROOT, "dynamic_trust_final_paper.pdf")
ANALYSIS_FILES = [
    "dtd/journal_metrics.py",
    "dtd/metrics.py",
    "experiments/published/comparisons.py",
    "experiments/published/summarize.py",
    "experiments/published/validate_results.py",
]
TOLERANCE = 1e-9
REPORT_FACTORS = ["N", "n_attackers", "T", "first_malicious_round", "sigma_noise", "delta", "truth_mean", "truth_sd", "attacker_state", "identity_policy", "attack_noise"]


class ResultIntegrityError(ValueError):
    def __init__(self, problems):
        self.problems = problems
        ValueError.__init__(self, str(len(problems)) + " integrity problem(s); first: " + problems[0])


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    with open(path, "rb") as handle:
        return sha256_bytes(handle.read())


def content_hash(files, root):
    digest = hashlib.sha256()
    for path in sorted(files):
        digest.update(path.encode("utf-8"))
        digest.update(b"\0")
        with open(os.path.join(root, path), "rb") as handle:
            digest.update(handle.read())
        digest.update(b"\0")
    return digest.hexdigest()


def analysis_content_hash(root):
    return content_hash(ANALYSIS_FILES, root)


def analysis_file_hashes(root):
    hashes = {}
    for path in ANALYSIS_FILES:
        hashes[path] = sha256_file(os.path.join(root, path))
    return hashes


def load_baseline():
    with open(BASELINE_PATH) as handle:
        return json.load(handle)


def canonical(value):
    return json.dumps(value, sort_keys=True)


def registry_matches_frozen_json():
    with open(REGISTRY_JSON) as handle:
        frozen = json.load(handle)
    return canonical(frozen["cells"]) == canonical(registry.all_cells()) and canonical(frozen["smoke_cells"]) == canonical(registry.smoke_cells())


def verify_reference_pdf():
    result = {"verified": False, "detail": ""}
    if not os.path.isfile(PDF_PATH):
        result["detail"] = "published PDF is missing: " + PDF_PATH
        return result
    try:
        actual = sha256_file(PDF_PATH)
    except OSError as error:
        result["detail"] = "published PDF cannot be read (" + type(error).__name__ + "): " + PDF_PATH
        return result
    if actual != PDF_SHA256:
        result["detail"] = "published PDF bytes hash to " + actual + ", pinned hash is " + PDF_SHA256
        return result
    result["verified"] = True
    result["detail"] = "SHA-256 " + actual
    return result


def build_context(metadata):
    pdf = verify_reference_pdf()
    if not pdf["verified"]:
        raise ResultIntegrityError([pdf["detail"]])
    baseline = load_baseline()
    context = {}
    context["current_source_hash"] = runner.source_content_hash()
    context["analysis_hash"] = analysis_content_hash(ROOT)
    context["analysis_files"] = analysis_file_hashes(ROOT)
    context["registry_version"] = registry.REGISTRY_VERSION
    context["registry_sha256"] = sha256_file(REGISTRY_JSON)
    context["registry_yaml_sha256"] = sha256_file(REGISTRY_YAML)
    context["pdf_sha256"] = PDF_SHA256
    context["pdf_file_verified"] = True
    changes = []
    if context["current_source_hash"] != baseline["raw_source_hash"]:
        changes.append("simulation source hash differs from the frozen baseline")
    if context["analysis_hash"] != baseline["analysis_hash"]:
        changes.append("analysis code hash differs from the frozen baseline")
    if context["registry_sha256"] != baseline["registry_sha256"] or context["registry_yaml_sha256"] != baseline["registry_yaml_sha256"]:
        changes.append("registry files differ from the frozen baseline")
    if not registry_matches_frozen_json():
        changes.append("experiments/published/registry.py no longer expands to the frozen EXPERIMENT_REGISTRY.json")
    if context["registry_version"] != baseline["registry_version"]:
        changes.append("registry version differs from the frozen baseline")
    context["changes_from_baseline"] = changes
    context["expected_source_hash"] = baseline["raw_source_hash"]
    context["relation"] = "frozen_baseline"
    context["metadata"] = None
    if len(changes) == 0:
        return context
    if metadata is None:
        refusals = []
        for change in changes:
            refusals.append("official analysis under changed code or registry needs explicit versioned analysis metadata (--analysis-metadata): " + change)
        raise ResultIntegrityError(refusals)
    required = ["analysis_version", "decision_id", "reason", "raw_source_hash", "registry_sha256", "analysis_hash"]
    problems = []
    for key in required:
        if key not in metadata or metadata[key] in [None, ""]:
            problems.append("analysis metadata is missing " + key)
    if len(problems) > 0:
        raise ResultIntegrityError(problems)
    if metadata["registry_sha256"] != context["registry_sha256"]:
        problems.append("analysis metadata declares a different registry hash than the current registry")
    if metadata["analysis_hash"] != context["analysis_hash"]:
        problems.append("analysis metadata declares a different analysis hash than the current analysis code")
    if len(problems) > 0:
        raise ResultIntegrityError(problems)
    context["expected_source_hash"] = metadata["raw_source_hash"]
    context["relation"] = "declared_reanalysis"
    context["metadata"] = metadata
    return context


def report_factor_key(params, schedule, seed):
    values = {}
    for key in REPORT_FACTORS:
        values[key] = params[key]
    values["seed"] = seed
    values["schedule"] = schedule
    if schedule is not None:
        values["gamma_mode"] = params["gamma_mode"]
    return canonical(values)


def expected_inputs(params, cell, seed, cache):
    key = report_factor_key(params, cell["schedule"], seed)
    if key not in cache:
        generated = generate_reports(params, seed, cell["schedule"])
        malicious = []
        for node in range(generated["malicious"].shape[1]):
            if bool(generated["malicious"][:, node].any()):
                malicious.append(node)
        cache[key] = {"report_hash": generated["report_hash"], "designated": generated["designated"], "honest": generated["honest"], "malicious": malicious}
    return cache[key]


def close(first, second):
    if first is None or second is None:
        return first is None and second is None
    return abs(float(first) - float(second)) <= TOLERANCE


def percent_of(numerator, denominator):
    if denominator == 0:
        return None
    return 100.0 * numerator / denominator


def check_provenance(record, cell, params, seed, key, inputs, where, problems):
    provenance = record.get("provenance")
    if not isinstance(provenance, dict):
        problems.append(where + ": provenance block missing")
        return False
    stored = provenance.get("key")
    if not isinstance(stored, dict):
        problems.append(where + ": provenance key missing")
        return False
    labels = {"source_hash": "wrong source hash", "pdf_sha256": "wrong PDF hash", "cell_id": "wrong cell id", "config_hash": "wrong configuration hash", "registry_version": "wrong registry version", "code_version": "wrong code version"}
    plain_key = records.to_plain(key)
    for field in plain_key:
        if stored.get(field) != plain_key[field]:
            problems.append(where + ": " + labels.get(field, "wrong " + field) + " (" + str(stored.get(field)) + " vs expected " + str(plain_key[field]) + ")")
    for field in stored:
        if field not in plain_key:
            problems.append(where + ": unexpected key field " + field)
    if provenance.get("seed") != seed:
        problems.append(where + ": record seed " + str(provenance.get("seed")) + " does not match its file name")
    if provenance.get("report_hash") != inputs["report_hash"]:
        problems.append(where + ": report hash does not match the regenerated report stream")
    expected_fields = {"experiment": cell["experiment"], "labels": cell["labels"], "method": cell["method"], "profile": cell["profile"], "schedule": cell["schedule"]}
    expected_fields["beta_mode"] = "not_applicable"
    if cell["beta_applicable"]:
        expected_fields["beta_mode"] = cell["beta_mode"]
    expected_fields["gamma_mode"] = "not_applicable"
    if cell["gamma_applicable"]:
        expected_fields["gamma_mode"] = cell["gamma_mode"]
    for field in expected_fields:
        if canonical(provenance.get(field)) != canonical(expected_fields[field]):
            problems.append(where + ": provenance " + field + " does not match the registered cell")
    calibration = provenance.get("calibration")
    if not isinstance(calibration, dict) or not close(calibration.get("sigma_normal"), params["sigma_normal"]) or not close(calibration.get("mu_d"), params["mu_d"]) or not close(calibration.get("theta"), params["theta"]):
        problems.append(where + ": calibration values do not match the recomputed calibration")
    return True


def check_groups(record, params, inputs, where, problems):
    groups = record.get("groups")
    if not isinstance(groups, dict):
        problems.append(where + ": groups block missing")
        return
    if groups.get("designated") != inputs["designated"]:
        problems.append(where + ": designated attackers differ from the configured identity policy")
    if groups.get("truly_malicious") != inputs["malicious"]:
        problems.append(where + ": truly malicious nodes differ from the regenerated reports")
    if groups.get("honest_counted") != inputs["honest"]:
        problems.append(where + ": counted honest nodes differ from the regenerated reports")
    if groups.get("designated_count") != len(inputs["designated"]) or groups.get("truly_malicious_count") != len(inputs["malicious"]) or groups.get("honest_counted_count") != len(inputs["honest"]):
        problems.append(where + ": group counts are inconsistent with the group members")
    if groups.get("honestly_behaving_count") != params["N"] - len(inputs["malicious"]):
        problems.append(where + ": honestly behaving count is inconsistent")
    if groups.get("attacker_state") != params["attacker_state"]:
        problems.append(where + ": attacker state differs from the configuration")


def check_fpr_block(block, name, bounds, denominator, where, problems):
    if not isinstance(block, dict):
        problems.append(where + ": FPR window " + name + " missing")
        return
    if block.get("start") != bounds[0] or block.get("end") != bounds[1]:
        problems.append(where + ": FPR window " + name + " bounds differ from the protocol rule")
    if block.get("denominator") != denominator:
        problems.append(where + ": FPR window " + name + " denominator differs from the counted honest set")
    rounds = bounds[1] - bounds[0] + 1
    if block.get("node_round_total") != denominator * rounds:
        problems.append(where + ": FPR window " + name + " node-round total is inconsistent")
    counts_ok = True
    for field in ["ever_count", "end_count", "node_round_count", "preexisting_count", "fresh_count", "conditional_denominator", "slashed_nodes_in_window"]:
        if not isinstance(block.get(field), int) or block.get(field) < 0:
            problems.append(where + ": FPR window " + name + " has an invalid " + field)
            counts_ok = False
    if not counts_ok:
        return
    if block["ever_count"] > denominator or block["end_count"] > block["ever_count"] or block["fresh_count"] > block["ever_count"] or block["node_round_count"] > block["node_round_total"] or block["preexisting_count"] > denominator:
        problems.append(where + ": FPR window " + name + " counts are impossible")
    if block["conditional_denominator"] != denominator - block["preexisting_count"]:
        problems.append(where + ": FPR window " + name + " conditional denominator is inconsistent")
    pairs = [["ever_pct", block["ever_count"], denominator], ["end_pct", block["end_count"], denominator], ["node_round_pct", block["node_round_count"], block["node_round_total"]], ["fresh_pct", block["fresh_count"], denominator], ["conditional_pct", block["fresh_count"], block["conditional_denominator"]]]
    for entry in pairs:
        if not close(block.get(entry[0]), percent_of(entry[1], entry[2])):
            problems.append(where + ": FPR window " + name + " " + entry[0] + " is inconsistent with its counts")


def check_detection(record, params, inputs, where, problems):
    detection = record.get("detection")
    attacks = params["attacker_state"] == "active"
    if not attacks:
        if detection is not None:
            problems.append(where + ": detection block present without active attackers")
        return
    if not isinstance(detection, dict) or not isinstance(detection.get("attackers"), list):
        problems.append(where + ": detection block missing")
        return
    nodes = []
    eligible = 0
    fresh = []
    censored = 0
    preflag_last = 0
    for entry in detection["attackers"]:
        nodes.append(entry.get("node"))
        if entry.get("preflag_last"):
            preflag_last = preflag_last + 1
            if entry.get("fresh_ttd") is not None:
                problems.append(where + ": a pre-flagged attacker carries a fresh TtD")
        if entry.get("eligible"):
            eligible = eligible + 1
        if entry.get("fresh_ttd") is not None:
            fresh.append(entry["fresh_ttd"])
            if not 1 <= entry["fresh_ttd"] <= params["T"] - params["first_malicious_round"]:
                problems.append(where + ": fresh TtD outside the at-risk horizon")
        if entry.get("censored"):
            censored = censored + 1
    if nodes != inputs["designated"]:
        problems.append(where + ": detection attackers differ from the designated attackers")
    expected = {"attackers_total": len(nodes), "eligible_count": eligible, "preflag_last_count": preflag_last, "detected_fresh_count": len(fresh), "censored_count": censored, "at_risk_rounds": params["T"] - params["first_malicious_round"]}
    for field in expected:
        if detection.get(field) != expected[field]:
            problems.append(where + ": detection " + field + " is inconsistent with its per-attacker records")
    if detection.get("fresh_ttd_values") != fresh:
        problems.append(where + ": detection fresh TtD values are inconsistent")
    if eligible != len(fresh) + censored or eligible + preflag_last != len(nodes):
        problems.append(where + ": detection accounting does not add up")
    status = detection.get("run_ttd_status")
    if status == "complete":
        if censored > 0 or eligible == 0 or not close(detection.get("run_ttd_mean"), float(np.mean(fresh))):
            problems.append(where + ": detection status complete is inconsistent")
    elif detection.get("run_ttd_mean") is not None:
        problems.append(where + ": run TtD is defined for an incomplete run")


def check_graph_and_trace(record, cell, params, where, problems):
    T = params["T"]
    graph = record.get("graph")
    trace = record.get("trace")
    if not isinstance(graph, dict) or not isinstance(trace, dict):
        problems.append(where + ": graph or trace block missing")
        return
    attacks = params["attacker_state"] == "active"
    if graph.get("rounds") != T:
        problems.append(where + ": graph rounds differ from T")
    if graph.get("baseline_last_round") != baseline_end(cell["schedule"], params["first_malicious_round"], attacks, T) or record.get("baseline_last_round") != graph.get("baseline_last_round"):
        problems.append(where + ": baseline round differs from the protocol rule")
    for field in ["honest_flagged_count", "attacker_flagged_count", "mis_size", "complete_graph"]:
        if not isinstance(trace.get(field), list) or len(trace[field]) != T:
            problems.append(where + ": trace " + field + " is not one value per round")
            return
    if sum(trace["complete_graph"]) != graph.get("complete_rounds"):
        problems.append(where + ": complete-graph rounds disagree with the trace")
    singleton = 0
    for value in trace["mis_size"]:
        if value == 1:
            singleton = singleton + 1
    if singleton != graph.get("singleton_rounds"):
        problems.append(where + ": singleton rounds disagree with the trace")
    full_run = record.get("fpr", {}).get("full_run")
    if isinstance(full_run, dict) and sum(trace["honest_flagged_count"]) != full_run.get("node_round_count"):
        problems.append(where + ": honest flag counts disagree with the full-run FPR block")


def check_parameters(record, cell, params, where, problems):
    parameters = record.get("parameters")
    if not isinstance(parameters, dict):
        problems.append(where + ": parameters block missing")
        return
    role = "diagnostic_not_applied"
    if cell["method"] == "aewma":
        role = "applied"
    if parameters.get("alpha_role") != role:
        problems.append(where + ": alpha role does not match the method")
    if parameters.get("beta_value_configured") != params["beta_value"] or parameters.get("beta_mode") != params["beta_mode"]:
        problems.append(where + ": beta configuration differs")
    if not close(parameters.get("theta_first"), theta_for(params, cell["method"], 0)):
        problems.append(where + ": theta differs from the configured policy")


def check_optional_blocks(record, cell, inputs, where, problems):
    if (cell["recovery"] is None) != (record.get("recovery") is None):
        problems.append(where + ": recovery block presence does not match the cell")
    if cell["recovery"] is not None and isinstance(record.get("recovery"), dict):
        if record["recovery"].get("reference_round") != cell["recovery"]["start"] - 1 or len(record["recovery"].get("node_recovery_rounds", [])) != len(inputs["honest"]):
            problems.append(where + ": recovery block is inconsistent")
    if bool(cell["audit_exact"]) != (record.get("audit") is not None):
        problems.append(where + ": audit block presence does not match the cell")
    if isinstance(record.get("audit"), dict):
        audit = record["audit"]
        if audit.get("certified_rounds", -1) + audit.get("uncertified_rounds", -1) != audit.get("rounds") or audit.get("size_equal_rounds", -1) + audit.get("size_mismatch_rounds", -1) != audit.get("certified_rounds"):
            problems.append(where + ": audit counts do not add up")


def validate_record(record, cell, params, seed, key, inputs, where):
    problems = []
    if not isinstance(record, dict):
        return [where + ": record is not a JSON object"]
    if not check_provenance(record, cell, params, seed, key, inputs, where, problems):
        return problems
    check_groups(record, params, inputs, where, problems)
    attacks = params["attacker_state"] == "active"
    windows = scoring_windows(cell["schedule"], params["first_malicious_round"], attacks, params["T"])
    if record.get("scoring_windows") != windows:
        problems.append(where + ": scoring windows differ from the protocol rule")
    if record.get("primary_window") != cell["primary_window"] or cell["primary_window"] not in windows:
        problems.append(where + ": primary window differs from the registered cell")
    fpr = record.get("fpr")
    if not isinstance(fpr, dict):
        problems.append(where + ": FPR block missing")
    else:
        for name in windows:
            check_fpr_block(fpr.get(name), name, windows[name], len(inputs["honest"]), where, problems)
    check_detection(record, params, inputs, where, problems)
    check_graph_and_trace(record, cell, params, where, problems)
    check_parameters(record, cell, params, where, problems)
    check_optional_blocks(record, cell, inputs, where, problems)
    return problems


def read_raw_record(path):
    result = {"record": None, "sha256": None, "problem": None}
    try:
        with open(path, "rb") as handle:
            data = handle.read()
        result["sha256"] = sha256_bytes(data)
        text = gzip.decompress(data).decode("utf-8")
        result["record"] = json.loads(text)
    except (OSError, EOFError, zlib.error, UnicodeDecodeError, ValueError) as error:
        result["problem"] = "malformed record file (" + type(error).__name__ + ")"
    return result


def replay_problems(record, cell, params, seed, where):
    generated = generate_reports(params, seed, cell["schedule"])
    log = run_journal(generated["reports"], params, cell["method"], {"audit_exact": cell["audit_exact"], "keep_weights": False})
    rebuilt = records.build_record(cell, params, seed, generated, log, record["provenance"])
    if canonical(json.loads(json.dumps(rebuilt))) != canonical(record):
        return [where + ": stored record differs from a fresh replay of this seed"]
    return []


def validate_cell(run_root, cell, context, replay_seeds, cache):
    outcome = {"records": [], "problems": [], "file_hashes": {}, "missing_seeds": []}
    folder = os.path.join(run_root, "raw_trials", cell["experiment"], cell["cell_id"])
    if not os.path.isdir(folder):
        outcome["problems"].append(cell["cell_id"] + ": whole cell is missing")
        for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
            outcome["missing_seeds"].append(seed)
        return outcome
    params = runner.cell_params(cell)
    key = runner.cell_key(cell, params, context["expected_source_hash"])
    expected_names = ["cell.json"]
    for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
        expected_names.append(os.path.basename(runner.seed_path(run_root, cell, seed)))
    for name in sorted(os.listdir(folder)):
        if name not in expected_names and name != ".DS_Store":
            outcome["problems"].append(cell["cell_id"] + ": unexpected file " + name)
    cell_file = os.path.join(folder, "cell.json")
    if not os.path.exists(cell_file):
        outcome["problems"].append(cell["cell_id"] + ": cell.json is missing")
    else:
        try:
            stored = runner.read_json(cell_file)
            if canonical(stored.get("cell")) != canonical(records.to_plain(cell)) or canonical(stored.get("key")) != canonical(records.to_plain(key)) or canonical(stored.get("params")) != canonical(records.to_plain(params)):
                outcome["problems"].append(cell["cell_id"] + ": cell.json differs from the registered cell, key or calibrated parameters")
        except ValueError:
            outcome["problems"].append(cell["cell_id"] + ": cell.json is malformed")
    replayed = 0
    for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
        path = runner.seed_path(run_root, cell, seed)
        where = cell["cell_id"] + " seed " + str(seed)
        if not os.path.exists(path):
            outcome["problems"].append(where + ": missing record")
            outcome["missing_seeds"].append(seed)
            continue
        loaded = read_raw_record(path)
        if loaded["problem"] is not None:
            outcome["problems"].append(where + ": " + loaded["problem"])
            continue
        outcome["file_hashes"][os.path.relpath(path, run_root)] = loaded["sha256"]
        inputs = expected_inputs(params, cell, seed, cache)
        found = validate_record(loaded["record"], cell, params, seed, key, inputs, where)
        if len(found) == 0 and replayed < replay_seeds and context["current_source_hash"] == context["expected_source_hash"]:
            found = replay_problems(loaded["record"], cell, params, seed, where)
            replayed = replayed + 1
        if len(found) > 0:
            for problem in found:
                outcome["problems"].append(problem)
        else:
            outcome["records"].append(loaded["record"])
    outcome["replayed_seeds"] = replayed
    return outcome


def unregistered_cell_folders(run_root, cells):
    problems = []
    registered = {}
    for cell in cells:
        if cell["experiment"] not in registered:
            registered[cell["experiment"]] = []
        registered[cell["experiment"]].append(cell["cell_id"])
    for experiment in registered:
        folder = os.path.join(run_root, "raw_trials", experiment)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name not in registered[experiment] and name != ".DS_Store":
                problems.append("unregistered cell folder under " + experiment + ": " + name)
    return problems


def input_digest(file_hashes):
    digest = hashlib.sha256()
    for path in sorted(file_hashes):
        digest.update((path + " " + file_hashes[path] + "\n").encode("utf-8"))
    return digest.hexdigest()


def hash_registered_inputs(run_root, cells):
    hashes = {}
    problems = []
    for cell in cells:
        for seed in range(cell["seed_start"], cell["seed_start"] + cell["trials"]):
            path = runner.seed_path(run_root, cell, seed)
            if os.path.exists(path):
                hashes[os.path.relpath(path, run_root)] = sha256_file(path)
            else:
                problems.append(cell["cell_id"] + " seed " + str(seed) + ": missing record")
    return {"hashes": hashes, "problems": problems}
