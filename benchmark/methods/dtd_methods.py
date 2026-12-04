import math

import numpy as np

from dtd import core
from dtd.simulation import consensus_selection, consensus_set_among, penalty_rate, select_nodes, trust_reference_set, trust_scale
from iot.calibrate_real import calibrate_real, iot_params

VARIANTS = {
    "dtd_aewma_raw": {"method": "aewma", "sigma_mode": "raw"},
    "dtd_aewma_norm": {"method": "aewma", "sigma_mode": "normalized"},
    "dtd_static_mean": {"method": "static", "sigma_mode": "raw"},
    "dtd_v2_aewma_raw": {"method": "aewma", "sigma_mode": "raw", "mis_solver": "exact", "trust_average": "literal", "spec_profile": "paper_literal"},
    "dtd_v2_aewma_norm": {"method": "aewma", "sigma_mode": "normalized", "mis_solver": "exact", "trust_average": "literal", "spec_profile": "paper_literal"},
    "dtd_v2_static_mean": {"method": "static", "sigma_mode": "raw", "static_mode": "mean", "mis_solver": "exact", "trust_average": "literal", "spec_profile": "paper_literal"},
    "dtd_v2_static_raw": {"method": "static", "sigma_mode": "raw", "static_mode": "raw", "mis_solver": "exact", "trust_average": "literal", "spec_profile": "paper_literal"},
}

V2_KEYS = ["mis_solver", "trust_average", "static_mode", "spec_profile"]


class DtdMethod:
    def __init__(self, name, options):
        self.name = name
        self.variant = VARIANTS[name]
        self.trust_target = options.get("trust_target", 0.9)
        self.params = None

    def calibrate(self, train_reports, train_available):
        dataset = {"reports": train_reports, "available": train_available, "training_rounds": train_reports.shape[0]}
        calibration = calibrate_real(dataset)
        params = iot_params(calibration, dataset, self.variant["sigma_mode"])
        params["trust_target"] = self.trust_target
        params["K"] = calibration["mu"] / (-math.log(self.trust_target))
        params["lambda_penalty"] = 1.0 / params["K"]
        for key in V2_KEYS:
            if key in self.variant:
                params[key] = self.variant[key]
        self.params = params
        self.calibration = calibration
        n = train_reports.shape[1]
        self.n = n
        self.K = trust_scale(params, self.variant["method"])
        self.lambda_penalty = penalty_rate(params, self.variant["method"])
        self.weights = np.zeros((n, n))
        self.sums = np.zeros((n, n))
        self.pair_rounds = np.zeros((n, n))
        self.stake = np.full(n, params["initial_stake"])
        self.active = np.ones(n, dtype=bool)
        self.scores = np.ones(n)
        self.last_value = np.full(n, np.nan)
        self.missing_run = np.zeros(n, dtype=int)
        self.seen = np.zeros(n, dtype=bool)

    def observe(self, reports_t, available_t):
        has_data = np.zeros(self.n, dtype=bool)
        for node in range(self.n):
            if available_t[node]:
                self.last_value[node] = reports_t[node]
                self.missing_run[node] = 0
                self.seen[node] = True
            else:
                self.missing_run[node] = self.missing_run[node] + 1
            if self.seen[node] and self.missing_run[node] <= self.params["carry_forward_rounds"]:
                has_data[node] = True
        return {"values": self.last_value.copy(), "has_data": has_data}

    def step(self, reports_t, available_t):
        params = self.params
        observed = self.observe(reports_t, available_t)
        round_reports = observed["values"]
        has_data = observed["has_data"]

        active_nodes = []
        for node in range(self.n):
            if self.active[node] and has_data[node]:
                active_nodes.append(node)
        if len(active_nodes) == 0:
            sigma = 0.0
        else:
            sigma = core.compute_volatility(select_nodes(round_reports, active_nodes))
        alpha = core.compute_alpha(core.effective_sigma(sigma, params), params["alpha_base"], params["beta"])

        if self.variant["method"] == "aewma":
            updated = core.update_aewma_weights(self.weights, round_reports, alpha)
            self.weights = core.keep_present_pairs(self.weights, updated, has_data)
            trust_weights = self.weights
        else:
            updated = core.update_static_sums(self.sums, round_reports)
            self.sums = core.keep_present_pairs(self.sums, updated, has_data)
            self.pair_rounds = core.keep_present_pairs(self.pair_rounds, self.pair_rounds + 1.0, has_data)
            trust_weights = core.static_pair_weights(self.sums, self.pair_rounds, params["static_mode"])

        conflict = core.build_conflict_matrix(trust_weights, params["theta"])
        if params["mis_solver"] == "greedy":
            consensus_set = consensus_set_among(conflict, active_nodes)
        else:
            consensus_set = consensus_selection(conflict, active_nodes, params["mis_solver"])["nodes"]
        reference = trust_reference_set(params, consensus_set, self.n)
        if params["trust_average"] == "self_excluded":
            averages = core.average_weights(trust_weights, reference)
        else:
            averages = core.trust_averages(trust_weights, reference, params["trust_average"])
        new_scores = np.exp(-averages / self.K)
        defined = len(reference) > 0 or params["trust_average"] == "self_excluded"

        flagged = np.zeros(self.n, dtype=bool)
        for node in range(self.n):
            if not has_data[node] or not defined:
                continue
            self.scores[node] = new_scores[node]
            if self.scores[node] < params["tau"]:
                flagged[node] = True
                penalty = core.compute_penalty(self.stake[node], averages[node], self.lambda_penalty)
                self.stake[node] = self.stake[node] - penalty
                if params["remove_slashed"]:
                    self.active[node] = False

        if len(consensus_set) == 0:
            consensus = float("nan")
        else:
            consensus = core.consensus_value(round_reports, consensus_set)

        output = {}
        output["trust"] = self.scores.copy()
        output["flagged"] = flagged
        output["consensus_set"] = consensus_set
        output["consensus"] = consensus
        output["stake"] = self.stake.copy()
        output["alpha"] = alpha
        output["sigma"] = sigma
        return output
