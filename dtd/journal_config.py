import hashlib
import json
import math

PDF_SHA256 = "7d9b05be7edc2aacfc26b7a6fec787ba08b634296cbdf96b77532c7182a0c7de"
CODE_VERSION = "journal-1.0"
REGISTER_VERSION = "frozen v1 (FREEZE_LOG.md F1)"

PUBLISHED = {}
PUBLISHED["N"] = {"value": 20, "source": "Table 3, p. 11"}
PUBLISHED["n_attackers"] = {"value": 3, "source": "Table 3, p. 11"}
PUBLISHED["alpha_base"] = {"value": 0.8, "source": "Table 3, p. 11"}
PUBLISHED["beta_value"] = {"value": 1.0, "source": "Table 3, p. 11 (beta) and Eq. 12, p. 7 (beta*); which one is set by beta_mode (A-01)"}
PUBLISHED["tau"] = {"value": 0.4, "source": "Table 3, p. 11"}
PUBLISHED["sigma_noise"] = {"value": 0.052, "source": "Table 3, p. 11"}
PUBLISHED["delta"] = {"value": 3.0, "source": "Table 3, p. 11"}
PUBLISHED["K_aewma"] = {"value": 1.19, "source": "Table 3, p. 11"}
PUBLISHED["K_static"] = {"value": 31.5, "source": "Table 3, p. 11"}
PUBLISHED["first_malicious_round"] = {"value": 100, "source": "Table 3, p. 11 (attack start round 100); 0-based round index per A-09"}
PUBLISHED["T"] = {"value": 140, "source": "Table 3, p. 11"}

PUBLISHED_RUNS = {}
PUBLISHED_RUNS["main"] = {"value": 100, "source": "Table 3, p. 11"}
PUBLISHED_RUNS["e3"] = {"value": 100, "source": "Sec. 7.3, p. 12 and Fig. 5"}
PUBLISHED_RUNS["e4_per_cell"] = {"value": 50, "source": "Sec. 7.4, p. 13"}
PUBLISHED_RUNS["e5_per_size"] = {"value": 50, "source": "Sec. 7.4, p. 14"}

ASSUMED = {}
ASSUMED["beta_mode"] = {"value": "raw", "assumption": "A-01 (two co-equal readings; set by the profile)"}
ASSUMED["gamma_mode"] = {"value": "variance", "assumption": "A-03 (two readings; set by the profile)"}
ASSUMED["calibration_source"] = {"value": "independent", "assumption": "A-02"}
ASSUMED["sigma_normal_rounds"] = {"value": 30, "assumption": "A-02"}
ASSUMED["sigma_normal_statistic"] = {"value": "median", "assumption": "A-02 (median is PUBLISHED, Sec. 4.1.1)"}
ASSUMED["calibration_seed"] = {"value": 900000, "assumption": "A-02, A-16"}
ASSUMED["theta_policy"] = {"value": "shared", "assumption": "A-04"}
ASSUMED["theta_multiplier"] = {"value": 3.0, "assumption": "A-04"}
ASSUMED["mis_solver"] = {"value": "greedy", "assumption": "A-05 (greedy is PUBLISHED, Sec. 4.3)"}
ASSUMED["trust_average"] = {"value": "literal", "assumption": "A-06 (formula PUBLISHED, Eq. 1)"}
ASSUMED["attack_noise"] = {"value": "none", "assumption": "A-10"}
ASSUMED["truth_mean"] = {"value": 2000.0, "assumption": "A-11 (synthetic surrogate)"}
ASSUMED["truth_sd"] = {"value": 5.0, "assumption": "A-11 (synthetic surrogate)"}
ASSUMED["attacker_state"] = {"value": "active", "assumption": "A-13"}
ASSUMED["identity_policy"] = {"value": "highest", "assumption": "A-28"}
ASSUMED["initial_stake"] = {"value": 1.0, "assumption": "A-15"}
ASSUMED["lambda_rule"] = {"value": "inverse_k", "assumption": "A-15"}
ASSUMED["slash_policy"] = {"value": "repeat", "assumption": "A-15"}

CALIBRATED_KEYS = ["sigma_normal", "mu_d", "theta", "calibration"]

ENUMS = {}
ENUMS["beta_mode"] = ["raw", "normalized"]
ENUMS["gamma_mode"] = ["variance", "std"]
ENUMS["calibration_source"] = ["independent", "trial_prefix"]
ENUMS["sigma_normal_statistic"] = ["median", "mean"]
ENUMS["theta_policy"] = ["shared", "k_scaled", "horizon_scaled"]
ENUMS["mis_solver"] = ["greedy", "exact"]
ENUMS["trust_average"] = ["literal", "self_excluded"]
ENUMS["attack_noise"] = ["none", "honest_noise"]
ENUMS["attacker_state"] = ["active", "dormant", "none"]
ENUMS["identity_policy"] = ["highest", "random", "lowest"]
ENUMS["lambda_rule"] = ["inverse_k", "unit"]
ENUMS["slash_policy"] = ["repeat", "once"]

INTEGER_KEYS = ["N", "n_attackers", "T", "first_malicious_round", "sigma_normal_rounds", "calibration_seed"]

PROFILES = {}
PROFILES["journal_raw_beta__variance_gamma"] = {"beta_mode": "raw", "gamma_mode": "variance"}
PROFILES["journal_raw_beta__std_gamma"] = {"beta_mode": "raw", "gamma_mode": "std"}
PROFILES["journal_normalized_beta__variance_gamma"] = {"beta_mode": "normalized", "gamma_mode": "variance"}
PROFILES["journal_normalized_beta__std_gamma"] = {"beta_mode": "normalized", "gamma_mode": "std"}

METHODS = {}
METHODS["aewma"] = {"label": "AEWMA, Eq. 9 (PUBLISHED)", "K_key": "K_aewma"}
METHODS["static"] = {"label": "Static cumulative, Eq. 2 (PUBLISHED comparator)", "K_key": "K_static"}
METHODS["static_time_averaged"] = {"label": "DIAGNOSTIC - NOT THE PAPER'S DEFINED CONFIGURATION: time-averaged static with K_aewma (A-17)", "K_key": "K_aewma"}

TEXTUAL_ANCHORS = {"E2": "std", "E3": "variance", "E4": "std", "E5": "std"}


def known_keys():
    keys = []
    for key in PUBLISHED:
        keys.append(key)
    for key in ASSUMED:
        keys.append(key)
    for key in CALIBRATED_KEYS:
        keys.append(key)
    return keys


def base_params():
    params = {}
    for key in PUBLISHED:
        params[key] = PUBLISHED[key]["value"]
    for key in ASSUMED:
        params[key] = ASSUMED[key]["value"]
    return params


def journal_params(profile, overrides):
    if profile not in PROFILES:
        raise ValueError("unknown journal profile: " + str(profile))
    params = base_params()
    for key in PROFILES[profile]:
        params[key] = PROFILES[profile][key]
    if overrides is not None:
        allowed = known_keys()
        for key in overrides:
            if key not in allowed:
                raise ValueError("unknown configuration key: " + str(key))
            params[key] = overrides[key]
    validate(params, False)
    return params


def is_number(value):
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(params, require_calibration):
    allowed = known_keys()
    for key in params:
        require(key in allowed, "unknown configuration key: " + str(key))
    for key in PUBLISHED:
        require(key in params, "missing configuration key: " + key)
    for key in ASSUMED:
        require(key in params, "missing configuration key: " + key)
    for key in ENUMS:
        require(params[key] in ENUMS[key], key + " must be one of " + str(ENUMS[key]) + ", got " + str(params[key]))
    for key in INTEGER_KEYS:
        require(isinstance(params[key], int) and not isinstance(params[key], bool), key + " must be an integer")
    for key in ["alpha_base", "beta_value", "tau", "sigma_noise", "delta", "K_aewma", "K_static", "theta_multiplier", "truth_mean", "truth_sd", "initial_stake"]:
        require(is_number(params[key]) and math.isfinite(params[key]), key + " must be a finite number")
    require(params["N"] >= 2, "N must be at least 2")
    require(params["n_attackers"] >= 0, "n_attackers must be nonnegative")
    if params["attacker_state"] != "none":
        require(params["N"] - params["n_attackers"] > params["n_attackers"], "honest majority |H| > |A| is required (Sec. 3.2)")
    require(0.0 < params["alpha_base"] <= 1.0, "alpha_base must be in (0, 1]")
    require(params["beta_value"] >= 0.0, "beta_value must be nonnegative")
    require(0.0 < params["tau"] < 1.0, "tau must be in (0, 1)")
    require(params["sigma_noise"] >= 0.0, "sigma_noise must be nonnegative")
    require(params["truth_sd"] >= 0.0, "truth_sd must be nonnegative")
    require(params["K_aewma"] > 0.0, "K_aewma must be positive")
    require(params["K_static"] > 0.0, "K_static must be positive")
    require(params["T"] >= 1, "T must be at least 1")
    require(0 <= params["first_malicious_round"] <= params["T"], "first_malicious_round must lie in [0, T]")
    require(params["theta_multiplier"] > 0.0, "theta_multiplier must be positive")
    require(params["sigma_normal_rounds"] >= 1, "sigma_normal_rounds must be at least 1")
    require(params["calibration_seed"] >= 0, "calibration_seed must be nonnegative")
    require(params["initial_stake"] > 0.0, "initial_stake must be positive")
    if require_calibration:
        for key in CALIBRATED_KEYS:
            require(key in params, "missing calibration: " + key + " (run dtd.journal_calibration.calibrate first)")
        require(is_number(params["theta"]) and params["theta"] > 0.0, "theta must be positive")
        require(is_number(params["mu_d"]) and params["mu_d"] >= 0.0, "mu_d must be nonnegative")
        if params["beta_mode"] == "normalized" and params["calibration_source"] == "independent":
            require(is_number(params["sigma_normal"]) and params["sigma_normal"] > 0.0, "sigma_normal must be positive under normalized beta")
    return params


def trust_scale(params, method):
    if method not in METHODS:
        raise ValueError("unknown method: " + str(method))
    return params[METHODS[method]["K_key"]]


def penalty_rate(params, method):
    if params["lambda_rule"] == "unit":
        return 1.0
    return 1.0 / trust_scale(params, method)


def theta_for(params, method, round_index):
    theta = params["theta"]
    if method != "static":
        return theta
    if params["theta_policy"] == "k_scaled":
        return theta * params["K_static"] / params["K_aewma"]
    if params["theta_policy"] == "horizon_scaled":
        return theta * (round_index + 1)
    return theta


def attackers_for_share(n, share, rule):
    if rule == "half_up":
        return int(math.floor(share * n + 0.5))
    if rule == "floor":
        return int(math.floor(share * n))
    raise ValueError("unknown rounding rule: " + str(rule))


def edge_count(n):
    return n * (n - 1) // 2


def config_hash(params):
    payload = {}
    for key in params:
        payload[key] = params[key]
    payload["pdf_sha256"] = PDF_SHA256
    payload["code_version"] = CODE_VERSION
    text = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def manifest():
    result = {}
    result["pdf_sha256"] = PDF_SHA256
    result["code_version"] = CODE_VERSION
    result["register_version"] = REGISTER_VERSION
    result["published"] = PUBLISHED
    result["published_runs"] = PUBLISHED_RUNS
    result["assumed"] = ASSUMED
    result["enums"] = ENUMS
    result["profiles"] = PROFILES
    result["methods"] = METHODS
    result["textual_anchors"] = TEXTUAL_ANCHORS
    return result
