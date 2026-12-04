import hashlib
import math

import numpy as np

from dtd.journal_config import validate

STREAMS = ["truth", "honest_noise", "attack_noise", "identity"]


def stream_generators(seed):
    sequence = np.random.SeedSequence(seed)
    children = sequence.spawn(len(STREAMS))
    generators = {}
    for position in range(len(STREAMS)):
        generators[STREAMS[position]] = np.random.default_rng(children[position])
    return generators


def designated_attackers(params, generator):
    if params["attacker_state"] == "none":
        return []
    n = params["N"]
    count = params["n_attackers"]
    chosen = []
    if params["identity_policy"] == "highest":
        for node in range(n - count, n):
            chosen.append(node)
    elif params["identity_policy"] == "lowest":
        for node in range(count):
            chosen.append(node)
    else:
        drawn = generator.choice(n, size=count, replace=False)
        for node in drawn:
            chosen.append(int(node))
    chosen.sort()
    return chosen


def gamma_multiplier(gamma, mode):
    if mode == "variance":
        return math.sqrt(gamma)
    if mode == "std":
        return float(gamma)
    raise ValueError("unknown gamma_mode: " + str(mode))


SCHEDULE_KEYS = ["start", "end", "gamma"]


def is_integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def validate_schedule(params, schedule):
    if schedule is None:
        return
    if not isinstance(schedule, dict):
        raise ValueError("volatility schedule must be a dict with keys start, end, gamma")
    for key in schedule:
        if key not in SCHEDULE_KEYS:
            raise ValueError("unknown volatility schedule key: " + str(key))
    for key in SCHEDULE_KEYS:
        if key not in schedule:
            raise ValueError("volatility schedule is missing: " + key)
    if not is_integer(schedule["start"]) or not is_integer(schedule["end"]):
        raise ValueError("volatility schedule start and end must be integers")
    gamma = schedule["gamma"]
    if isinstance(gamma, bool) or not isinstance(gamma, (int, float)) or not math.isfinite(gamma) or gamma <= 0:
        raise ValueError("volatility schedule gamma must be a finite positive number")
    if schedule["start"] < 0 or schedule["end"] > params["T"] - 1:
        raise ValueError("volatility schedule must lie inside rounds 0.." + str(params["T"] - 1))
    if schedule["start"] > schedule["end"]:
        raise ValueError("volatility schedule start must not exceed end")


def volatility_factors(params, schedule):
    validate_schedule(params, schedule)
    factors = np.ones(params["T"])
    if schedule is None:
        return factors
    multiplier = gamma_multiplier(schedule["gamma"], params["gamma_mode"])
    for round_index in range(schedule["start"], schedule["end"] + 1):
        factors[round_index] = multiplier
    return factors


def report_hash(reports):
    values = np.ascontiguousarray(np.asarray(reports, dtype=np.float64))
    return hashlib.sha256(values.tobytes()).hexdigest()


def generate_reports(params, seed, schedule):
    validate(params, False)
    generators = stream_generators(seed)
    T = params["T"]
    n = params["N"]
    truth = generators["truth"].normal(params["truth_mean"], params["truth_sd"], size=T)
    honest_z = generators["honest_noise"].standard_normal((T, n))
    attack_z = generators["attack_noise"].standard_normal((T, n))
    attackers = designated_attackers(params, generators["identity"])
    factors = volatility_factors(params, schedule)
    reports = np.zeros((T, n))
    malicious = np.zeros((T, n), dtype=bool)
    for t in range(T):
        for node in range(n):
            attacking = params["attacker_state"] == "active" and node in attackers and t >= params["first_malicious_round"]
            if attacking:
                value = truth[t] + params["delta"]
                if params["attack_noise"] == "honest_noise":
                    value = value + params["sigma_noise"] * attack_z[t, node]
                reports[t, node] = value
                malicious[t, node] = True
            else:
                reports[t, node] = truth[t] + params["sigma_noise"] * factors[t] * honest_z[t, node]
    honest = []
    for node in range(n):
        if node not in attackers:
            honest.append(node)
    result = {}
    result["reports"] = reports
    result["truth"] = truth
    result["malicious"] = malicious
    result["designated"] = attackers
    result["honest"] = honest
    result["factors"] = factors
    result["seed"] = seed
    result["schedule"] = schedule
    result["report_hash"] = report_hash(reports)
    return result
