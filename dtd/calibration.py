import math

import numpy as np

from dtd import core
from dtd.simulation import generate_reports, make_noise_scales


def mean_upper_triangle(weights):
    n = weights.shape[0]
    total = 0.0
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            total = total + weights[i, j]
            count = count + 1
    return total / count


def calibrate(params):
    rng = np.random.default_rng(params["calibration_seed"])
    n = params["N"]
    T = params["T"]
    window_start = T // 2

    noise_scales = make_noise_scales(rng, params)
    weights = np.zeros((n, n))
    window_means = []
    window_sigmas = []

    for t in range(T):
        ground_truth = rng.normal(params["ground_truth_mean"], params["ground_truth_std"])
        reports = generate_reports(rng, params, t, ground_truth, 1.0, False, noise_scales)
        sigma = core.compute_volatility(reports)
        alpha = core.compute_alpha(sigma, params["alpha_base"], params["beta"])
        weights = core.update_aewma_weights(weights, reports, alpha)
        if t >= window_start:
            window_means.append(mean_upper_triangle(weights))
            window_sigmas.append(sigma)

    mu = float(np.mean(window_means))
    K = mu / (-math.log(params["trust_target"]))

    calibrated = dict(params)
    calibrated["mu"] = mu
    calibrated["K"] = K
    calibrated["theta"] = params["theta_multiplier"] * mu
    calibrated["lambda_penalty"] = 1.0 / K
    calibrated["sigma_calm"] = float(np.mean(window_sigmas))
    return calibrated
