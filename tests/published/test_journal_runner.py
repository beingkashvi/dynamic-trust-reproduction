import json
import os

import pytest

from experiments.published import registry, runner, summarize


def tiny_cell(name, overrides, schedule, primary_window, recovery, method, beta_mode, gamma_mode, trials):
    spec = registry.spec_base("SMOKE", ["SMOKE - NON-HEADLINE", name], method, beta_mode, gamma_mode, overrides, schedule, primary_window, "unit test cell " + name)
    spec["trials"] = trials
    spec["seed_start"] = 90000
    spec["recovery"] = recovery
    spec["store_curves"] = True
    return registry.make_cell(spec)


def attack_cell(method, beta_mode, gamma_mode, trials):
    overrides = {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": "active"}
    return tiny_cell("attack", overrides, {"start": 10, "end": 25, "gamma": 4}, "event", None, method, beta_mode, gamma_mode, trials)


def options():
    return {"source_hash": runner.source_content_hash(), "trace_seeds": 2}


def seed_files(run_root, cell):
    folder = os.path.join(run_root, "raw_trials", cell["experiment"], cell["cell_id"])
    names = []
    for name in sorted(os.listdir(folder)):
        if name.startswith("seed_"):
            names.append(name)
    return names


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def test_clean_and_resumed_runs_are_identical(tmp_path):
    cell = attack_cell("aewma", "normalized", "std", 6)
    clean = str(tmp_path / "clean")
    resumed = str(tmp_path / "resumed")
    runner.run_cell(cell, clean, options())
    partial = dict(cell)
    partial["trials"] = 2
    first = runner.run_cell(partial, resumed, options())
    second = runner.run_cell(cell, resumed, options())
    assert first["written"] == 2
    assert second["written"] == 4
    assert second["skipped"] == 2
    assert seed_files(clean, cell) == seed_files(resumed, cell)
    for name in seed_files(clean, cell):
        left = os.path.join(clean, "raw_trials", "SMOKE", cell["cell_id"], name)
        right = os.path.join(resumed, "raw_trials", "SMOKE", cell["cell_id"], name)
        assert read_bytes(left) == read_bytes(right)


def test_rerun_is_idempotent_and_leaves_files_untouched(tmp_path):
    cell = attack_cell("static", "raw", "std", 3)
    root = str(tmp_path / "run")
    runner.run_cell(cell, root, options())
    stamps = {}
    for name in seed_files(root, cell):
        path = os.path.join(root, "raw_trials", "SMOKE", cell["cell_id"], name)
        stamps[name] = os.stat(path).st_mtime_ns
    again = runner.run_cell(cell, root, options())
    assert again["written"] == 0
    assert again["skipped"] == 3
    for name in stamps:
        path = os.path.join(root, "raw_trials", "SMOKE", cell["cell_id"], name)
        assert os.stat(path).st_mtime_ns == stamps[name]
    leftovers = []
    for entry in os.walk(root):
        for name in entry[2]:
            if ".tmp-" in name:
                leftovers.append(name)
    assert leftovers == []


def test_existing_results_with_a_different_key_are_never_overwritten(tmp_path):
    cell = attack_cell("aewma", "raw", "std", 2)
    root = str(tmp_path / "run")
    runner.run_cell(cell, root, options())
    path = runner.seed_path(root, cell, 90001)
    record = runner.read_json(path)
    record["provenance"]["key"]["source_hash"] = "0" * 64
    runner.write_atomic(path, record)
    before = read_bytes(path)
    with pytest.raises(ValueError):
        runner.run_cell(cell, root, options())
    assert read_bytes(path) == before
    other = {"source_hash": "f" * 64, "trace_seeds": 0}
    with pytest.raises(ValueError):
        runner.run_cell(cell, root, other)


def test_records_separate_schedule_from_scoring_windows_and_count_groups(tmp_path):
    cell = attack_cell("aewma", "raw", "std", 1)
    root = str(tmp_path / "run")
    runner.run_cell(cell, root, options())
    record = runner.read_json(runner.seed_path(root, cell, 90000))
    assert record["provenance"]["schedule"] == {"start": 10, "end": 25, "gamma": 4}
    assert record["scoring_windows"] == {"event": [10, 25], "pre_event": [0, 9], "post_event": [26, 29], "post_switch": [20, 29], "pre_switch": [0, 19], "full_run": [0, 29], "endpoint": [29, 29]}
    for name in record["scoring_windows"]:
        assert record["fpr"][name]["denominator"] == 6
    groups = record["groups"]
    assert groups["designated"] == [6, 7]
    assert groups["truly_malicious_count"] == 2
    assert groups["honestly_behaving_count"] == 6
    assert groups["honest_counted_count"] == 6
    assert record["detection"]["attackers_total"] == 2
    assert record["baseline_last_round"] == 9
    assert record["graph"]["baseline_last_round"] == 9
    assert record["parameters"]["alpha_role"] == "applied"
    key = record["provenance"]["key"]
    for field in ["registry_version", "cell_id", "config_hash", "source_hash", "pdf_sha256", "code_version"]:
        assert field in key
    for field in ["seed", "report_hash", "calibration", "labels", "beta_mode", "gamma_mode", "git_commit_at_run"]:
        assert field in record["provenance"]


def test_dormant_and_none_states_and_static_alpha_label(tmp_path):
    root = str(tmp_path / "run")
    dormant = tiny_cell("dormant", {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": "dormant"}, {"start": 10, "end": 25, "gamma": 4}, "event", None, "static", "raw", "std", 1)
    calm = tiny_cell("none", {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": "none"}, {"start": 10, "end": 25, "gamma": 4}, "event", None, "static", "raw", "std", 1)
    runner.run_cell(dormant, root, options())
    runner.run_cell(calm, root, options())
    first = runner.read_json(runner.seed_path(root, dormant, 90000))
    second = runner.read_json(runner.seed_path(root, calm, 90000))
    assert first["groups"]["designated_count"] == 2
    assert first["groups"]["truly_malicious_count"] == 0
    assert first["groups"]["designated_but_dormant_count"] == 2
    assert first["groups"]["honest_counted_count"] == 6
    assert first["detection"] is None
    assert second["groups"]["honest_counted_count"] == 8
    assert second["fpr"]["event"]["denominator"] == 8
    assert first["parameters"]["alpha_role"] == "diagnostic_not_applied"


def test_summary_rows_and_paired_comparison(tmp_path):
    root = str(tmp_path / "run")
    aewma = attack_cell("aewma", "raw", "std", 4)
    static = attack_cell("static", "raw", "std", 4)
    runner.run_cell(aewma, root, options())
    runner.run_cell(static, root, options())
    row = summarize.cell_row(aewma, root)
    for column in ["experiment", "cell_id", "run_label", "beta_mode", "gamma_mode", "attacker_state", "event_start", "event_end", "fpr_window_start", "fpr_window_end", "theta_policy", "theta_multiplier", "identity_policy", "first_malicious_round", "attack_noise", "method", "mis_solver", "config_hash", "pdf_sha256", "source_hash", "baseline_graph_degenerate_runs", "frac_rounds_singleton_mis_mean", "singleton_ids_runs", "node0_designated_runs"]:
        assert column in row, column
    assert row["trials_found"] == 4
    assert row["fpr_window_start"] == 10
    assert row["fpr_window_end"] == 25
    loaded = summarize.load_cell_records(root, aewma)["records"]
    expected = 0.0
    for record in loaded:
        expected = expected + record["fpr"]["event"]["ever_pct"]
    assert row["fpr_event_ever_pct_mean"] == pytest.approx(expected / 4.0)
    assert row["fpr_event_total_denominator"] == 24
    paired = summarize.paired_comparison(loaded, summarize.load_cell_records(root, static)["records"], ["fpr", "event", "ever_pct"])
    assert paired["pairs"] == 4
    other_cell = tiny_cell("other", {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 20, "attacker_state": "active"}, {"start": 12, "end": 25, "gamma": 4}, "event", None, "static", "raw", "std", 4)
    runner.run_cell(other_cell, root, options())
    with pytest.raises(ValueError):
        summarize.paired_comparison(loaded, summarize.load_cell_records(root, other_cell)["records"], ["fpr", "event", "ever_pct"])


def test_graph_degeneracy_table_has_the_required_columns(tmp_path):
    root = str(tmp_path / "run")
    static = attack_cell("static", "raw", "std", 2)
    runner.run_cell(static, root, options())
    rows = summarize.degeneracy_rows([summarize.cell_row(static, root)])
    assert len(rows) == 1
    for column in summarize.DEGENERACY_COLUMNS:
        assert column in rows[0]
    assert rows[0]["baseline_graph_degenerate_defined_runs"] == 2
    assert rows[0]["total_preflag_any_count"] is not None


def test_recovery_cell_and_trace_files(tmp_path):
    root = str(tmp_path / "run")
    crash = tiny_cell("crash", {"N": 8, "n_attackers": 2, "T": 30, "first_malicious_round": 30, "attacker_state": "none"}, {"start": 10, "end": 15, "gamma": 50}, "event", {"start": 10, "end": 15, "epsilon": 0.01}, "aewma", "raw", "variance", 3)
    runner.run_cell(crash, root, options())
    record = runner.read_json(runner.seed_path(root, crash, 90000))
    assert record["recovery"]["reference_round"] == 9
    assert "harm" in record["recovery"]
    assert len(record["trace"]["honest_mean_trust"]) == 30
    traces = os.listdir(os.path.join(root, "traces", "SMOKE", crash["cell_id"]))
    assert sorted(traces) == ["seed_090000.json.gz", "seed_090001.json.gz"]
    trace = runner.read_json(runner.trace_path(root, crash, 90000))
    assert len(trace["reports"]) == 30
    assert trace["log"]["alpha_role"] == "applied"
    row = summarize.cell_row(crash, root)
    assert "harm_honest_stake_lost_at_horizon_pct_mean" in row
    assert "mean_trajectory_recovery" in row


def test_traces_are_kept_only_for_primary_audit_and_smoke_cells():
    e2_alternative = None
    e2_primary = None
    for cell in registry.e2_cells():
        if "MANDATORY-ALTERNATIVE" in cell["labels"] and e2_alternative is None:
            e2_alternative = cell
        if "PRIMARY-BY-PROVENANCE" in cell["labels"] and e2_primary is None:
            e2_primary = cell
    assert runner.traced_seeds(e2_alternative, 2) == 0
    assert runner.traced_seeds(e2_primary, 2) == 2
    assert runner.traced_seeds(registry.a29_cells()[0], 2) == 2


def test_gzip_records_are_deterministic(tmp_path):
    first = str(tmp_path / "a.json.gz")
    second = str(tmp_path / "b.json.gz")
    runner.write_atomic(first, {"x": [1, 2, 3], "y": "z"})
    runner.write_atomic(second, {"y": "z", "x": [1, 2, 3]})
    assert read_bytes(first) == read_bytes(second)
    assert runner.read_json(first) == {"x": [1, 2, 3], "y": "z"}


def test_interlock_refuses_unapproved_stages(tmp_path, monkeypatch):
    e1 = registry.e1_cells()[0]
    with pytest.raises(PermissionError):
        runner.require_approval(e1, {"approved_stages": []})
    runner.require_approval(e1, {"approved_stages": ["phase3"]})
    approvals = tmp_path / "approvals.json"
    approvals.write_text(json.dumps({"approved_stages": []}))
    monkeypatch.setattr(runner, "APPROVALS_PATH", str(approvals))
    with pytest.raises(PermissionError):
        runner.run_cell(e1, str(tmp_path / "never"), options())
    assert not os.path.exists(str(tmp_path / "never"))
    with pytest.raises(PermissionError):
        runner.main(["--experiment", "E2", "--run-id", "never_" + str(os.getpid()), "--limit-cells", "1"])
    assert not os.path.exists(os.path.join(runner.RESULTS_ROOT, "never_" + str(os.getpid())))


def test_repository_approvals_file_approves_only_phase8():
    with open(runner.APPROVALS_PATH) as handle:
        approvals = json.load(handle)
    assert approvals["approved_stages"] == ["phase8"]
