import copy
import json

import pytest

from experiments.published import registry, release_check, runner
from theory_published import release_gate


def inputs():
    baseline = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y"}
    current = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y", "registry_matches": True, "pdf": {"verified": True, "detail": "ok"}}
    phase5 = {"closing_commit": "c", "execution_commit": "e", "closing_is_ancestor": True, "execution_is_ancestor": True, "missing_files": [], "report_sha256": "h", "report_matches": True, "archive_sha256": "t", "archive_matches": True}
    return {"stage": "phase6", "approved": {"approved_stages": ["phase6"]}, "git": {"commit": "abc", "dirty": False}, "baseline": baseline, "current": current, "record": {"gate_version": 1, "theory_stages": ["phase6"]}, "phase5": phase5}


def failed_names(values):
    checks = release_gate.gate_checks(values["stage"], values["approved"], values["git"], values["baseline"], values["current"], values["record"], values["phase5"])
    names = []
    for check in checks:
        if not check["passed"]:
            names.append(check["check"])
    return names


def test_gate_passes_only_when_every_condition_holds():
    assert failed_names(inputs()) == []


def test_gate_refuses_a_stage_that_is_not_a_theory_stage():
    values = inputs()
    values["stage"] = "phase7"
    values["approved"] = {"approved_stages": ["phase7"]}
    assert "stage is a registered theory stage" in failed_names(values)


@pytest.mark.parametrize("stages", [[], ["phase5"], ["phase6", "phase5"], "phase6", None])
def test_gate_refuses_anything_but_exactly_the_stage(stages):
    values = inputs()
    values["approved"] = {"approved_stages": stages}
    assert "APPROVALS.json approves exactly this stage" in failed_names(values)


def test_gate_refuses_when_a_simulation_stage_is_also_approved():
    values = inputs()
    values["approved"] = {"approved_stages": ["phase5"]}
    names = failed_names(values)
    assert "every registered simulation stays refused by the runner" in names


def test_gate_refuses_a_dirty_or_unknown_tree():
    values = inputs()
    values["git"] = {"commit": "abc", "dirty": True}
    assert "work is committed (clean tree)" in failed_names(values)
    values["git"] = {"commit": None, "dirty": None}
    assert "work is committed (clean tree)" in failed_names(values)


def test_gate_refuses_an_old_or_missing_record():
    values = inputs()
    values["record"] = {"gate_version": 0, "theory_stages": ["phase6"]}
    assert "gate record has the expected version" in failed_names(values)
    values["record"] = None
    names = failed_names(values)
    assert "gate record has the expected version" in names
    assert "stage is a registered theory stage" in names


@pytest.mark.parametrize("field,value,name", [
    ["closing_is_ancestor", False, "Phase 5 closing commit is in history"],
    ["execution_is_ancestor", False, "Phase 5 execution commit is in history"],
    ["missing_files", ["x"], "Phase 5 closing files exist at the closing commit"],
    ["report_matches", False, "Phase 5 report at the closing commit is the reviewed version"],
    ["archive_matches", False, "Phase 5 archive matches its recorded hash"],
])
def test_gate_refuses_when_phase5_is_not_closed(field, value, name):
    values = inputs()
    values["phase5"] = copy.deepcopy(values["phase5"])
    values["phase5"][field] = value
    assert name in failed_names(values)


@pytest.mark.parametrize("field", ["raw_source_hash", "analysis_hash", "registry_sha256", "registry_yaml_sha256"])
def test_gate_refuses_changed_frozen_hashes(field):
    values = inputs()
    values["current"][field] = "changed"
    assert field + " equals the frozen baseline" in failed_names(values)


def test_gate_refuses_registry_drift_and_unverified_pdf():
    values = inputs()
    values["current"]["registry_matches"] = False
    assert "registry code expands to the frozen JSON" in failed_names(values)
    values = inputs()
    values["current"]["pdf"] = {"verified": False, "detail": "bad"}
    assert "published PDF bytes match the pinned hash" in failed_names(values)
    values = inputs()
    del values["current"]["pdf"]
    assert "published PDF bytes match the pinned hash" in failed_names(values)


def test_simulation_release_check_still_refuses_phase6():
    values = inputs()
    checks = release_check.release_checks("phase6", values["approved"], values["git"], values["baseline"], values["current"], 1000000.0)
    failed = []
    for check in checks:
        if not check["passed"]:
            failed.append(check["check"])
    assert "stage is registered" in failed
    assert "APPROVALS.json is valid" in failed
    assert "stage is approved" in failed


def test_runner_refuses_every_simulation_under_phase6():
    approved = {"approved_stages": ["phase6"]}
    for experiment in registry.STAGES:
        if registry.STAGES[experiment] == "smoke":
            continue
        with pytest.raises(PermissionError):
            runner.require_approval(runner.select_cells(experiment, None, 1)[0], approved)


def test_phase6_is_not_a_simulation_stage():
    stages = []
    for experiment in registry.STAGES:
        stages.append(registry.STAGES[experiment])
    assert "phase6" not in stages


def test_repository_gate_record_is_versioned_and_names_only_phase6():
    record = release_gate.load_gate_record()
    assert record["gate_version"] == release_gate.GATE_VERSION
    assert record["theory_stages"] == ["phase6"]
    assert record["phase5_execution_commit"] == "e5e63b24ae3e83a84b75b7bc7e5522835c3ac1ae"


def test_require_theory_stage_accepts_the_approved_stage_and_refuses_others(tmp_path, monkeypatch):
    approvals = tmp_path / "approvals.json"
    approvals.write_text(json.dumps({"approved_stages": ["phase6"]}))
    monkeypatch.setattr(runner, "APPROVALS_PATH", str(approvals))
    release_gate.require_theory_stage("phase6")
    with pytest.raises(PermissionError):
        release_gate.require_theory_stage("phase7")


def test_closed_phase6_is_refused_under_the_repository_approvals():
    with pytest.raises(PermissionError):
        release_gate.require_theory_stage("phase6")
