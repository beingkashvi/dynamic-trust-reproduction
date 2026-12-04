ENGINE = {"fast": True}


def default_params():
    params = {}
    params["N"] = 20
    params["n_attackers"] = 3
    params["alpha_base"] = 0.8
    params["beta"] = 1.0
    params["tau"] = 0.4
    params["T_switch"] = 100
    params["T"] = 140
    params["sigma_noise"] = 0.02
    params["delta"] = 3.0
    params["ground_truth_mean"] = 2000.0
    params["ground_truth_std"] = 5.0
    params["trust_target"] = 0.9
    params["theta_multiplier"] = 3.0
    params["static_mode"] = "mean"
    params["sigma_mode"] = "raw"
    params["sigma_calm"] = None
    params["remove_slashed"] = False
    params["heterogeneous_noise"] = False
    params["initial_stake"] = 1.0
    params["K"] = None
    params["theta"] = None
    params["lambda_penalty"] = None
    params["calibration_seed"] = 1000
    params["gamma_mode"] = "std"
    params["trust_reference"] = "consensus"
    params["K_by_method"] = None
    params["carry_forward_rounds"] = 3
    params["spec_profile"] = "historical_v1"
    params["mis_solver"] = "greedy"
    params["trust_average"] = "self_excluded"
    params["check_invariants"] = False
    return params


PROFILES = {}
PROFILES["historical_v1"] = {
    "overrides": {},
    "description": "baseline-v1 exactly: greedy MIS (D3), self-excluded averaging with all-node fallback (D5), static time-averaged weights (D2 mean), gamma multiplies the std (D7 prose), raw sigma (D6)",
}
PROFILES["paper_literal"] = {
    "overrides": {
        "spec_profile": "paper_literal",
        "mis_solver": "exact",
        "trust_average": "literal",
        "static_mode": "raw",
        "gamma_mode": "variance",
        "sigma_mode": "raw",
        "remove_slashed": False,
        "trust_reference": "consensus",
        "K_by_method": None,
    },
    "description": "equations as written: exact maximum independent set (Def. 2), Eq. 1 with denominator |C_t| and w_ii = 0, Eq. 2 raw cumulative sums for static, Eq. 5 gamma multiplies the variance, Eq. 10 raw population sigma, no removal (Algorithm 1)",
}
PROFILES["paper_prose_gamma"] = {
    "overrides": {
        "spec_profile": "paper_prose_gamma",
        "mis_solver": "exact",
        "trust_average": "literal",
        "static_mode": "raw",
        "gamma_mode": "std",
        "sigma_mode": "raw",
        "remove_slashed": False,
        "trust_reference": "consensus",
        "K_by_method": None,
    },
    "description": "paper_literal except gamma multiplies the standard deviation, as the prose of Sec. 7.1 says (the only element where the paper itself gives two readings)",
}

PROFILE_ASSUMPTIONS = [
    "K: not given by the paper; calibrated so calm honest trust is 0.9 (D1)",
    "theta: not given; 3 x mu from the same calm run (D4)",
    "lambda: not given; 1 / K (D10)",
    "initial stake: not given; 1.0",
    "delta, sigma_noise, ground truth: not given; 3.0, 0.02, N(2000, 5) (D8)",
    "MIS tie-break: not given; lexicographically smallest node list among maximum sets",
    "rounds start at 0; attack from round T_switch = 100 (D9)",
]


def profile_params(name):
    if name not in PROFILES:
        raise ValueError("unknown spec_profile: " + str(name))
    params = default_params()
    overrides = PROFILES[name]["overrides"]
    for key in overrides:
        params[key] = overrides[key]
    params["spec_profile"] = name
    return params


def attacker_ids(params):
    attackers = []
    first = params["N"] - params["n_attackers"]
    for node in range(first, params["N"]):
        attackers.append(node)
    return attackers
