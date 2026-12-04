PY ?= .venv/bin/python
PROFILE ?= paper_literal
SMOKE_TESTS = tests/test_core.py tests/test_mis.py tests/test_graph_spec.py tests/test_trust_spec.py tests/test_algorithm_round.py tests/test_metrics_contract.py tests/test_verdicts.py tests/test_verdicts_v2.py tests/test_v2_runner.py tests/test_theorem2_counterexample.py tests/test_simulation.py

.PHONY: install test smoke frozen phase1 phase2 phase3 phase4 benchmark v2 v2-summary theory sensitivity audit coverage frozen-v2 test-published

install:
	uv venv .venv --python 3.13
	uv pip install --python $(PY) -r requirements.txt

test:
	$(PY) -m pytest -q

smoke:
	$(PY) -m pytest -q $(SMOKE_TESTS)

frozen:
	$(PY) -m pytest -q tests/test_frozen.py tests/test_frozen_v2.py

phase1:
	$(PY) run_phase1.py

phase2:
	$(PY) experiments/run_all.py

phase3:
	$(PY) experiments/ablations/run_ablations.py
	$(PY) experiments/ablations/summarize_ablations.py
	$(PY) experiments/ablations/make_ablation_figures.py

phase4:
	$(PY) iot/run_all.py

benchmark:
	$(PY) benchmark/run_benchmark.py
	$(PY) benchmark/run_benchmark.py --scope=operating
	$(PY) benchmark/scorecard.py
	$(PY) benchmark/operating_curves.py

v2:
	$(PY) experiments/v2/run_v2.py --profile=$(PROFILE)

v2-summary:
	$(PY) experiments/v2/summarize_v2.py
	$(PY) experiments/v2/figures_v2.py

theory:
	$(PY) theory/run_theory.py
	$(PY) theory/summarize_theory.py

sensitivity:
	$(PY) experiments/v2/sensitivity.py

coverage:
	$(PY) -I audit/coverage_table.py

audit:
	$(PY) -I audit/recompute_stats.py
	$(PY) -I audit/mutation_check.py
	$(PY) audit/make_manifest.py

frozen-v2:
	$(PY) baseline/make_frozen_v2.py

test-published:
	$(PY) -m pytest -q tests/published
