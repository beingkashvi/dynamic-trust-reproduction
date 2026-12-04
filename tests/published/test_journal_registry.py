import pytest

from dtd.journal_config import journal_params
from experiments.published import registry

DIAGNOSTIC = registry.DIAGNOSTIC
FROZEN_COUNTS = {
    "E1": [31, 3100],
    "A29": [3, 90],
    "E2": [490, 49000],
    "E3": [50, 5000],
    "E4": [450, 22500],
    "E5": [120, 6000],
    "E6": [27, 2700],
}


@pytest.fixture(scope="module")
def cells():
    return registry.all_cells()


def test_registry_counts_are_frozen(cells):
    summary = registry.registry_summary(cells)
    for experiment in FROZEN_COUNTS:
        assert summary[experiment]["cells"] == FROZEN_COUNTS[experiment][0], experiment
        assert summary[experiment]["runs"] == FROZEN_COUNTS[experiment][1], experiment
    assert summary["TOTAL"] == {"cells": 1171, "runs": 88390}
    assert registry.REGISTRY_VERSION == 2


def test_cell_ids_are_unique_and_stable(cells):
    seen = []
    for cell in cells:
        assert cell["cell_id"] not in seen
        seen.append(cell["cell_id"])
    again = registry.all_cells()
    for position in range(len(cells)):
        assert again[position]["cell_id"] == cells[position]["cell_id"]


def test_every_cell_configuration_validates(cells):
    for cell in cells:
        params = journal_params(cell["profile"], cell["overrides"])
        assert params["T"] == 140
        if cell["schedule"] is not None:
            assert 0 <= cell["schedule"]["start"] <= cell["schedule"]["end"] <= 139


def test_e2_factorial_is_complete_with_one_primary_cell_per_gamma_and_variant(cells):
    factorial = {}
    for cell in cells:
        if cell["experiment"] != "E2":
            continue
        if "PRIMARY-BY-PROVENANCE" not in cell["labels"] and "MANDATORY-ALTERNATIVE" not in cell["labels"]:
            continue
        key = str(cell["schedule"]["gamma"]) + "|" + str([cell["schedule"]["start"], cell["schedule"]["end"]]) + "|" + cell["overrides"]["attacker_state"] + "|" + cell["method"] + "|" + cell["beta_mode"] + "|" + cell["gamma_mode"]
        assert key not in factorial
        factorial[key] = cell
    assert len(factorial) == 5 * 3 * 3 * 6
    primary = 0
    for key in factorial:
        cell = factorial[key]
        is_primary = cell["overrides"]["attacker_state"] == "active" and cell["schedule"]["start"] == 100 and cell["schedule"]["end"] == 139
        assert ("PRIMARY-BY-PROVENANCE" in cell["labels"]) == is_primary
        if is_primary:
            primary = primary + 1
        assert cell["primary_window"] == "event"
    assert primary == 5 * 6


def test_textual_anchor_and_cross_reading_labels(cells):
    anchors = {"E2": "std", "E3": "variance", "E4": "std", "E5": "std"}
    for cell in cells:
        if cell["experiment"] in anchors and cell["schedule"] is not None:
            if cell["gamma_mode"] == anchors[cell["experiment"]]:
                assert "TEXTUAL-ANCHOR" in cell["labels"]
                assert "CROSS-READING" not in cell["labels"]
            else:
                assert "CROSS-READING" in cell["labels"]


def test_diagnostics_are_never_primary(cells):
    found = 0
    for cell in cells:
        overrides = cell["overrides"]
        is_diagnostic_setting = overrides.get("theta_multiplier", 3.0) != 3.0 or overrides.get("theta_policy", "shared") != "shared" or cell["method"] == "static_time_averaged"
        if is_diagnostic_setting:
            found = found + 1
            assert DIAGNOSTIC in cell["labels"], cell["cell_id"]
            assert "PRIMARY-BY-PROVENANCE" not in cell["labels"]
    assert found == 156


def test_static_cells_mark_beta_as_not_applicable(cells):
    for cell in cells:
        if cell["method"] != "aewma":
            assert not cell["beta_applicable"]
            assert cell["beta_mode"] == "raw"
        if cell["schedule"] is None:
            assert not cell["gamma_applicable"]


def test_identity_stress_and_named_audit_are_registered(cells):
    lowest = []
    for cell in cells:
        if cell["overrides"].get("identity_policy") == "lowest":
            lowest.append(cell["experiment"])
    for experiment in ["E1", "E2", "E6"]:
        assert experiment in lowest
    named = []
    for cell in cells:
        if "AUDIT-A29-NAMED" in cell["labels"]:
            named.append(cell)
    assert len(named) == 1
    assert named[0]["audit_exact"]
    assert named[0]["method"] == "aewma"
    assert named[0]["beta_mode"] == "raw"
    assert named[0]["trials"] == 30


def test_e5_attacker_counts(cells):
    counts = {}
    for cell in cells:
        if cell["experiment"] == "E5":
            key = str(cell["overrides"]["N"]) + ":" + str(cell["overrides"]["n_attackers"])
            counts[key] = cell["labels"]
    for key in ["10:2", "20:3", "50:8", "100:15"]:
        assert "PRIMARY-BY-PROVENANCE" in counts[key]
    assert "SENSITIVITY" in counts["10:1"]
    assert "SENSITIVITY" in counts["50:7"]
    assert "EXTENSION" in counts["40:6"]
    assert "EXTENSION" in counts["60:9"]


def test_stages_gate_the_experiments(cells):
    for cell in cells:
        assert cell["stage"] == registry.STAGES[cell["experiment"]]
    for cell in registry.smoke_cells():
        assert cell["stage"] == "smoke"
        assert cell["seed_start"] >= 90000
