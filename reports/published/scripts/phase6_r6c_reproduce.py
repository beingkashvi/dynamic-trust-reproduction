import math
from fractions import Fraction


def line(label, value):
    print(label + ": " + str(value))


def naive(start, delta, target):
    return math.floor((target - start) / delta) + 1


def exact_quotient(start, delta, target):
    return int((Fraction(target) - Fraction(start)) // Fraction(delta)) + 1


def exact_loop(start, delta, target):
    k = 0
    while Fraction(start) + k * Fraction(delta) <= Fraction(target):
        k = k + 1
    return k


def float_accumulation(start, delta, target):
    k = 0
    weight = start
    while weight <= target:
        k = k + 1
        weight = weight + delta
    return k


print("=== R6c-1: start=0.06, delta=0.39, target=3.96 ===")
line("float (target-start)/delta", repr((3.96 - 0.06) / 0.39))
ratio = (Fraction(3.96) - Fraction(0.06)) / Fraction(0.39)
line("exact ratio on the float inputs", ratio)
line("exact ratio < 10", ratio < 10)
line("naive floor+1", naive(0.06, 0.39, 3.96))
line("exact quotient + 1", exact_quotient(0.06, 0.39, 3.96))
line("exact first k with start + k*delta > target", exact_loop(0.06, 0.39, 3.96))
line("round-by-round float accumulation", float_accumulation(0.06, 0.39, 3.96))
print("=== Exact equality and neighbours: start=0.5, delta=0.25 ===")
for label, target in [("target just below 1.0", math.nextafter(1.0, 0.0)), ("target 1.0, equality", 1.0), ("target just above 1.0", math.nextafter(1.0, 2.0))]:
    print(label + ": naive " + str(naive(0.5, 0.25, target)) + ", exact " + str(exact_quotient(0.5, 0.25, target)) + ", loop " + str(exact_loop(0.5, 0.25, target)))
print("=== Decimal grid: start=i/100, delta=j/100, target=start+k*delta in floats ===")
cases = 0
naive_wrong = 0
exact_wrong = 0
accumulation_differs = 0
for i in range(0, 30):
    for j in range(1, 60):
        for k in range(1, 15):
            start = i / 100.0
            delta = j / 100.0
            target = start + k * delta
            truth = exact_loop(start, delta, target)
            cases = cases + 1
            if naive(start, delta, target) != truth:
                naive_wrong = naive_wrong + 1
            if exact_quotient(start, delta, target) != truth:
                exact_wrong = exact_wrong + 1
            if float_accumulation(start, delta, target) != truth:
                accumulation_differs = accumulation_differs + 1
line("cases", cases)
line("naive floor+1 differs from exact", naive_wrong)
line("exact quotient + 1 differs from exact loop", exact_wrong)
line("round-by-round float accumulation differs from exact", accumulation_differs)
