import math


def continued_fraction(a, b, x):
    tiny = 1e-300
    c = 1.0
    d = 1.0 - (a + b) * x / (a + 1.0)
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 400):
        m2 = 2 * m
        numerator = m * (b - m) * x / ((a + m2 - 1.0) * (a + m2))
        d = 1.0 + numerator * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + numerator / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h = h * d * c
        numerator = -(a + m) * (a + b + m) * x / ((a + m2) * (a + m2 + 1.0))
        d = 1.0 + numerator * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + numerator / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        step = d * c
        h = h * step
        if abs(step - 1.0) < 1e-15:
            break
    return h


def regularized_beta(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * continued_fraction(a, b, x) / a
    return 1.0 - front * continued_fraction(b, a, 1.0 - x) / b


def student_t_upper_tail(t, df):
    return 0.5 * regularized_beta(df / 2.0, 0.5, df / (df + t * t))


def student_t_quantile_975(df):
    low = 0.0
    high = 1000.0
    for step in range(200):
        middle = (low + high) / 2.0
        if student_t_upper_tail(middle, df) > 0.025:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def beta_quantile(p, a, b):
    low = 0.0
    high = 1.0
    for step in range(200):
        middle = (low + high) / 2.0
        if regularized_beta(a, b, middle) < p:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def clopper_pearson(successes, trials):
    lower = 0.0
    upper = 1.0
    if successes > 0:
        lower = beta_quantile(0.025, successes, trials - successes + 1)
    if successes < trials:
        upper = beta_quantile(0.975, successes + 1, trials - successes)
    return [lower, upper]


def summary(values):
    kept = []
    undefined = 0
    for value in values:
        if value is None:
            undefined = undefined + 1
        else:
            kept.append(float(value))
    result = {"n": len(kept), "n_undefined": undefined, "mean": None, "sd": None, "ci_low": None, "ci_high": None}
    if len(kept) == 0:
        return result
    total = 0.0
    for value in kept:
        total = total + value
    mean = total / len(kept)
    result["mean"] = mean
    if len(kept) < 2:
        return result
    squares = 0.0
    for value in kept:
        squares = squares + (value - mean) * (value - mean)
    sd = math.sqrt(squares / (len(kept) - 1))
    half = student_t_quantile_975(len(kept) - 1) * sd / math.sqrt(len(kept))
    result["sd"] = sd
    result["ci_low"] = mean - half
    result["ci_high"] = mean + half
    return result
