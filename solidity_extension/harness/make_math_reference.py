import json
import os
from decimal import Decimal, getcontext

getcontext().prec = 80
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = Decimal(10) ** 18

xs = []
for whole in range(0, 45):
    for numerator in [0, 1, 123456789, 250000000000000000, 500000000000000000, 916290731874155065, 999999999999999999]:
        xs.append(whole * 10 ** 18 + numerator)
for value in [1, 10, 999, 10 ** 9, 10 ** 15, 41 * 10 ** 18 + 446531673892822312, 41 * 10 ** 18 + 446531673892822313]:
    xs.append(value)
exp_cases = []
for x in sorted(set(xs)):
    exact = (-(Decimal(x) / SCALE)).exp() * SCALE
    exp_cases.append({"x": str(x), "exact_scaled": format(exact, "f")})
with open(os.path.join(HERE, "..", "fixtures", "math_reference.json"), "w") as handle:
    json.dump({"exp_neg": exp_cases, "precision_digits": 80}, handle, indent=1)
print("exp cases", len(exp_cases))
