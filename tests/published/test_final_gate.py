import json

import pytest

from experiments.published import registry, release_check, runner
from final_published import release_gate


def inputs():
    baseline = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y"}
    current = {"raw_source_hash": "r", "analysis_hash": "a", "registry_sha256": "j", "registry_yaml_sha256": "y", "registry_matches": True, "pdf": {"verified": True, "detail": "ok"}}
    archives = [{"phase": "phase3", "matches": True, "sha256": "x"}, {"phase": "phase4", "matches": True, "sha256": "y"}, {"phase": "phase5", "matches": True, "sha256": "z"}]
    closure = {"closing_commit": "c", "closing_is_ancestor": True, "missing_files": [], "approval_matches": True, "approval_passes": True, "matrix_matches": True, "phase7_recorded": True, "archives": archives}
    return {"stage": "phase8", "approved": {"approved_stages": ["phase8"]}, "git": {"commit": "abc", "dirty": False}, "baseline": baseline, "current": current, "record": {"gate_version": 1, "final_stages": ["phase8"]}, "closure": closure}


def failed_names(values):
    checks = release_gate.gate_checks(values["stage"], values["approved"], values["git"], values["baseline"], values["current"], values["record"], values["closure"])
    names = []
    for check in checks:
        if not check["passed"]:
            names.append(check["check"])
    return names


def test_gate_passes_only_when_every_condition_holds():
    assert failed_names(inputs()) == []


def test_gate_refuses_phase7_and_other_unregistered_stages():
    for stage in ["phase7", "phase6", "phase9"]:
        values = inputs()
        values["stage"] = stage
        values["approved"] = {"approved_stages": [stage]}
        assert "stage is a registered final stage" in failed_names(values)


@pytest.mark.parametrize("stages", [[], ["phase7"], ["phase8", "phase7"], ["phase8", "phase6"], ["phase5"], "phase8", None])
def test_gate_refuses_anything_but_exactly_phase8(stages):
    values = inputs()
    values["approved"] = {"approved_stages": stages}
    assert "APPROVALS.json approves exactly this stage" in failed_names(values)


def test_gate_refuses_when_a_simulation_stage_is_also_approved():
    values = inputs()
    values["approved"] = {"approved_stages": ["phase5"]}
    assert "every registered simulation stays refused by the runner" in failed_names(values)


def test_gate_refuses_a_dirty_or_unknown_tree():
    values = inputs()
    values["git"] = {"commit": "abc", "dirty": True}
    assert "work is committed (clean tree)" in failed_names(values)
    values["git"] = {"commit": None, "dirty": None}
    assert "work is committed (clean tree)" in failed_names(values)


@pytest.mark.parametrize("field,value,name", [
    ("closing_is_ancestor", False, "Phase 6 closing commit is in history"),
    ("missing_files", ["x"], "Phase 6 closing files exist at the closing commit"),
    ("approval_matches", False, "Phase 6 final approval is the recorded PASS document"),
    ("approval_passes", False, "Phase 6 final approval is the recorded PASS document"),
    ("matrix_matches", False, "theorem verdict matrix is the closed version"),
    ("phase7_recorded", False, "Phase 7 is recorded as OUT OF SCOPE at HEAD"),
])
def test_gate_refuses_when_phase6_is_not_closed_or_phase7_not_excluded(field, value, name):
    values = inputs()
    values["closure"][field] = value
    assert name in failed_names(values)


@pytest.mark.parametrize("index", [0, 1, 2])
def test_gate_refuses_a_missing_or_changed_archive(index):
    values = inputs()
    values["closure"]["archives"][index]["matches"] = False
    phase = values["closure"]["archives"][index]["phase"]
    assert phase + " raw archive matches its recorded hash" in failed_names(values)


@pytest.mark.parametrize("field", ["raw_source_hash", "analysis_hash", "registry_sha256", "registry_yaml_sha256"])
def test_gate_refuses_changed_frozen_hashes(field):
    values = inputs()
    values["current"][field] = "changed"
    assert field + " equals the frozen baseline" in failed_names(values)


def test_gate_refuses_registry_drift_unverified_pdf_and_old_record():
    values = inputs()
    values["current"]["registry_matches"] = False
    assert "registry code expands to the frozen JSON" in failed_names(values)
    values = inputs()
    del values["current"]["pdf"]
    assert "published PDF bytes match the pinned hash" in failed_names(values)
    values = inputs()
    values["record"] = {"gate_version": 0, "final_stages": ["phase8"]}
    assert "gate record has the expected version" in failed_names(values)


def test_simulation_release_check_refuses_phase8():
    values = inputs()
    checks = release_check.release_checks("phase8", values["approved"], values["git"], values["baseline"], values["current"], 1000000.0)
    failed = []
    for check in checks:
        if not check["passed"]:
            failed.append(check["check"])
    assert "stage is registered" in failed
    assert "APPROVALS.json is valid" in failed
    assert "stage is approved" in failed


def test_runner_refuses_every_simulation_under_phase8():
    approved = {"approved_stages": ["phase8"]}
    with pytest.raises(PermissionError):
        runner.approved_stage_list(approved)
    for experiment in registry.STAGES:
        if registry.STAGES[experiment] == "smoke":
            continue
        with pytest.raises(PermissionError):
            runner.require_approval(runner.select_cells(experiment, None, 1)[0], approved)


def test_phase7_and_phase8_are_not_simulation_stages():
    stages = []
    for experiment in registry.STAGES:
        stages.append(registry.STAGES[experiment])
    assert "phase7" not in stages
    assert "phase8" not in stages


def test_repository_gate_record_names_only_phase8_and_the_closing_commit():
    record = release_gate.load_gate_record()
    assert record["gate_version"] == release_gate.GATE_VERSION
    assert record["final_stages"] == ["phase8"]
    assert record["phase6_closing_commit"] == "5b75b49df0132fe384061438257c2c3eb3b697bf"
    assert len(record["archives"]) == 3


def test_repository_records_phase7_as_out_of_scope_and_never_approved():
    record = release_gate.load_gate_record()
    with open(release_gate.os.path.join(release_gate.ROOT, record["phase7_scope_record"])) as handle:
        text = handle.read()
    assert record["phase7_scope_marker"] in text
    with open(runner.APPROVALS_PATH) as handle:
        approvals = json.load(handle)
    assert "phase7" not in approvals["approved_stages"]
    for change in approvals["history"]:
        assert "phase7 approved" not in change["change"]


def test_require_final_stage_accepts_only_approved_phase8(tmp_path, monkeypatch):
    release_gate.require_final_stage("phase8")
    with pytest.raises(PermissionError):
        release_gate.require_final_stage("phase7")
    approvals = tmp_path / "approvals.json"
    approvals.write_text(json.dumps({"approved_stages": ["phase8", "phase7"]}))
    monkeypatch.setattr(runner, "APPROVALS_PATH", str(approvals))
    with pytest.raises(PermissionError):
        release_gate.require_final_stage("phase8")
