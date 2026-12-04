import itertools
import math
from fractions import Fraction

from theory_published import model

ALPHA_BASE = 0.8
BETA_TABLE = 1.0
TAU = 0.4
SIGMA_NOISE = 0.052
DELTA = 3.0
K_AEWMA = 1.19
K_STATIC = 31.5
MU_D = model.mean_absolute_difference(SIGMA_NOISE)


def show(name, value):
    print("  " + name + " = " + str(value))


def heading(text):
    print("")
    print("== " + text + " ==")


def definition4():
    heading("D4 Eq. 3: relative sensitivity under literal Eq. 1 and Eq. 2 with fixed K")
    delta_change = DELTA
    result = {"rows": []}
    for t in [1, 10, 100, 1000, 10000]:
        before = model.trust_of(t * MU_D, K_STATIC)
        after = model.trust_of(t * MU_D + delta_change, K_STATIC)
        relative = (after - before) / before
        claimed = delta_change / (t * MU_D * K_STATIC)
        averaged_before = model.trust_of(MU_D, K_STATIC)
        averaged_after = model.trust_of((t * MU_D + delta_change) / t, K_STATIC)
        averaged = (averaged_after - averaged_before) / averaged_before
        scaled_k = t * MU_D * K_STATIC
        scaled = (model.trust_of(t * MU_D + delta_change, scaled_k) - model.trust_of(t * MU_D, scaled_k)) / model.trust_of(t * MU_D, scaled_k)
        result["rows"].append({"t": t, "relative": relative, "claimed": claimed, "averaged": averaged, "scaled": scaled})
        print("  t=" + str(t) + " literal " + format(relative, ".8f") + " | Eq.3 magnitude " + format(claimed, ".8f") + " | time-average " + format(averaged, ".8f") + " | K=t*mu*K " + format(scaled, ".8f"))
    result["constant"] = math.exp(-delta_change / K_STATIC) - 1.0
    show("exact literal value, the same for every t: exp(-Delta/K)-1", result["constant"])
    result["honest_flag_round"] = model.threshold_weight(K_STATIC, TAU) / MU_D
    show("round at which an honest node with weight t*mu crosses tau under fixed K", result["honest_flag_round"])
    return result


def equation4():
    heading("Eq. 4: lower bound on static detection delay, fixed K")
    target = model.threshold_weight(K_STATIC, TAU)
    result = {"target": target, "rows": []}
    for t in [100, 400]:
        w_adv = t * MU_D
        needed = (target - w_adv) / DELTA
        actual = model.cumulative_ttd(w_adv, DELTA, target)
        claimed = math.ceil(w_adv / (DELTA - MU_D))
        honest_flagged = w_adv > target
        result["rows"].append({"t": t, "w_adv": w_adv, "actual": actual, "claimed": claimed, "honest_flagged": honest_flagged})
        print("  T=" + str(t) + " w_adv " + format(w_adv, ".4f") + " actual delay " + str(actual) + " Eq.4 lower bound " + str(claimed) + " honest already flagged " + str(honest_flagged))
    heading("Static TtD against honest history, fixed K and K proportional to history")
    result["history"] = []
    for t in [50, 100, 200, 400]:
        fixed = model.cumulative_ttd(t * MU_D, DELTA, target)
        scaled_target = model.threshold_weight(K_STATIC * t / 100.0, TAU)
        scaled = model.cumulative_ttd(t * MU_D, DELTA, scaled_target)
        result["history"].append({"t": t, "fixed": fixed, "scaled": scaled})
        print("  T=" + str(t) + " TtD with K=31.5 fixed " + str(fixed) + " | with K=0.315*T " + str(scaled))
    return result


def property1():
    heading("P1 Eq. 6: right-hand side and the trust model it assumes")
    S0 = 0.94
    result = {"rows": []}
    for alpha in [0.8, 0.76, 0.386, 0.036]:
        rhs = math.log(TAU / S0) / math.log(1 - alpha)
        result["rows"].append({"alpha": alpha, "rhs": rhs})
        print("  alpha " + str(alpha) + " Eq.6 RHS without epsilon " + format(rhs, ".4f"))
    start = -K_AEWMA * math.log(S0)
    below = 1.0
    result["below_threshold_delta"] = below
    result["floor_trust"] = math.exp(-below / K_AEWMA)
    never = model.constant_alpha_ttd(below, start, 0.5, K_AEWMA, TAU, 100000)
    result["never"] = never
    show("threshold weight -K ln(tau)", model.threshold_weight(K_AEWMA, TAU))
    show("delta below it", below)
    show("trust floor exp(-delta/K), above tau", result["floor_trust"])
    show("TtD with delta below threshold", never)
    implied = S0 * (1 - 0.386)
    weight = start + 0.386 * (DELTA - start)
    actual = model.trust_of(weight, K_AEWMA)
    result["implied"] = implied
    result["actual"] = actual
    result["limit_actual"] = math.exp(-DELTA / K_AEWMA)
    show("Eq.6 implied trust after one round, S0*(1-alpha)", implied)
    show("Eq.1 with Eq.9 trust after one round", actual)
    show("Eq.1 limit as k grows (Eq.6 implies 0)", result["limit_actual"])
    return result


def property2():
    heading("P2 Eq. 7: the existential constant is vacuous on a bounded range")
    gamma_max = 5.0
    c = 1 + BETA_TABLE * gamma_max * SIGMA_NOISE
    holds = True
    for gamma in [1.0, 2.0, 3.0, 4.0, 5.0]:
        bound = c / (1 + BETA_TABLE * gamma * SIGMA_NOISE)
        print("  gamma " + str(gamma) + " bound with c=" + format(c, ".3f") + " is " + format(bound, ".4f") + "; a mechanism flagging everyone has FPR 1")
        if 1.0 > bound + 1e-12:
            holds = False
    result = {"c": c, "everyone_flagged_satisfies": holds, "rows": []}
    heading("P2 fixed c with unbounded gamma: two honest reports at +s and -s")
    for s in [1.0, 2.2, 10.0, 100.0, 10000.0]:
        alpha = model.alpha_of(s, ALPHA_BASE, BETA_TABLE)
        weight = alpha * 2 * s
        flagged = model.trust_of(weight, K_AEWMA) < TAU
        print("  s " + str(s) + " alpha " + format(alpha, ".6f") + " one-round weight " + format(weight, ".4f") + " flagged " + str(flagged))
        result["rows"].append({"s": s, "weight": weight, "flagged": flagged})
    result["limit_weight"] = 2 * ALPHA_BASE / BETA_TABLE
    show("limit of one-round weight 2*alpha_base/beta, above the threshold weight", result["limit_weight"])
    return result


def property3():
    heading("P3 Eq. 8: noise-free recovery holds; one later large honest deviation breaks a fixed R")
    w_pre = 0.0733
    E0 = 2.9
    alpha = ALPHA_BASE
    rounds = model.recovery_rounds(w_pre, E0, alpha, K_AEWMA, 0.01, 1000)
    show("noise-free constant-alpha recovery rounds", rounds)
    reports = [0.0, 0.0, 4.0]
    sigma = model.population_sigma(reports)
    step = model.alpha_of(sigma, ALPHA_BASE, BETA_TABLE)
    jump = step * (4.0 - w_pre)
    score = model.trust_of(w_pre + jump, K_AEWMA)
    show("one later honest report at distance 4: applied alpha", step)
    show("trust that round", score)
    show("distance from pre-event trust", abs(score - model.trust_of(w_pre, K_AEWMA)))
    return {"rounds": rounds, "distance": abs(score - model.trust_of(w_pre, K_AEWMA))}


def theorem1():
    heading("T1 two-point counterexample, exact fractions, N=2, alpha_base=4/5, beta=1")
    alpha_base = Fraction(4, 5)
    low = Fraction(1)
    high = Fraction(3)
    alpha_low = alpha_base / (1 + low / 2)
    alpha_high = alpha_base / (1 + high / 2)
    mean_d = (low + high) / 2
    mean_alpha = (alpha_low + alpha_high) / 2
    mean_product = (alpha_low * low + alpha_high * high) / 2
    limit = mean_product / mean_alpha
    show("d takes 1 or 3 with probability 1/2; sigma = d/2; mean disagreement", mean_d)
    show("alpha when d=1", alpha_low)
    show("alpha when d=3", alpha_high)
    show("E[alpha*d]", mean_product)
    show("E[alpha]", mean_alpha)
    show("stationary E[w] = E[alpha*d]/E[alpha]", limit)
    value = Fraction(0)
    for t in range(200):
        value = (1 - mean_alpha) * value + mean_product
    show("exact recursion after 200 rounds", float(value))
    gap = float(abs(value - limit))
    result = {"mean_d": mean_d, "limit": limit, "iterate": float(value), "gap": gap}
    enumerated = enumerate_expectation(alpha_low, alpha_high, low, high, 12)
    result["enumerated"] = enumerated
    show("direct enumeration of all 2^12 paths, E[w_12]", float(enumerated))
    show("recursion after 12 rounds", float(recursion(mean_alpha, mean_product, 12)))
    result["recursion_12"] = recursion(mean_alpha, mean_product, 12)

    heading("T1 finite-horizon unrolling: weights sum to 1 minus the initial-state weight")
    alphas = [Fraction(4, 5), Fraction(1, 2), Fraction(2, 5)]
    survive = Fraction(1)
    total = Fraction(0)
    for alpha in reversed(alphas):
        total = total + survive * alpha
        survive = survive * (1 - alpha)
    show("sum of the data weights after 3 rounds", total)
    show("initial-state weight omitted from Eq. 15", survive)
    result["weight_total"] = total
    result["initial_weight"] = survive

    heading("T1 no uniform alpha_min: third node at s*s, pair (0,1) constant disagreement 1")
    weight = 0.0
    product = 1.0
    for s in range(1, 200001):
        sigma = model.population_sigma([0.0, 1.0, float(s) * float(s)])
        alpha = model.alpha_of(sigma, ALPHA_BASE, BETA_TABLE)
        weight = (1 - alpha) * weight + alpha * 1.0
        product = product * (1 - alpha)
        if s in [1, 10, 1000, 200000]:
            print("  round " + str(s) + " alpha " + format(alpha, ".3e") + " w " + format(weight, ".6f") + " product " + format(product, ".6f"))
    result["frozen_weight"] = weight
    result["frozen_product"] = product
    show("tail of the summed alpha after round 200000 is at most", 0.8 / (0.47 * 200000))

    heading("T1 valid case: constant alpha, E[w_t] - mu = (1-alpha)^t (w_0 - mu), exact")
    alpha = Fraction(1, 2)
    expected = Fraction(0)
    mu = Fraction(2)
    start = Fraction(5)
    expected = start
    exact_ok = True
    for t in range(1, 21):
        expected = (1 - alpha) * expected + alpha * mu
        if expected - mu != (1 - alpha) ** t * (start - mu):
            exact_ok = False
    show("identity holds for t=1..20", exact_ok)
    result["constant_ok"] = exact_ok
    variance = constant_alpha_variance()
    result["variance"] = variance
    return result


def recursion(mean_alpha, mean_product, rounds):
    value = Fraction(0)
    for t in range(rounds):
        value = (1 - mean_alpha) * value + mean_product
    return value


def enumerate_expectation(alpha_low, alpha_high, low, high, rounds):
    total = Fraction(0)
    for path in itertools.product([0, 1], repeat=rounds):
        value = Fraction(0)
        for choice in path:
            if choice == 0:
                value = (1 - alpha_low) * value + alpha_low * low
            else:
                value = (1 - alpha_high) * value + alpha_high * high
        total = total + value
    return total / (2 ** rounds)


def constant_alpha_variance():
    heading("T1 'larger alpha, higher variance': stationary Var = alpha/(2-alpha) Var(d), constant alpha, independent d")
    rows = []
    for alpha in [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1)]:
        factor = alpha / (2 - alpha)
        rows.append(factor)
        print("  alpha " + str(alpha) + " factor " + str(factor))
    return rows


def theorem2():
    result = {}
    heading("T2(a) delta below the threshold weight is never detected; Eq. 16 is finite")
    target = model.threshold_weight(K_AEWMA, TAU)
    delta = 1.0
    reports = [0.0, 0.0, 0.0, 0.0, delta]
    sigma = model.population_sigma(reports)
    alpha = model.alpha_of(sigma, ALPHA_BASE, BETA_TABLE)
    rounds = []
    for t in range(2000):
        rounds.append(reports)
    history = model.simulate(rounds, "aewma", ALPHA_BASE, BETA_TABLE, K_AEWMA, 0.5, TAU)
    final = history[-1]["scores"][4]
    bound = model.eq16_bound(TAU, 0.0, K_AEWMA, delta, 0.0, alpha)
    show("threshold weight", target)
    show("alpha", alpha)
    show("Eq. 16 bound", bound)
    show("attacker flagged in 2000 rounds", model.first_flag_round(history, 4))
    show("attacker trust at round 2000", final)
    show("trust floor exp(-delta/K)", math.exp(-delta / K_AEWMA))
    result["low"] = {"bound": bound, "flag": model.first_flag_round(history, 4), "final": final}

    heading("T2(b) above the threshold: Eq. 16 understates TtD for constant alpha")
    delta = 1.1
    alpha = 0.8
    bound = model.eq16_bound(TAU, 0.0, K_AEWMA, delta, 0.0, alpha)
    actual = model.constant_alpha_ttd(delta, 0.0, alpha, K_AEWMA, TAU, 10000)
    weights = []
    weight = 0.0
    for k in range(1, 5):
        weight = (1 - alpha) * weight + alpha * delta
        weights.append(weight)
    show("delta, alpha", str(delta) + ", " + str(alpha))
    show("weights by round", weights)
    show("threshold weight", target)
    show("Eq. 16 bound", bound)
    show("true TtD", actual)
    result["small"] = {"bound": bound, "actual": actual}

    delta = DELTA
    sigma = model.population_sigma([0.0] * 17 + [delta] * 3)
    sigma_normal = SIGMA_NOISE
    alpha = model.alpha_of(sigma, ALPHA_BASE, 1.0 / sigma_normal)
    bound = model.eq16_bound(TAU, 0.0, K_AEWMA, delta, 0.0, alpha)
    actual = model.constant_alpha_ttd(delta, 0.0, alpha, K_AEWMA, TAU, 10000)
    show("paper delta=3, N=20, |A|=3, sigma_t", sigma)
    show("normalized beta*=1 with sigma_normal=sigma_noise=0.052 (Table 3), alpha", alpha)
    show("Eq. 16 bound", bound)
    show("true TtD, noise-free", actual)
    result["paper_delta"] = {"bound": bound, "actual": actual, "alpha": alpha}

    alpha = model.alpha_of(sigma, ALPHA_BASE, BETA_TABLE)
    bound = model.eq16_bound(TAU, 0.0, K_AEWMA, delta, 0.0, alpha)
    actual = model.constant_alpha_ttd(delta, 0.0, alpha, K_AEWMA, TAU, 10000)
    show("raw beta=1, alpha", alpha)
    show("Eq. 16 bound", bound)
    show("true TtD, noise-free", actual)
    result["paper_raw"] = {"bound": bound, "actual": actual, "alpha": alpha}

    heading("T2(c) proof step: increment is alpha*(delta - w), not at least alpha_min*delta")
    weight = 0.0
    alpha = 0.5
    increments = []
    for k in range(5):
        new_weight = (1 - alpha) * weight + alpha * DELTA
        increments.append(new_weight - weight)
        weight = new_weight
    show("increments with alpha=0.5, delta=3 (proof claims each is at least 1.5)", increments)
    result["increments"] = increments

    heading("T2(d) grid: constant alpha=alpha_min, w_pre=0: Eq. 16 is never above true TtD")
    grid = eq16_grid()
    show("cases", grid["cases"])
    show("true TtD below Eq. 16", grid["below"])
    show("equal", grid["equal"])
    show("true TtD above Eq. 16 (violations)", grid["above"])
    result["grid"] = grid

    heading("T2(e) volatility freeze: a second attacker inflates sigma_t")
    freeze = freeze_attack()
    result["freeze"] = freeze

    heading("T2(f) attackers-only consensus set: honest majority, large delta, never flagged")
    capture = capture_example()
    result["capture"] = capture

    heading("T2(g) corrected conditional bound holds on a grid and on adversarial sequences")
    corrected = corrected_grid()
    show("cases", corrected["cases"])
    show("violations", corrected["violations"])
    show("cases where the bound is exact", corrected["exact"])
    show("cases where the withdrawn ceiling form differs from the strict bound", corrected["ceiling_differs"])
    show("violations of the withdrawn ceiling form under the strict predicate", corrected["ceiling_violations"])
    result["corrected"] = corrected

    heading("T2(h) denominator: delta <= epsilon_bar leaves the bound undefined or negative")
    value = (-math.log(TAU) - 0.0) / ((0.05 - 0.0587) * 0.8 / K_AEWMA)
    show("Eq. 16 before ceil with delta 0.05, epsilon_bar 0.0587", value)
    result["negative"] = value

    heading("T2(i) history length does not enter, when the pre-attack weight is stationary")
    lengths = []
    for T in [10, 100, 10000]:
        weight = 0.0
        for t in range(T):
            weight = (1 - 0.8) * weight + 0.8 * 0.0587
        lengths.append(model.constant_alpha_ttd(DELTA, weight, 0.8, K_AEWMA, TAU, 1000))
    show("TtD after 10, 100, 10000 honest rounds", lengths)
    result["history"] = lengths
    return result


def eq16_grid():
    cases = 0
    below = 0
    equal = 0
    above = 0
    target = model.threshold_weight(K_AEWMA, TAU)
    for i in range(1, 400):
        delta = target + i * 0.025
        for j in range(1, 100):
            alpha = j * 0.01
            bound = model.eq16_bound(TAU, 0.0, K_AEWMA, delta, 0.0, alpha)
            actual = model.constant_alpha_ttd(delta, 0.0, alpha, K_AEWMA, TAU, 100000)
            cases = cases + 1
            if actual < bound:
                below = below + 1
            elif actual == bound:
                equal = equal + 1
            else:
                above = above + 1
    return {"cases": cases, "below": below, "equal": equal, "above": above}


def freeze_attack():
    honest = [0.0, 0.0, 0.0]
    delta = DELTA
    outcomes = []
    target = model.threshold_weight(K_AEWMA, TAU)
    for scale in [0.0, 10.0, 100.0, 10000.0]:
        rounds = []
        for t in range(1, 41):
            rounds.append(honest + [delta, scale])
        history = model.simulate(rounds, "aewma", ALPHA_BASE, BETA_TABLE, K_AEWMA, 0.5, TAU)
        outcomes.append({"outlier": scale, "first_flag_attacker": model.first_flag_round(history, 3), "alpha": history[-1]["alpha"], "weight_after_40": history[-1]["weights"][3][0], "outlier_flag": model.first_flag_round(history, 4), "honest_flags": len(history[-1]["flagged"]), "consensus": history[-1]["consensus"]})
        print("  outlier " + str(scale) + " alpha " + format(history[-1]["alpha"], ".6f") + " attacker edge weight after 40 rounds " + format(history[-1]["weights"][3][0], ".4f") + " attacker flagged at " + str(model.first_flag_round(history, 3)) + " outlier flagged at " + str(model.first_flag_round(history, 4)) + " consensus " + str(history[-1]["consensus"]))
    rounds = []
    for t in range(1, 41):
        rounds.append(honest + [delta, 10000.0])
    static_history = model.simulate(rounds, "static", ALPHA_BASE, BETA_TABLE, K_STATIC, 0.5, TAU)
    static_flag = model.first_flag_round(static_history, 3)
    show("static TtD of the same attacker, same reports", static_flag)
    growing_weight = 0.0
    product = 1.0
    for t in range(1, 200001):
        scale = 10000.0 * t * t
        sigma = model.population_sigma(honest + [delta, scale])
        alpha = model.alpha_of(sigma, ALPHA_BASE, BETA_TABLE)
        growing_weight = (1 - alpha) * growing_weight + alpha * delta
    show("attacker edge weight after 200000 rounds with the outlier growing as 10000*t*t", growing_weight)
    limit = 3.0 * ALPHA_BASE / (BETA_TABLE * 0.4 * 10000.0) * math.pi * math.pi / 6.0
    show("upper limit for every t: delta * sum alpha_t <= delta * alpha_base * pi^2 / (6 * beta * 4000)", limit)
    show("threshold weight", target)
    return {"outcomes": outcomes, "static_flag": static_flag, "growing_weight": growing_weight, "target": target, "limit": limit}


def capture_example():
    before = [-2.0, 0.0, 2.0, 0.0, 0.0]
    after = [-2.0, 0.0, 2.0, 10.0, 10.0]
    rounds = []
    for t in range(30):
        rounds.append(before)
    for t in range(30):
        rounds.append(after)
    history = model.simulate(rounds, "aewma", ALPHA_BASE, BETA_TABLE, K_AEWMA, 1.0, TAU)
    last = history[-1]
    graph = model.conflict_graph(last["weights"], 1.0)
    degrees = []
    for row in graph:
        count = 0
        for value in row:
            if value:
                count = count + 1
        degrees.append(count)
    attacker_flag = model.first_flag_round(history, 3)
    switch = history[30]
    show("reports before round 31 (3 honest, 2 attackers honest-like)", before)
    show("reports from round 31", after)
    show("consensus set at round 30", history[29]["consensus"])
    show("consensus set at round 31", switch["consensus"])
    show("largest attacker average weight, rounds 31-60", max_attacker_average(history))
    show("degrees at round 60", degrees)
    show("consensus set at round 60", last["consensus"])
    show("attacker trust at round 60", last["scores"][3])
    show("attacker first flagged in any round", attacker_flag)
    show("flagged at round 60", last["flagged"])
    return {"consensus": last["consensus"], "attacker_flag": attacker_flag, "flagged": last["flagged"], "largest_average": max_attacker_average(history)}


def max_attacker_average(history):
    largest = 0.0
    for entry in history:
        if entry["averages"][3] > largest:
            largest = entry["averages"][3]
    return largest


def corrected_grid():
    cases = 0
    violations = 0
    exact = 0
    ceiling_differs = 0
    ceiling_violations = 0
    formula_differs = 0
    target = model.threshold_weight(K_AEWMA, TAU)
    for i in range(1, 60):
        delta = target + i * 0.1
        for start_share in [0.0, 0.25, 0.5, 0.9]:
            start = start_share * target
            for j in range(1, 20):
                alpha_min = j * 0.05
                bound = model.corrected_ttd_bound(delta, start, alpha_min, K_AEWMA, TAU)
                ceiling = model.superseded_ceiling_bound(delta, start, alpha_min, K_AEWMA, TAU)
                if ceiling != bound:
                    ceiling_differs = ceiling_differs + 1
                if model.floor_formula_float(delta, start, alpha_min, target) != bound:
                    formula_differs = formula_differs + 1
                for pattern in range(4):
                    weight = start
                    t = 0
                    while weight <= target and t < bound + 1:
                        t = t + 1
                        alpha = alpha_min + (1 - alpha_min) * pattern_value(pattern, t)
                        report = delta * (1 + pattern_value(pattern, t + 1))
                        weight = (1 - alpha) * weight + alpha * report
                    cases = cases + 1
                    if t > bound:
                        violations = violations + 1
                    if t > ceiling:
                        ceiling_violations = ceiling_violations + 1
                    if pattern == 0 and t == bound:
                        exact = exact + 1
    return {"cases": cases, "violations": violations, "exact": exact, "ceiling_differs": ceiling_differs, "ceiling_violations": ceiling_violations, "formula_differs": formula_differs}


def strict_rounds_exact(delta_prime, start, alpha_min, target, limit):
    weight = start
    for t in range(1, limit + 1):
        weight = (1 - alpha_min) * weight + alpha_min * delta_prime
        if weight > target:
            return t
    return None


def boundary_row(label, delta_prime, start, alpha_min, target):
    ceiling = model.crossing_rounds(delta_prime, start, alpha_min, target, False)
    strict = model.crossing_rounds(delta_prime, start, alpha_min, target, True)
    actual = strict_rounds_exact(delta_prime, start, alpha_min, target, 1000)
    print("  " + label + ": withdrawn ceiling " + str(ceiling) + " corrected " + str(strict) + " actual strict flag " + str(actual))
    return {"ceiling": ceiling, "corrected": strict, "actual": actual}


def exact_crossing_family():
    cases = 0
    ceiling_failures = 0
    corrected_failures = 0
    corrected_not_exact = 0
    adversarial_cases = 0
    adversarial_failures = 0
    float_formula_failures = 0
    delta_prime = Fraction(3)
    for q in range(2, 13):
        for p in range(1, q):
            alpha_min = Fraction(p, q)
            for m in range(1, 7):
                for start in [Fraction(0), Fraction(1, 4), Fraction(1)]:
                    target = delta_prime - (delta_prime - start) * (1 - alpha_min) ** m
                    ceiling = model.crossing_rounds(delta_prime, start, alpha_min, target, False)
                    strict = model.crossing_rounds(delta_prime, start, alpha_min, target, True)
                    actual = strict_rounds_exact(delta_prime, start, alpha_min, target, 1000)
                    cases = cases + 1
                    if actual > ceiling:
                        ceiling_failures = ceiling_failures + 1
                    if actual > strict:
                        corrected_failures = corrected_failures + 1
                    if actual != strict:
                        corrected_not_exact = corrected_not_exact + 1
                    if model.floor_formula_float(float(delta_prime), float(start), float(alpha_min), float(target)) != strict:
                        float_formula_failures = float_formula_failures + 1
                    for pattern in range(1, 4):
                        weight = start
                        t = 0
                        while weight <= target and t < strict + 1:
                            t = t + 1
                            alpha = alpha_min + (1 - alpha_min) * Fraction(pattern_value(pattern, t))
                            report = delta_prime * (1 + Fraction(pattern_value(pattern, t + 1)))
                            weight = (1 - alpha) * weight + alpha * report
                        adversarial_cases = adversarial_cases + 1
                        if t > strict:
                            adversarial_failures = adversarial_failures + 1
    return {"cases": cases, "ceiling_failures": ceiling_failures, "corrected_failures": corrected_failures, "corrected_not_exact": corrected_not_exact, "adversarial_cases": adversarial_cases, "adversarial_failures": adversarial_failures, "float_formula_failures": float_formula_failures}


def corrected_boundary():
    heading("R6b-1 exact arithmetic with w*=1: w0=0, alpha_min=1/2")
    half = Fraction(1, 2)
    one = Fraction(1)
    zero = Fraction(0)
    result = {}
    result["equality"] = boundary_row("exact equality d'=2", Fraction(2), zero, half, one)
    result["just_above"] = boundary_row("just above d'=2+1/1000", Fraction(2001, 1000), zero, half, one)
    result["just_below"] = boundary_row("just below d'=2-1/1000", Fraction(1999, 1000), zero, half, one)
    result["ordinary"] = boundary_row("ordinary non-integer d'=3, alpha_min=1/10", Fraction(3), zero, Fraction(1, 10), Fraction(109, 100))

    heading("R6b-1 floats through the project model at Table 3 K and tau")
    target = model.threshold_weight(K_AEWMA, TAU)
    delta_prime = 2.0 * target
    show("w*", target)
    show("withdrawn ceiling bound", model.superseded_ceiling_bound(delta_prime, 0.0, 0.5, K_AEWMA, TAU))
    show("corrected bound", model.corrected_ttd_bound(delta_prime, 0.0, 0.5, K_AEWMA, TAU))
    show("constant_alpha_ttd", model.constant_alpha_ttd(delta_prime, 0.0, 0.5, K_AEWMA, TAU, 100))
    reports = [[0.0, 0.0, 0.0, 0.0, delta_prime]] * 2
    history = model.simulate(reports, "aewma", 0.5, 0.0, K_AEWMA, 0.5, TAU)
    show("consensus after rounds 1 and 2", [history[0]["consensus"], history[1]["consensus"]])
    show("S after round 1", history[0]["scores"][4])
    show("S after round 2", history[1]["scores"][4])
    show("S1 < tau", history[0]["scores"][4] < TAU)
    show("S2 < tau", history[1]["scores"][4] < TAU)
    show("first flag in the full model", model.first_flag_round(history, 4))
    result["float"] = {"ceiling": model.superseded_ceiling_bound(delta_prime, 0.0, 0.5, K_AEWMA, TAU), "corrected": model.corrected_ttd_bound(delta_prime, 0.0, 0.5, K_AEWMA, TAU), "actual": model.constant_alpha_ttd(delta_prime, 0.0, 0.5, K_AEWMA, TAU, 100), "simulated": model.first_flag_round(history, 4), "consensus": history[0]["consensus"], "s1": history[0]["scores"][4], "s2": history[1]["scores"][4]}
    just_above = model.corrected_ttd_bound(delta_prime + 1e-9, 0.0, 0.5, K_AEWMA, TAU)
    show("float just above: corrected, actual", [just_above, model.constant_alpha_ttd(delta_prime + 1e-9, 0.0, 0.5, K_AEWMA, TAU, 100)])
    result["float_above"] = {"corrected": just_above, "actual": model.constant_alpha_ttd(delta_prime + 1e-9, 0.0, 0.5, K_AEWMA, TAU, 100)}
    ordinary = model.corrected_ttd_bound(3.0, 0.0, 0.1, K_AEWMA, TAU)
    show("float ordinary d'=3, alpha_min=0.1: withdrawn, corrected, actual", [model.superseded_ceiling_bound(3.0, 0.0, 0.1, K_AEWMA, TAU), ordinary, model.constant_alpha_ttd(3.0, 0.0, 0.1, K_AEWMA, TAU, 100)])
    result["float_ordinary"] = {"ceiling": model.superseded_ceiling_bound(3.0, 0.0, 0.1, K_AEWMA, TAU), "corrected": ordinary, "actual": model.constant_alpha_ttd(3.0, 0.0, 0.1, K_AEWMA, TAU, 100)}

    heading("R6b-1 exact-crossing family in rational arithmetic, strict predicate")
    family = exact_crossing_family()
    show("cases", family["cases"])
    show("withdrawn ceiling is below the actual strict flag", family["ceiling_failures"])
    show("corrected bound is below the actual strict flag", family["corrected_failures"])
    show("corrected bound differs from the actual constant-alpha flag", family["corrected_not_exact"])
    show("adversarial varying-alpha cases", family["adversarial_cases"])
    show("adversarial violations of the corrected bound", family["adversarial_failures"])
    show("naive float floor(x)+1 differs from the exact corrected bound", family["float_formula_failures"])
    result["family"] = family
    return result


def product_rows(sequence, rounds):
    product = Fraction(1)
    total = Fraction(0)
    products = []
    for s in range(1, rounds + 1):
        rate = sequence(s)
        product = product * (1 - rate)
        total = total + rate
        products.append(product)
    return {"products": products, "total": total}


def rate_summable(s):
    return Fraction(1, (s + 1) * (s + 1))


def rate_harmonic(s):
    return Fraction(1, s + 1)


def rate_one_then_summable(s):
    if s == 1:
        return Fraction(1)
    return Fraction(1, (s + 1) * (s + 1))


def enumerate_independent_alpha(start, rounds):
    alphas = [Fraction(1, 4), Fraction(3, 4)]
    reports = [Fraction(1), Fraction(3)]
    total = Fraction(0)
    for path in itertools.product([0, 1, 2, 3], repeat=rounds):
        value = start
        for choice in path:
            alpha = alphas[choice // 2]
            report = reports[choice % 2]
            value = (1 - alpha) * value + alpha * report
        total = total + value
    return total / (4 ** rounds)


def conditional_theorem1():
    result = {}
    rounds = 200
    mu = Fraction(2)
    heading("R6b-2 identity by direct path enumeration: alpha independent of d, exact")
    identity_ok = True
    for start in [Fraction(5), Fraction(2), Fraction(-1, 3)]:
        for t in range(1, 7):
            expected = enumerate_independent_alpha(start, t)
            if expected - mu != (start - mu) * Fraction(1, 2) ** t:
                identity_ok = False
    show("E[w_t]-mu = (w0-mu) prod(1-E[alpha_s]) for t=1..6, three starts", identity_ok)
    result["identity_ok"] = identity_ok

    heading("R6b-2 degenerate start w0=mu: error is zero at every t, with a finite sum")
    summable = product_rows(rate_summable, rounds)
    all_zero = True
    for product in summable["products"]:
        if (mu - mu) * product != 0:
            all_zero = False
    show("sum of E[alpha_s], 200 rounds, below 1", float(summable["total"]))
    show("error is zero at every t", all_zero)
    result["degenerate_zero"] = all_zero
    result["summable_total"] = summable["total"]

    heading("R6b-2 necessity: w0 != mu, all E[alpha_s] < 1, finite sum, no convergence")
    closed_ok = True
    for index in range(rounds):
        t = index + 1
        if summable["products"][index] != Fraction(t + 2, 2 * (t + 1)):
            closed_ok = False
    start = Fraction(5)
    show("product equals (t+2)/(2(t+1)) for t=1..200", closed_ok)
    show("error at t=200 with w0=5, mu=2", float((start - mu) * summable["products"][-1]))
    show("analytic limit of the error", float((start - mu) / 2))
    result["summable_closed"] = closed_ok
    result["summable_error"] = (start - mu) * summable["products"][-1]

    heading("R6b-2 sufficiency: divergent sum")
    harmonic = product_rows(rate_harmonic, rounds)
    show("product at t=200 equals 1/201", harmonic["products"][-1] == Fraction(1, 201))
    show("error at t=200 with w0=5, mu=2", float((start - mu) * harmonic["products"][-1]))
    result["harmonic_product"] = harmonic["products"][-1]

    heading("R6b-2 one round with E[alpha_s]=1: product zero with a finite sum")
    finite = product_rows(rate_one_then_summable, rounds)
    show("sum of E[alpha_s], 200 rounds, below 2", float(finite["total"]))
    show("error after round 1 with w0=5, mu=2", (start - mu) * finite["products"][0])
    show("error at t=200", (start - mu) * finite["products"][-1])
    result["one_total"] = finite["total"]
    result["one_products"] = [finite["products"][0], finite["products"][-1]]
    return result


def pattern_value(pattern, t):
    if pattern == 0:
        return 0.0
    if pattern == 1:
        return (t % 3) / 3.0
    if pattern == 2:
        return 1.0 / (t + 1)
    return (t % 2) * 1.0


def theorem3():
    result = {}
    heading("T3(a) zero comparator: N=3, no attacker, one honest report at distance 4, first round")
    reports = [0.0, 0.0, 4.0]
    aewma = model.simulate([reports], "aewma", ALPHA_BASE, BETA_TABLE, K_AEWMA, 0.5, TAU)
    static = model.simulate([reports], "static", ALPHA_BASE, BETA_TABLE, K_STATIC, 0.5, TAU)
    gamma = aewma[0]["sigma"] / SIGMA_NOISE
    factor = 1.0 / (1.0 + BETA_TABLE * gamma * SIGMA_NOISE)
    fpr_aewma = len(aewma[0]["flagged"]) / 3.0
    fpr_static = len(static[0]["flagged"]) / 3.0
    show("sigma_t", aewma[0]["sigma"])
    show("alpha_t", aewma[0]["alpha"])
    show("AEWMA consensus", aewma[0]["consensus"])
    show("AEWMA node 2 average weight", aewma[0]["averages"][2])
    show("AEWMA node 2 trust, tau 0.4", aewma[0]["scores"][2])
    show("static node 2 average weight", static[0]["averages"][2])
    show("static node 2 trust", static[0]["scores"][2])
    show("FPR AEWMA", fpr_aewma)
    show("FPR static", fpr_static)
    show("Eq. 17 right side", fpr_static * factor)
    result["zero"] = {"aewma": fpr_aewma, "static": fpr_static, "rhs": fpr_static * factor, "score": aewma[0]["scores"][2]}

    heading("T3(b) positive comparator: same network, distance 40")
    reports = [0.0, 0.0, 40.0]
    aewma = model.simulate([reports], "aewma", ALPHA_BASE, BETA_TABLE, K_AEWMA, 0.5, TAU)
    static = model.simulate([reports], "static", ALPHA_BASE, BETA_TABLE, K_STATIC, 0.5, TAU)
    gamma = aewma[0]["sigma"] / SIGMA_NOISE
    factor = 1.0 / (1.0 + BETA_TABLE * gamma * SIGMA_NOISE)
    fpr_aewma = len(aewma[0]["flagged"]) / 3.0
    fpr_static = len(static[0]["flagged"]) / 3.0
    show("FPR AEWMA", fpr_aewma)
    show("FPR static", fpr_static)
    show("suppression factor", factor)
    show("Eq. 17 right side", fpr_static * factor)
    result["positive"] = {"aewma": fpr_aewma, "static": fpr_static, "rhs": fpr_static * factor}

    heading("T3(c) Eq. 2 is not an EWMA with alpha=1")
    old = 5.0
    new = 2.0
    ewma = (1 - 1.0) * old + 1.0 * new
    cumulative = old + new
    show("EWMA with alpha=1 from w=5, d=2", ewma)
    show("Eq. 2 from w=5, d=2", cumulative)
    result["ewma"] = ewma
    result["cumulative"] = cumulative

    heading("T3(d) per-round effect on -ln S includes K, which the proof omits")
    ratios = []
    for gamma in [1.0, 5.0]:
        alpha = ALPHA_BASE / (1 + BETA_TABLE * gamma * SIGMA_NOISE)
        ratio = (alpha / K_AEWMA) / (1.0 / K_STATIC)
        ratios.append(ratio)
        print("  gamma " + str(gamma) + " alpha " + format(alpha, ".4f") + " AEWMA effect / static effect per unit disagreement " + format(ratio, ".3f"))
    result["ratios"] = ratios

    heading("T3(e) paper's own 5x numbers against the bound")
    factor_raw = 1.0 / (1 + BETA_TABLE * 5.0 * SIGMA_NOISE)
    observed = 0.06 / 6.9
    show("Eq. 17 factor, raw beta=1, gamma=5", factor_raw)
    show("observed ratio in Table 4, 0.06/6.9", observed)
    show("Eq. 17 right side in percent", 6.9 * factor_raw)
    show("Eq. 5 reading: sqrt(gamma) factor at gamma=5", 1.0 / (1 + BETA_TABLE * math.sqrt(5.0) * SIGMA_NOISE))
    result["factor_raw"] = factor_raw
    result["observed"] = observed
    return result


def theorem4():
    result = {}
    heading("T4(a) the paper's example")
    raw = model.eq18_raw(K_AEWMA, 0.01, 0.94, 2.9, ALPHA_BASE)
    show("argument K*eps/(S*E0)", K_AEWMA * 0.01 / (0.94 * 2.9))
    show("Eq. 18 before ceil", raw)
    show("Eq. 18", math.ceil(raw))
    result["example_raw"] = raw
    result["example"] = math.ceil(raw)
    w_pre = -K_AEWMA * math.log(0.94)
    true_rounds = model.recovery_rounds(w_pre, 2.9, ALPHA_BASE, K_AEWMA, 0.01, 1000)
    show("exact first round within epsilon, alpha=alpha_base, no noise", true_rounds)
    result["example_true"] = true_rounds

    heading("T4(b) conditional form: grid over E0, alpha, epsilon, K, S_pre")
    grid = recovery_grid()
    show("cases", grid["cases"])
    show("violations of the conditional form", grid["violations"])
    show("cases where the exact round is earlier than the bound", grid["earlier"])
    result["grid"] = grid

    heading("T4(c) alpha below alpha_base under Eq. 11: fixed consensus set, no noise, reports +-s")
    rows = []
    for setting in [["raw beta=1, sigma=0.052", 1.0, 0.052], ["normalized beta*=1", 1.0 / 0.052, 0.052], ["raw beta=1, sigma=0.5", 1.0, 0.5]]:
        label = setting[0]
        alpha = model.alpha_of(setting[2], ALPHA_BASE, setting[1])
        actual = model.recovery_rounds(w_pre, 2.9, alpha, K_AEWMA, 0.01, 100000)
        rows.append({"label": label, "alpha": alpha, "actual": actual, "bound": math.ceil(raw)})
        print("  " + label + ": alpha " + format(alpha, ".4f") + " true rounds " + str(actual) + " Eq. 18 " + str(math.ceil(raw)))
    result["alpha_rows"] = rows
    threshold = math.exp(math.log(K_AEWMA * 0.01 / (0.94 * 2.9)) / 4.0)
    show("Eq. 18 with 4 rounds needs 1-alpha at most", threshold)
    show("that is beta*sigma at most", ALPHA_BASE / (1 - threshold) - 1)
    result["beta_sigma_limit"] = ALPHA_BASE / (1 - threshold) - 1

    heading("T4(d) consensus-set change: weights unchanged, set changes, trust jumps")
    weights = [[0.0, 0.1, 3.0], [0.1, 0.0, 3.0], [3.0, 3.0, 0.0]]
    with_two = model.trust_of(model.average_to_set(weights, 0, [0, 1]), K_AEWMA)
    with_other = model.trust_of(model.average_to_set(weights, 0, [2]), K_AEWMA)
    show("trust of node 0 with C={0,1}", with_two)
    show("trust of node 0 with C={2}", with_other)
    result["set_change"] = abs(with_two - with_other)

    heading("T4(e) domain and boundary cases")
    negative = None
    try:
        model.eq18_raw(K_AEWMA, 0.01, 0.94, -1.0, ALPHA_BASE)
    except ValueError as error:
        negative = str(error)
    show("E0 < 0", negative)
    zero = None
    try:
        model.eq18_raw(K_AEWMA, 0.01, 0.94, 0.0, ALPHA_BASE)
    except ZeroDivisionError as error:
        zero = str(error)
    show("E0 = 0", zero)
    small = model.eq18_bound(K_AEWMA, 0.01, 0.94, 0.001, ALPHA_BASE)
    show("E0 = 0.001 gives a bound of", small)
    one = None
    try:
        model.eq18_raw(K_AEWMA, 0.01, 0.94, 2.9, 1.0)
    except ValueError as error:
        one = str(error)
    show("alpha_base = 1", one)
    zero_alpha = None
    try:
        model.eq18_raw(K_AEWMA, 0.01, 0.94, 2.9, 0.0)
    except ZeroDivisionError as error:
        zero_alpha = str(error)
    show("alpha_base = 0", zero_alpha)
    below = model.recovery_rounds(w_pre, -0.5, 0.8, K_AEWMA, 0.01, 1000)
    show("E0 = -0.5 in the model recovers in rounds, with Eq. 18 undefined", below)
    result["domain"] = {"negative": negative, "zero": zero, "small": small, "one": one, "zero_alpha": zero_alpha, "negative_rounds": below}

    heading("T4(f) noise: an honest round after recovery leaves epsilon; see P3 and the Monte Carlo log")
    show("observed mean in the paper 4.7 is above the stated bound", 4.7 > math.ceil(raw))
    result["observed_above"] = 4.7 > math.ceil(raw)
    return result


def recovery_grid():
    cases = 0
    violations = 0
    earlier = 0
    for E0 in [0.05, 0.5, 1.0, 2.9, 10.0, 50.0]:
        for alpha in [0.05, 0.2, 0.4, 0.6, 0.8, 0.95]:
            for epsilon in [0.001, 0.01, 0.05, 0.1]:
                for K in [0.5, 1.19, 5.0, 31.5]:
                    for S_pre in [0.3, 0.6, 0.94]:
                        w_pre = -K * math.log(S_pre)
                        bound = model.eq18_bound(K, epsilon, S_pre, E0, alpha)
                        if bound < 0:
                            bound = 0
                        actual = model.recovery_rounds(w_pre, E0, alpha, K, epsilon, 100000)
                        cases = cases + 1
                        if actual > bound:
                            violations = violations + 1
                        if actual < bound:
                            earlier = earlier + 1
                        excess = E0 * (1 - alpha) ** bound
                        later = abs(model.trust_of(w_pre + excess, K) - S_pre)
                        if later >= epsilon:
                            violations = violations + 1
    return {"cases": cases, "violations": violations, "earlier": earlier}


def proposition1():
    result = {}
    heading("Prop 1: every labelling with |H| > |A|, N <= 8, every attacker-attacker edge pattern")
    cases = 0
    failures = 0
    unique_maximum_failures = 0
    for n in range(1, 9):
        for mask in range(1 << n):
            attackers = []
            honest = []
            for node in range(n):
                if (mask >> node) & 1:
                    attackers.append(node)
                else:
                    honest.append(node)
            if len(honest) <= len(attackers):
                continue
            pairs = list(itertools.combinations(attackers, 2))
            for pattern in range(1 << len(pairs)):
                graph = empty_graph(n)
                for a in attackers:
                    for h in honest:
                        graph[a][h] = True
                        graph[h][a] = True
                for index in range(len(pairs)):
                    if (pattern >> index) & 1:
                        graph[pairs[index][0]][pairs[index][1]] = True
                        graph[pairs[index][1]][pairs[index][0]] = True
                cases = cases + 1
                if model.greedy_min_degree(graph) != honest:
                    failures = failures + 1
                if model.maximum_independent_size(graph) != len(honest):
                    unique_maximum_failures = unique_maximum_failures + 1
    show("cases", cases)
    show("failures", failures)
    show("cases where H is not of maximum size", unique_maximum_failures)
    result["cases"] = cases
    result["failures"] = failures
    result["maximum_failures"] = unique_maximum_failures

    heading("Prop 1 boundary |H| = |A| = 2, attackers hold the lowest indices")
    graph = empty_graph(4)
    for a in [0, 1]:
        for h in [2, 3]:
            graph[a][h] = True
            graph[h][a] = True
    chosen = model.greedy_min_degree(graph)
    show("greedy returns", chosen)
    result["boundary"] = chosen

    heading("Prop 1 outside (i): honest disagree, see T2(f)")
    capture = model.simulate([[-2.0, 0.0, 2.0, 10.0, 10.0]], "aewma", 1.0, 0.0, K_AEWMA, 1.0, TAU)
    show("consensus with alpha=1 in one round", capture[0]["consensus"])
    result["outside"] = capture[0]["consensus"]
    return result


def empty_graph(n):
    graph = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(False)
        graph.append(row)
    return graph


def graph_from_mask(n, mask):
    graph = empty_graph(n)
    index = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (mask >> index) & 1:
                graph[i][j] = True
                graph[j][i] = True
            index = index + 1
    return graph


def greedy_guarantees(max_n):
    heading("Sec. 4.3 guarantees, every labelled graph up to N=" + str(max_n) + " with lowest-index ties")
    result = {"rows": [], "first_suboptimal": None}
    for n in range(1, max_n + 1):
        edges = n * (n - 1) // 2
        graphs = 0
        caro_failures = 0
        ratio_failures = 0
        ratio_failures_edgeless = 0
        not_maximal = 0
        suboptimal = 0
        for mask in range(1 << edges):
            graph = graph_from_mask(n, mask)
            chosen = model.greedy_min_degree(graph)
            exact = model.maximum_independent_size(graph)
            graphs = graphs + 1
            total = Fraction(0)
            largest = 0
            for row in graph:
                degree = 0
                for value in row:
                    if value:
                        degree = degree + 1
                total = total + Fraction(1, degree + 1)
                if degree > largest:
                    largest = degree
            if Fraction(len(chosen)) < total or total < Fraction(n, largest + 1):
                caro_failures = caro_failures + 1
            if Fraction(exact, len(chosen)) > Fraction(largest + 2, 3):
                if largest == 0:
                    ratio_failures_edgeless = ratio_failures_edgeless + 1
                else:
                    ratio_failures = ratio_failures + 1
            if not model.is_independent(graph, chosen) or not model.is_maximal(graph, chosen):
                not_maximal = not_maximal + 1
            if len(chosen) < exact:
                suboptimal = suboptimal + 1
                if result["first_suboptimal"] is None:
                    result["first_suboptimal"] = {"n": n, "mask": mask, "greedy": chosen, "exact": exact}
        row = {"n": n, "graphs": graphs, "caro": caro_failures, "ratio": ratio_failures, "ratio_edgeless": ratio_failures_edgeless, "not_maximal": not_maximal, "suboptimal": suboptimal}
        result["rows"].append(row)
        print("  N=" + str(n) + " graphs " + str(graphs) + " Caro-Wei failures " + str(caro_failures) + " (D+2)/3 failures with edges " + str(ratio_failures) + ", edgeless graph " + str(ratio_failures_edgeless) + " not maximal " + str(not_maximal) + " greedy below maximum " + str(suboptimal))
    show("first labelled graph where greedy is below maximum", result["first_suboptimal"])
    return result


def complexity():
    result = {}
    heading("Complexity: operation counts, exact")
    rows = []
    for n in [10, 20, 50, 100, 200]:
        pairs = n * (n - 1) // 2
        empty = model.greedy_counted(empty_graph(n))
        complete = model.greedy_counted(graph_from_complete(n))
        rows.append({"n": n, "pairs": pairs, "empty_ops": empty["operations"], "complete_ops": complete["operations"], "empty_picks": empty["picks"], "complete_picks": complete["picks"]})
        print("  N=" + str(n) + " pairs " + str(pairs) + " greedy ops, empty graph " + str(empty["operations"]) + " complete graph " + str(complete["operations"]) + " ops/N^2 " + format(empty["operations"] / (n * n), ".3f") + " " + format(complete["operations"] / (n * n), ".3f"))
    result["rows"] = rows

    heading("Complexity: storage, Eq. 2 and Eq. 9 keep one number per edge")
    reports = [[1.0, 2.0, 4.0], [0.0, 1.0, 1.5], [3.0, 3.5, 2.0], [1.0, 1.0, 9.0]]
    running = 0.0
    history = []
    for row in reports:
        running = running + abs(row[0] - row[2])
        history.append(abs(row[0] - row[2]))
    summed = 0.0
    for value in history:
        summed = summed + value
    show("running sum, one stored number", running)
    show("sum over a stored history of t numbers", summed)
    show("edges in the network at N=100, for either method", 100 * 99 // 2)
    result["running"] = running
    result["summed"] = summed
    result["rounds_to_overflow_exponent"] = math.log10(2 ** 256 / (1e18 * 1e6))
    show("log10 of rounds for a uint256 18-decimal sum to overflow at disagreement 1e6 per round", result["rounds_to_overflow_exponent"])
    return result


def graph_from_complete(n):
    graph = empty_graph(n)
    for i in range(n):
        for j in range(n):
            if i != j:
                graph[i][j] = True
    return graph


def arithmetic():
    heading("Stated arithmetic")
    result = {}
    result["half_life"] = -math.log(2) / math.log(1 - 0.8)
    show("half-life at alpha=0.8", result["half_life"])
    result["halved"] = 0.8 / (1 + 1.0)
    show("alpha at gamma=1, beta*=1", result["halved"])
    result["below"] = 0.8 / (1 + 7.0)
    show("alpha at gamma=7, beta*=1", result["below"])
    result["raw_gamma"] = (0.8 / 0.1 - 1) / SIGMA_NOISE
    show("multiple of sigma_noise for alpha<0.1 under raw beta=1, sigma_normal=0.052", result["raw_gamma"])
    result["rounds_audit"] = 30 * 140
    show("30 runs x 140 rounds", result["rounds_audit"])
    result["gas_edges"] = 190 * 12350
    show("190 x 12,350 gas", result["gas_edges"])
    result["single_flag"] = 100.0 / (17 * 100)
    show("one flag across 17 x 100 node-runs, percent", result["single_flag"])
    result["one_of_17"] = 100.0 / 17
    show("1/17, percent", result["one_of_17"])
    result["reduction_ttd"] = (8.5 - 1.7) / 8.5
    show("(8.5-1.7)/8.5", result["reduction_ttd"])
    result["reduction_e6"] = (10.7 - 2.0) / 10.7
    show("(10.7-2.0)/10.7", result["reduction_e6"])
    result["reduction_fpr"] = (6.9 - 0.06) / 6.9
    show("(6.9-0.06)/6.9", result["reduction_fpr"])
    result["sigma_limit_low"] = model.alpha_of(0.0, 0.8, 1.0)
    show("alpha as sigma -> 0", result["sigma_limit_low"])
    result["sigma_limit_high"] = model.alpha_of(1e12, 0.8, 1.0)
    show("alpha at sigma=1e12", result["sigma_limit_high"])
    result["penalty_low"] = 1.0 * (1 - math.exp(-1.0 * 0.0))
    result["penalty_high"] = 1.0 * (1 - math.exp(-1.0 * 700.0))
    show("Eq. 13 penalty range at weight 0 and 700", str(result["penalty_low"]) + ", " + str(result["penalty_high"]))
    return result


def ttd_table():
    heading("Noise-free exact TtD against official reproduction means (no fitting)")
    official = {3: [1.00, 12.03, 8.04], 5: [1.78, 14.96, 8.04], 7: [2.00, 16.00, 8.03]}
    rows = []
    for attackers in [3, 5, 7]:
        sigma = DELTA * math.sqrt(attackers * (20 - attackers)) / 20.0
        raw_alpha = model.alpha_of(sigma, ALPHA_BASE, BETA_TABLE)
        normalized_alpha = model.alpha_of(sigma, ALPHA_BASE, 1.0 / SIGMA_NOISE)
        raw = model.constant_alpha_ttd(DELTA, MU_D, raw_alpha, K_AEWMA, TAU, 10000)
        normalized = model.constant_alpha_ttd(DELTA, MU_D, normalized_alpha, K_AEWMA, TAU, 10000)
        target = model.threshold_weight(K_STATIC, TAU)
        static = model.cumulative_ttd(100 * MU_D, DELTA, target)
        rows.append({"attackers": attackers, "sigma": sigma, "raw_alpha": raw_alpha, "normalized_alpha": normalized_alpha, "raw": raw, "normalized": normalized, "static": static})
        print("  |A|=" + str(attackers) + " sigma " + format(sigma, ".4f") + " alpha raw " + format(raw_alpha, ".4f") + " normalized " + format(normalized_alpha, ".4f") + " | formula raw " + str(raw) + " normalized " + str(normalized) + " static " + str(static) + " | E6 official " + str(official[attackers]))
    crossing = (model.threshold_weight(K_AEWMA, TAU) - MU_D) / (DELTA - MU_D)
    show("alpha at or above which one attack round is enough, from w=mu_d", crossing)
    return {"rows": rows, "crossing": crossing}


def run_all(max_graph_n):
    results = {}
    results["definition4"] = definition4()
    results["equation4"] = equation4()
    results["property1"] = property1()
    results["property2"] = property2()
    results["property3"] = property3()
    results["theorem1"] = theorem1()
    results["conditional_theorem1"] = conditional_theorem1()
    results["theorem2"] = theorem2()
    results["corrected_boundary"] = corrected_boundary()
    results["theorem3"] = theorem3()
    results["theorem4"] = theorem4()
    results["proposition1"] = proposition1()
    results["greedy"] = greedy_guarantees(max_graph_n)
    results["complexity"] = complexity()
    results["arithmetic"] = arithmetic()
    results["ttd_table"] = ttd_table()
    return results
