import hashlib
import json

from dtd.journal_config import attackers_for_share

REGISTRY_VERSION = 2
STAGES = {"E1": "phase3", "A29": "phase3", "E2": "phase3", "E3": "phase4", "E4": "phase4", "E5": "phase5", "E6": "phase5", "SMOKE": "smoke"}
TRIALS = {"E1": 100, "A29": 30, "E2": 100, "E3": 100, "E4": 50, "E5": 50, "E6": 100}
GAMMAS = [1, 2, 3, 4, 5]
E2_SCHEDULES = [[100, 139], [75, 85], [0, 139]]
ATTACKER_STATES = ["active", "dormant", "none"]
THETA_MULTIPLIERS = [2.0, 5.0, 10.0]
STATIC_THETA_POLICIES = ["k_scaled", "horizon_scaled"]
CRASH = [75, 85]
CRASH_SHORT = [75, 84]
CRASH_GAMMA = 50
E5_SIZES = [10, 20, 50, 100]
E5_EXTENSION_SIZES = [40, 60]
E6_ATTACKERS = [3, 5, 7]
TRACE_SEEDS = 2
DIAGNOSTIC = "DIAGNOSTIC - NOT THE PAPER'S DEFINED CONFIGURATION"


def beta_values():
    values = []
    for k in range(1, 21):
        values.append(round(k / 10.0, 1))
    return values


def profile(beta_mode, gamma_mode):
    return "journal_" + beta_mode + "_beta__" + gamma_mode + "_gamma"


def copy_dict(source):
    result = {}
    for key in source:
        result[key] = source[key]
    return result


def gamma_label(experiment, gamma_mode, applicable):
    if not applicable:
        return []
    anchors = {"E2": "std", "E3": "variance", "E4": "std", "E5": "std"}
    if experiment not in anchors:
        return []
    if anchors[experiment] == gamma_mode:
        return ["TEXTUAL-ANCHOR"]
    return ["CROSS-READING"]


def make_cell(spec):
    cell = {}
    cell["experiment"] = spec["experiment"]
    cell["stage"] = STAGES[spec["experiment"]]
    cell["labels"] = spec["labels"]
    cell["method"] = spec["method"]
    cell["beta_mode"] = spec["beta_mode"]
    cell["gamma_mode"] = spec["gamma_mode"]
    cell["profile"] = profile(spec["beta_mode"], spec["gamma_mode"])
    cell["beta_applicable"] = spec["method"] == "aewma"
    cell["gamma_applicable"] = spec["schedule"] is not None
    cell["overrides"] = spec["overrides"]
    cell["schedule"] = spec["schedule"]
    cell["primary_window"] = spec["primary_window"]
    cell["recovery"] = spec.get("recovery")
    cell["audit_exact"] = spec.get("audit_exact", False)
    cell["store_curves"] = spec.get("store_curves", False)
    cell["seed_start"] = spec.get("seed_start", 0)
    cell["trials"] = spec["trials"]
    cell["purpose"] = spec["purpose"]
    text = json.dumps(cell, sort_keys=True)
    cell["cell_id"] = spec["experiment"] + "-" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]
    return cell


def spec_base(experiment, labels, method, beta_mode, gamma_mode, overrides, schedule, primary_window, purpose):
    spec = {}
    spec["experiment"] = experiment
    spec["labels"] = labels
    spec["method"] = method
    spec["beta_mode"] = beta_mode
    spec["gamma_mode"] = gamma_mode
    spec["overrides"] = overrides
    spec["schedule"] = schedule
    spec["primary_window"] = primary_window
    spec["purpose"] = purpose
    spec["trials"] = TRIALS.get(experiment, 0)
    return spec


def method_variants():
    variants = []
    variants.append({"method": "aewma", "beta_mode": "raw"})
    variants.append({"method": "aewma", "beta_mode": "normalized"})
    variants.append({"method": "static", "beta_mode": "raw"})
    return variants


def methods_by_gamma(gamma_mode):
    variants = []
    variants.append({"method": "aewma", "beta_mode": "raw", "gamma_mode": gamma_mode})
    variants.append({"method": "aewma", "beta_mode": "normalized", "gamma_mode": gamma_mode})
    variants.append({"method": "static", "beta_mode": "raw", "gamma_mode": gamma_mode})
    return variants


def all_methods_all_gamma():
    variants = []
    for gamma_mode in ["std", "variance"]:
        for entry in methods_by_gamma(gamma_mode):
            variants.append(entry)
    return variants


def e1_cells():
    cells = []
    for variant in method_variants():
        cells.append(make_cell(spec_with(spec_base("E1", ["PRIMARY-BY-PROVENANCE"], variant["method"], variant["beta_mode"], "variance", {}, None, "post_switch", "E1 whitewashing, frozen primary assumptions"), {"store_curves": True})))
    sensitivities = [
        [{"first_malicious_round": 101}, "A-09 first malicious round 101"],
        [{"attack_noise": "honest_noise"}, "A-10 noisy attack reports"],
        [{"identity_policy": "random"}, "A-28 random attacker identities"],
        [{"identity_policy": "lowest"}, "A-28 low-ID tie-break stress"],
        [{"trust_average": "self_excluded"}, "A-06 self-excluded Eq. 1 average"],
    ]
    for entry in sensitivities:
        for variant in method_variants():
            cells.append(make_cell(spec_with(spec_base("E1", ["SENSITIVITY"], variant["method"], variant["beta_mode"], "variance", entry[0], None, "post_switch", entry[1]), {"store_curves": True})))
    cells.append(make_cell(spec_with(spec_base("E1", ["SENSITIVITY"], "aewma", "normalized", "variance", {"calibration_source": "trial_prefix"}, None, "post_switch", "A-02 trial-prefix sigma_normal"), {"store_curves": True})))
    for multiplier in THETA_MULTIPLIERS:
        for variant in method_variants():
            cells.append(make_cell(spec_base("E1", [DIAGNOSTIC], variant["method"], variant["beta_mode"], "variance", {"theta_multiplier": multiplier}, None, "post_switch", "A-04 theta multiplier " + str(multiplier))))
    for policy in STATIC_THETA_POLICIES:
        cells.append(make_cell(spec_base("E1", [DIAGNOSTIC], "static", "raw", "variance", {"theta_policy": policy}, None, "post_switch", "A-04 static theta policy " + policy)))
    cells.append(make_cell(spec_base("E1", [DIAGNOSTIC], "static_time_averaged", "raw", "variance", {}, None, "post_switch", "A-17 time-averaged static, K = 1.19")))
    return cells


def spec_with(spec, extra):
    result = copy_dict(spec)
    for key in extra:
        result[key] = extra[key]
    return result


def a29_cells():
    cells = []
    named = spec_base("A29", ["AUDIT-A29-NAMED"], "aewma", "raw", "variance", {}, None, "post_switch", "Proposition 1 / 4,200-round claim: greedy vs certified exact MIS, E1 design")
    cells.append(make_cell(spec_with(named, {"audit_exact": True})))
    extra_normalized = spec_base("A29", ["AUDIT-EXTRA"], "aewma", "normalized", "variance", {}, None, "post_switch", "extra audit: normalized beta")
    cells.append(make_cell(spec_with(extra_normalized, {"audit_exact": True})))
    extra_static = spec_base("A29", ["AUDIT-EXTRA"], "static", "raw", "variance", {}, None, "post_switch", "extra audit: static")
    cells.append(make_cell(spec_with(extra_static, {"audit_exact": True})))
    return cells


def e2_cells():
    cells = []
    for gamma in GAMMAS:
        for window in E2_SCHEDULES:
            for state in ATTACKER_STATES:
                schedule = {"start": window[0], "end": window[1], "gamma": gamma}
                primary = state == "active" and window == [100, 139]
                for variant in all_methods_all_gamma():
                    if variant["method"] == "static" and variant["beta_mode"] != "raw":
                        continue
                    labels = []
                    if primary:
                        labels.append("PRIMARY-BY-PROVENANCE")
                    else:
                        labels.append("MANDATORY-ALTERNATIVE")
                    for label in gamma_label("E2", variant["gamma_mode"], True):
                        labels.append(label)
                    cells.append(make_cell(spec_base("E2", labels, variant["method"], variant["beta_mode"], variant["gamma_mode"], {"attacker_state": state}, schedule, "event", "E2 factorial: gamma " + str(gamma) + ", window " + str(window) + ", attackers " + state)))
        primary_schedule = {"start": 100, "end": 139, "gamma": gamma}
        for variant in all_methods_all_gamma():
            anchor = gamma_label("E2", variant["gamma_mode"], True)
            for multiplier in THETA_MULTIPLIERS:
                cells.append(make_cell(spec_base("E2", [DIAGNOSTIC] + anchor, variant["method"], variant["beta_mode"], variant["gamma_mode"], {"attacker_state": "active", "theta_multiplier": multiplier}, primary_schedule, "event", "A-04 theta multiplier " + str(multiplier) + " on the primary cell")))
            for identity in ["random", "lowest"]:
                cells.append(make_cell(spec_base("E2", ["SENSITIVITY"] + anchor, variant["method"], variant["beta_mode"], variant["gamma_mode"], {"attacker_state": "active", "identity_policy": identity}, primary_schedule, "event", "A-28 identity " + identity + " on the primary cell")))
            cells.append(make_cell(spec_base("E2", ["SENSITIVITY"] + anchor, variant["method"], variant["beta_mode"], variant["gamma_mode"], {"attacker_state": "active", "trust_average": "self_excluded"}, primary_schedule, "event", "A-06 self-excluded average on the primary cell")))
            if variant["method"] == "static":
                for policy in STATIC_THETA_POLICIES:
                    cells.append(make_cell(spec_base("E2", [DIAGNOSTIC] + anchor, "static", "raw", variant["gamma_mode"], {"attacker_state": "active", "theta_policy": policy}, primary_schedule, "event", "A-04 static theta policy " + policy + " on the primary cell")))
                cells.append(make_cell(spec_base("E2", [DIAGNOSTIC] + anchor, "static_time_averaged", "raw", variant["gamma_mode"], {"attacker_state": "active"}, primary_schedule, "event", "A-17 time-averaged static on the primary cell")))
            if variant["method"] == "aewma" and variant["beta_mode"] == "normalized":
                cells.append(make_cell(spec_base("E2", ["SENSITIVITY"] + anchor, "aewma", "normalized", variant["gamma_mode"], {"attacker_state": "active", "calibration_source": "trial_prefix"}, primary_schedule, "event", "A-02 trial-prefix sigma_normal on the primary cell")))
    return cells


def e3_cells():
    cells = []
    schedule = {"start": CRASH[0], "end": CRASH[1], "gamma": CRASH_GAMMA}
    recovery = {"start": CRASH[0], "end": CRASH[1], "epsilon": 0.01}
    for variant in all_methods_all_gamma():
        anchor = gamma_label("E3", variant["gamma_mode"], True)
        base = {"attacker_state": "none"}
        cells.append(make_cell(spec_with(spec_base("E3", ["PRIMARY-BY-PROVENANCE"] + anchor, variant["method"], variant["beta_mode"], variant["gamma_mode"], base, schedule, "event", "E3 flash crash, frozen primary assumptions"), {"recovery": recovery, "store_curves": True})))
        for multiplier in THETA_MULTIPLIERS:
            overrides = copy_dict(base)
            overrides["theta_multiplier"] = multiplier
            cells.append(make_cell(spec_with(spec_base("E3", [DIAGNOSTIC] + anchor, variant["method"], variant["beta_mode"], variant["gamma_mode"], overrides, schedule, "event", "A-04 theta multiplier " + str(multiplier)), {"recovery": recovery, "store_curves": True})))
        stake_only = [[{"lambda_rule": "unit"}, "A-15 lambda = 1 (stake metrics only)"], [{"slash_policy": "once"}, "A-15 slash once (stake metrics only)"]]
        for entry in stake_only:
            overrides = copy_dict(base)
            for key in entry[0]:
                overrides[key] = entry[0][key]
            cells.append(make_cell(spec_with(spec_base("E3", ["SENSITIVITY"] + anchor, variant["method"], variant["beta_mode"], variant["gamma_mode"], overrides, schedule, "event", entry[1]), {"recovery": recovery, "store_curves": True})))
        short_schedule = {"start": CRASH_SHORT[0], "end": CRASH_SHORT[1], "gamma": CRASH_GAMMA}
        short_recovery = {"start": CRASH_SHORT[0], "end": CRASH_SHORT[1], "epsilon": 0.01}
        cells.append(make_cell(spec_with(spec_base("E3", ["SENSITIVITY"] + anchor, variant["method"], variant["beta_mode"], variant["gamma_mode"], base, short_schedule, "event", "A-25 crash rounds 75-84"), {"recovery": short_recovery, "store_curves": True})))
        if variant["method"] == "static":
            for policy in STATIC_THETA_POLICIES:
                overrides = copy_dict(base)
                overrides["theta_policy"] = policy
                cells.append(make_cell(spec_with(spec_base("E3", [DIAGNOSTIC] + anchor, "static", "raw", variant["gamma_mode"], overrides, schedule, "event", "A-04 static theta policy " + policy), {"recovery": recovery, "store_curves": True})))
            cells.append(make_cell(spec_with(spec_base("E3", [DIAGNOSTIC] + anchor, "static_time_averaged", "raw", variant["gamma_mode"], base, schedule, "event", "A-17 time-averaged static"), {"recovery": recovery, "store_curves": True})))
        if variant["method"] == "aewma" and variant["beta_mode"] == "normalized":
            overrides = copy_dict(base)
            overrides["calibration_source"] = "trial_prefix"
            cells.append(make_cell(spec_with(spec_base("E3", ["SENSITIVITY"] + anchor, "aewma", "normalized", variant["gamma_mode"], overrides, schedule, "event", "A-02 trial-prefix sigma_normal"), {"recovery": recovery, "store_curves": True})))
    return cells


def e4_cells():
    cells = []
    for gamma_mode in ["std", "variance"]:
        anchor = gamma_label("E4", gamma_mode, True)
        for gamma in GAMMAS:
            schedule = {"start": 100, "end": 139, "gamma": gamma}
            for beta_mode in ["raw", "normalized"]:
                for value in beta_values():
                    cells.append(make_cell(spec_base("E4", ["E4-GRID"] + anchor, "aewma", beta_mode, gamma_mode, {"attacker_state": "active", "beta_value": value}, schedule, "event", "E4 grid: " + beta_mode + " beta " + str(value) + ", gamma " + str(gamma))))
            cells.append(make_cell(spec_base("E4", ["E4-STATIC-REFERENCE"] + anchor, "static", "raw", gamma_mode, {"attacker_state": "active"}, schedule, "event", "E4 static reference (beta-independent), gamma " + str(gamma))))
    for beta_mode in ["raw", "normalized"]:
        for value in beta_values():
            cells.append(make_cell(spec_base("E4", ["E4-DETECTION"], "aewma", beta_mode, "variance", {"beta_value": value}, None, "post_switch", "E4 detection latency: " + beta_mode + " beta " + str(value))))
    return cells


def e5_cells():
    cells = []
    groups = []
    for n in E5_SIZES:
        groups.append({"N": n, "n_attackers": attackers_for_share(n, 0.15, "half_up"), "labels": ["PRIMARY-BY-PROVENANCE"], "states": ATTACKER_STATES, "purpose": "E5 half-up attackers"})
    for n in [10, 50]:
        groups.append({"N": n, "n_attackers": attackers_for_share(n, 0.15, "floor"), "labels": ["SENSITIVITY"], "states": ["active"], "purpose": "A-19 floor rounding"})
    for n in E5_EXTENSION_SIZES:
        groups.append({"N": n, "n_attackers": attackers_for_share(n, 0.15, "half_up"), "labels": ["EXTENSION"], "states": ["active"], "purpose": "EXTENSION exact 15 percent"})
    for group in groups:
        size = {"N": group["N"], "n_attackers": group["n_attackers"]}
        for variant in method_variants():
            cells.append(make_cell(spec_base("E5", group["labels"], variant["method"], variant["beta_mode"], "variance", copy_dict(size), None, "post_switch", group["purpose"] + ", TtD, N = " + str(group["N"]))))
        schedule = {"start": 100, "end": 139, "gamma": 5}
        for state in group["states"]:
            for variant in all_methods_all_gamma():
                if variant["method"] == "static" and variant["beta_mode"] != "raw":
                    continue
                overrides = copy_dict(size)
                overrides["attacker_state"] = state
                labels = []
                for label in group["labels"]:
                    labels.append(label)
                if state != "active":
                    labels.append("MANDATORY-ALTERNATIVE")
                for label in gamma_label("E5", variant["gamma_mode"], True):
                    labels.append(label)
                cells.append(make_cell(spec_base("E5", labels, variant["method"], variant["beta_mode"], variant["gamma_mode"], overrides, schedule, "event", group["purpose"] + ", FPR at 5x, attackers " + state + ", N = " + str(group["N"]))))
    return cells


def e6_cells():
    cells = []
    for count in E6_ATTACKERS:
        for variant in method_variants():
            cells.append(make_cell(spec_with(spec_base("E6", ["PRIMARY-BY-PROVENANCE"], variant["method"], variant["beta_mode"], "variance", {"n_attackers": count}, None, "post_switch", "E6 coordinated attackers |A| = " + str(count)), {"store_curves": True})))
            for identity in ["random", "lowest"]:
                cells.append(make_cell(spec_with(spec_base("E6", ["SENSITIVITY"], variant["method"], variant["beta_mode"], "variance", {"n_attackers": count, "identity_policy": identity}, None, "post_switch", "A-28 identity " + identity + ", |A| = " + str(count)), {"store_curves": True})))
    return cells


def smoke_cells():
    cells = []
    calm = {"attacker_state": "none"}
    for variant in method_variants():
        spec = spec_base("SMOKE", ["SMOKE - NON-HEADLINE"], variant["method"], variant["beta_mode"], "variance", copy_dict(calm), None, "full_run", "timing and storage smoke test, calm, N = 20")
        spec["trials"] = 10
        spec["seed_start"] = 90000
        cells.append(make_cell(spec_with(spec, {"store_curves": True})))
    for method in ["aewma", "static"]:
        overrides = {"attacker_state": "none", "N": 100, "n_attackers": 15}
        spec = spec_base("SMOKE", ["SMOKE - NON-HEADLINE"], method, "raw", "variance", overrides, None, "full_run", "timing smoke test, calm, N = 100")
        spec["trials"] = 4
        spec["seed_start"] = 90000
        cells.append(make_cell(spec))
    audit = spec_base("SMOKE", ["SMOKE - NON-HEADLINE"], "aewma", "raw", "variance", copy_dict(calm), None, "full_run", "timing smoke test for the exact-MIS audit, calm")
    audit["trials"] = 3
    audit["seed_start"] = 90000
    cells.append(make_cell(spec_with(audit, {"audit_exact": True})))
    return cells


def all_cells():
    cells = []
    for builder in [e1_cells, a29_cells, e2_cells, e3_cells, e4_cells, e5_cells, e6_cells]:
        for cell in builder():
            cells.append(cell)
    return cells


def registry_summary(cells):
    summary = {}
    for cell in cells:
        key = cell["experiment"]
        if key not in summary:
            summary[key] = {"cells": 0, "runs": 0, "stage": cell["stage"]}
        summary[key]["cells"] = summary[key]["cells"] + 1
        summary[key]["runs"] = summary[key]["runs"] + cell["trials"]
    total = {"cells": 0, "runs": 0}
    for key in summary:
        total["cells"] = total["cells"] + summary[key]["cells"]
        total["runs"] = total["runs"] + summary[key]["runs"]
    summary["TOTAL"] = total
    return summary


def find_cell(cells, cell_id):
    for cell in cells:
        if cell["cell_id"] == cell_id:
            return cell
    raise ValueError("unknown cell: " + str(cell_id))
