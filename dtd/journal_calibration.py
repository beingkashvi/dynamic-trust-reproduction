import numpy as np

from dtd import core
from dtd.journal_config import validate
from dtd.journal_reports import generate_reports


def calibration_params(params):
    calm = dict(params)
    for key in ["sigma_normal", "mu_d", "theta", "calibration"]:
        if key in calm:
            del calm[key]
    calm["attacker_state"] = "none"
    calm["T"] = params["sigma_normal_rounds"]
    calm["first_malicious_round"] = calm["T"]
    return calm


def summarise_sigmas(sigmas, statistic):
    if statistic == "median":
        return float(np.median(np.asarray(sigmas)))
    if statistic == "mean":
        return float(np.mean(np.asarray(sigmas)))
    raise ValueError("unknown sigma_normal_statistic: " + str(statistic))


def mean_pairwise_disagreement(reports):
    total = 0.0
    count = 0
    n = reports.shape[1]
    for t in range(reports.shape[0]):
        for i in range(n):
            for j in range(i + 1, n):
                total = total + abs(reports[t, i] - reports[t, j])
                count = count + 1
    return total / count


def calibrate(params):
    validate(params, False)
    calm = calibration_params(params)
    generated = generate_reports(calm, params["calibration_seed"], None)
    reports = generated["reports"]
    sigmas = []
    for t in range(reports.shape[0]):
        sigmas.append(core.compute_volatility(reports[t]))
    calibrated = dict(params)
    calibrated["sigma_normal"] = summarise_sigmas(sigmas, params["sigma_normal_statistic"])
    calibrated["mu_d"] = float(mean_pairwise_disagreement(reports))
    calibrated["theta"] = params["theta_multiplier"] * calibrated["mu_d"]
    provenance = {}
    provenance["source"] = "independent calm run (A-02): N honest nodes, gamma 1, no attackers"
    provenance["seed"] = params["calibration_seed"]
    provenance["rounds"] = params["sigma_normal_rounds"]
    provenance["statistic"] = params["sigma_normal_statistic"]
    provenance["N"] = params["N"]
    provenance["report_hash"] = generated["report_hash"]
    calibrated["calibration"] = provenance
    validate(calibrated, True)
    return calibrated
