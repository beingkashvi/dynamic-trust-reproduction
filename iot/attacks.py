import math

import numpy as np

KINDS = ["bias", "drift", "on_off", "collusion"]
EVENTS = ["common_mode", "gradient", "noise_burst"]


def is_on(spec, elapsed):
    if elapsed < 0:
        return False
    if spec["kind"] == "on_off":
        period = spec["k"] + spec["m"]
        return elapsed % period < spec["k"]
    return True


def attack_offset(spec, elapsed):
    kind = spec["kind"]
    if kind == "bias" or kind == "collusion":
        return spec["delta"]
    if kind == "drift":
        if spec["rate"] < 0:
            raise ValueError("drift rate must be >= 0")
        return spec["rate"] * elapsed
    if kind == "on_off":
        if is_on(spec, elapsed):
            return spec["delta"]
        return 0.0
    raise ValueError("unknown attack kind: " + str(kind))


def apply_attack(reports, available, attackers, start, spec):
    attacked = reports.copy()
    T = reports.shape[0]
    sign = spec.get("sign", 1.0)
    for t in range(start, T):
        offset = sign * attack_offset(spec, t - start)
        if offset == 0.0:
            continue
        for node in attackers:
            if available[t, node]:
                attacked[t, node] = attacked[t, node] + offset
    return attacked


def event_offsets(spec, positions, rng):
    n = positions.shape[0]
    rounds = spec["rounds"]
    offsets = np.zeros((rounds, n))
    kind = spec["kind"]
    if kind == "common_mode":
        offsets[:, :] = spec["size"]
        return {"offsets": offsets, "point": None}
    if kind == "gradient":
        low = np.min(positions, axis=0)
        high = np.max(positions, axis=0)
        point = [float(rng.uniform(low[0], high[0])), float(rng.uniform(low[1], high[1]))]
        distances = np.zeros(n)
        for node in range(n):
            distances[node] = math.sqrt((positions[node][0] - point[0]) ** 2 + (positions[node][1] - point[1]) ** 2)
        d_max = float(np.max(distances))
        for node in range(n):
            offsets[:, node] = spec["size"] * (1.0 - distances[node] / d_max)
        return {"offsets": offsets, "point": point}
    if kind == "noise_burst":
        offsets = rng.normal(0.0, spec["size"], size=(rounds, n))
        return {"offsets": offsets, "point": None}
    raise ValueError("unknown event kind: " + str(kind))


def apply_event(reports, available, start, offsets):
    changed = reports.copy()
    for step in range(offsets.shape[0]):
        t = start + step
        if t >= reports.shape[0]:
            break
        for node in range(reports.shape[1]):
            if available[t, node]:
                changed[t, node] = changed[t, node] + offsets[step, node]
    return changed
