import math
from fractions import Fraction

K = 1.19
TAU = 0.4


def line(label, value):
    print(label + ": " + str(value))


def ceiling_form(delta_prime, start, alpha_min, target):
    ratio = (delta_prime - target) / (delta_prime - start)
    keep = 1 - alpha_min
    power = Fraction(1)
    m = 0
    while power > ratio:
        power = power * keep
        m = m + 1
    return m


def floor_form(delta_prime, start, alpha_min, target):
    ratio = (delta_prime - target) / (delta_prime - start)
    keep = 1 - alpha_min
    power = Fraction(1)
    m = 0
    while power * keep >= ratio:
        power = power * keep
        m = m + 1
    return m + 1


def first_strict_flag(delta_prime, start, alpha_min, target):
    weight = start
    t = 0
    while weight <= target:
        t = t + 1
        weight = weight + alpha_min * (delta_prime - weight)
    return t


def boundary_case(label, delta_prime, start, alpha_min, target):
    old = ceiling_form(delta_prime, start, alpha_min, target)
    new = floor_form(delta_prime, start, alpha_min, target)
    actual = first_strict_flag(delta_prime, start, alpha_min, target)
    print(label + ": old ceiling bound=" + str(old) + ", corrected bound=" + str(new) + ", actual=" + str(actual))


def c2_section():
    print("=== R6b-1: Proposition C2, exact rationals, w* scaled to 1 ===")
    target = Fraction(1)
    delta_prime = Fraction(2)
    alpha_min = Fraction(1, 2)
    weight = Fraction(0)
    for t in range(1, 4):
        weight = (1 - alpha_min) * weight + alpha_min * delta_prime
        relation = "equal to"
        if weight > target:
            relation = "above"
        print("round " + str(t) + ": w/w* = " + str(weight) + " (" + relation + " w*), S = tau^" + str(weight))
    boundary_case("equality d'=2w*", Fraction(2), Fraction(0), alpha_min, target)
    boundary_case("just above d'=(2+1/1000)w*", Fraction(2001, 1000), Fraction(0), alpha_min, target)
    boundary_case("just below d'=(2-1/1000)w*", Fraction(1999, 1000), Fraction(0), alpha_min, target)
    boundary_case("ordinary d'=3, w*=1.09, alpha_min=1/10", Fraction(3), Fraction(0), Fraction(1, 10), Fraction(109, 100))
    print("=== R6b-1: same equality case in IEEE floats at Table 3 K and tau ===")
    w_star = -K * math.log(TAU)
    line("w*", w_star)
    first = 0.5 * 0.0 + 0.5 * (2.0 * w_star)
    second = 0.5 * first + 0.5 * (2.0 * w_star)
    line("w1 == w*", first == w_star)
    line("S1", math.exp(-first / K))
    line("S1 < tau", math.exp(-first / K) < TAU)
    line("S2", math.exp(-second / K))
    line("tau^(3/2)", TAU ** 1.5)
    line("S2 < tau", math.exp(-second / K) < TAU)
    print("=== R6b-1: sweep of exact integer crossings ===")
    cases = 0
    old_wrong = 0
    new_wrong = 0
    naive_wrong = 0
    for q in range(2, 40):
        for p in range(1, q):
            alpha_min = Fraction(p, q)
            for m in range(1, 9):
                for start in [Fraction(0), Fraction(1, 4)]:
                    delta_prime = Fraction(3)
                    target = delta_prime - (delta_prime - start) * (1 - alpha_min) ** m
                    actual = first_strict_flag(delta_prime, start, alpha_min, target)
                    cases = cases + 1
                    if ceiling_form(delta_prime, start, alpha_min, target) != m or actual != m + 1:
                        old_wrong = old_wrong + 1
                    if floor_form(delta_prime, start, alpha_min, target) != actual:
                        new_wrong = new_wrong + 1
                    x = math.log(float((delta_prime - target) / (delta_prime - start))) / math.log(float(1 - alpha_min))
                    if math.floor(x) + 1 != actual:
                        naive_wrong = naive_wrong + 1
    line("cases", cases)
    line("cases not matching old=m, actual=m+1", old_wrong)
    line("cases where exact corrected bound != actual", new_wrong)
    line("cases where naive float floor(x)+1 != actual", naive_wrong)


def product(rate, rounds):
    value = Fraction(1)
    total = Fraction(0)
    for s in range(1, rounds + 1):
        value = value * (1 - rate(s))
        total = total + rate(s)
    return {"product": value, "sum": total}


def summable(s):
    return Fraction(1, (s + 1) ** 2)


def harmonic(s):
    return Fraction(1, s + 1)


def one_first(s):
    if s == 1:
        return Fraction(1)
    return Fraction(1, (s + 1) ** 2)


def t1_section():
    print("=== R6b-2: conditional Theorem 1, exact rationals ===")
    rounds = 2000
    mu = Fraction(2)
    start = Fraction(5)
    first = product(summable, rounds)
    print("finite sum, all E[alpha_s] in (0,1): sum=" + format(float(first["sum"]), ".6f") + ", product=" + format(float(first["product"]), ".6f"))
    print("  w0=mu: E[w_t]-mu = " + str((mu - mu) * first["product"]) + " at t=" + str(rounds) + " (0 at every t, convergence without divergence)")
    print("  w0=5: E[w_t]-mu = " + format(float((start - mu) * first["product"]), ".6f") + ", limit 3/2 (no convergence, divergence necessary)")
    second = product(harmonic, rounds)
    print("divergent sum: sum=" + format(float(second["sum"]), ".6f") + ", product=" + str(second["product"]) + ", w0=5 error=" + format(float((start - mu) * second["product"]), ".6f") + " (tends to 0)")
    third = product(one_first, rounds)
    print("E[alpha_1]=1, rest summable: sum=" + format(float(third["sum"]), ".6f") + ", product=" + str(third["product"]) + ", w0=5 error=" + str((start - mu) * third["product"]) + " (zero from round 1 with a finite sum)")
    print("table setting: alpha_t <= alpha_base = 4/5, so every factor is at least 1/5 and E[alpha_s]=1 is impossible")


c2_section()
t1_section()
