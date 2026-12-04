RUNS = 50
RUNS_E3 = 30

ALL_EXPERIMENTS = ["e1", "e2", "e3", "e4d", "e6"]


def add(ablations, ablation, config, overrides, recalibrate, experiments, description):
    entry = {}
    entry["ablation"] = ablation
    entry["config"] = config
    entry["overrides"] = overrides
    entry["recalibrate"] = recalibrate
    entry["experiments"] = experiments
    entry["description"] = description
    ablations.append(entry)


def ablation_list():
    ablations = []
    add(ablations, "default", "default", {}, False, ALL_EXPERIMENTS,
        "D1-D15 and P1/P2 defaults, rerun with R = 50 through the Phase 3 path")
    add(ablations, "A1", "gamma_variance", {"gamma_mode": "variance"}, False, ["e2", "e3"],
        "D7: gamma multiplies the variance (std x sqrt(gamma))")
    add(ablations, "A2", "sigma_normalized", {"sigma_mode": "normalized"}, False, ALL_EXPERIMENTS,
        "D6: sigma_t divided by sigma_calm before computing alpha")
    for multiplier in [2, 5, 10]:
        add(ablations, "A3", "theta_x" + str(multiplier), {"theta_multiplier": float(multiplier)}, False, ["e1", "e2", "e3"],
            "D4: theta = " + str(multiplier) + " x mu")
    add(ablations, "A4", "trust_all", {"trust_reference": "all"}, False, ["e1", "e2", "e3"],
        "D5/D3: trust averaged over all other nodes; MIS still used for consensus")
    for target in [0.8, 0.95]:
        add(ablations, "A5a", "target_" + str(target), {"trust_target": target}, True, ["e1", "e2"],
            "D1: calm trust target " + str(target) + " (recalibrated K)")
    add(ablations, "A5b", "authors_K", {"K_by_method": {"aewma": 0.47, "static": 30.0}, "static_mode": "raw"}, False, ["e1", "e2", "e6"],
        "D1: authors' per-method K (0.47 / 30) with static raw sums; not a fair comparison")
    add(ablations, "A6", "static_raw", {"static_mode": "raw"}, False, ["e1", "e2"],
        "D2: literal Eq. 2 cumulative sums with the shared K")
    add(ablations, "A7", "heterogeneous", {"heterogeneous_noise": True}, True, ["e1", "e2"],
        "D14: per-node noise scale in [0.5, 2.0] (recalibrated K and theta)")
    add(ablations, "A8", "remove_slashed", {"remove_slashed": True}, False, ["e2", "e3"],
        "D11: flagged nodes removed from sigma, MIS and consensus")
    for delta in [0.1, 0.3, 1.0]:
        add(ablations, "A9", "delta_" + str(delta), {"delta": delta}, False, ["e1", "e4d", "e6"],
            "D8: attack magnitude delta = " + str(delta))
    add(ablations, "A11", "variance_normalized", {"gamma_mode": "variance", "sigma_mode": "normalized"}, False, ALL_EXPERIMENTS,
        "Paper-favourable reading: A1 + A2 combined; no other change")
    return ablations


def ablation_ids():
    ids = []
    for entry in ablation_list():
        if entry["ablation"] not in ids:
            ids.append(entry["ablation"])
    return ids
