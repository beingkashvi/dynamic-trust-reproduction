import math

import numpy as np

SIGMA = 0.052
K_A = 1.19
K_S = 31.5
TAU = 0.4
ALPHA = 0.8
DELTA = 3.0

print("== paper arithmetic ==")
print("half-life at alpha 0.8:", -math.log(2) / math.log(1 - ALPHA))
ratio = K_A * 0.01 / (0.94 * 2.9)
print("Theorem 4 example: ln ratio / ln(0.2) =", math.log(ratio) / math.log(1 - ALPHA), "ceil", math.ceil(math.log(ratio) / math.log(1 - ALPHA)))
values = [100.0 / 17] + [0.0] * 99
print("1 flag of 17 in 1 of 100 runs: mean", np.mean(values), "sample sd", np.std(values, ddof=1))
node_round = [100.0 / (17 * 40)] + [0.0] * 99
print("same flag as node-round FPR over 40 rounds: mean", np.mean(node_round), "sd", np.std(node_round, ddof=1))
t_crit = 1.9842169515086827
for entry in [[8.5, 0.6], [1.7, 0.5], [6.9, 8.5], [0.06, 0.59]]:
    half = t_crit * entry[1] / math.sqrt(100)
    print("CI n=100 for", entry, ":", round(entry[0] - half, 3), round(entry[0] + half, 3))
print("CI n=300 for 1.7 +/- 0.5:", 1.7 - 1.968 * 0.5 / math.sqrt(300), 1.7 + 1.968 * 0.5 / math.sqrt(300))
print("1/85 per run, 50 runs, flags needed for 0.12%:", 0.12 / (100.0 / 85 / 50))
print("normalized alpha below 0.1 when ratio >", ALPHA / 0.1 - 1)
print("alpha at 5x per Sec 7.3 text, raw beta=1, sigma_base=0.052:", ALPHA / (1 + 5 * SIGMA))
print("improvements: 1 - 1.7/8.5 =", 1 - 1.7 / 8.5, "; 1 - 0.06/6.9 =", 1 - 0.06 / 6.9, "; 1 - 2.0/10.7 =", 1 - 2.0 / 10.7)
print("edges N=20, N=100:", 20 * 19 // 2, 100 * 99 // 2, "; 190 x 12350 =", 190 * 12350)

print("== analytic expectations (approximate, before any run) ==")
mean_abs = 2 * SIGMA / math.sqrt(math.pi)
print("E|x_i - x_j| honest, calm:", mean_abs)
print("calm AEWMA trust, literal Eq.1, |C|=20 incl self:", math.exp(-(19 / 20) * mean_abs / K_A), "; self-excluded:", math.exp(-mean_abs / K_A))
for rounds_done in [75, 100, 140]:
    print("calm static trust after", rounds_done, "rounds (|C|=20 incl self):", math.exp(-(19 / 20) * mean_abs * rounds_done / K_S))
print("trust levels in the paper's figures imply mean per-round w-bar of:")
print("  AEWMA 0.94 ->", -K_A * math.log(0.94), "; static 0.84 at round 75 ->", -K_S * math.log(0.84) / 75)
need = -math.log(TAU)
print("detection when w-bar/K >=", need, "; static needs w-bar >=", K_S * need, "; AEWMA needs", K_A * need)
reports = np.array([0.0] * 17 + [DELTA] * 3)
sigma_attack = float(np.std(reports))
print("sigma_t at first attack round (17 honest at 0, 3 at +3, noise ignored):", sigma_attack)
alpha_raw = ALPHA / (1 + sigma_attack)
w_after = (1 - alpha_raw) * mean_abs + alpha_raw * DELTA
print("raw beta: alpha", alpha_raw, "attacker w after 1 round", w_after, "w/K", w_after / K_A, "-> trust", math.exp(-w_after / K_A))
sigma_normal = SIGMA * 0.97
alpha_norm = ALPHA / (1 + sigma_attack / sigma_normal)
w = mean_abs
k = 0
while w < K_A * need and k < 200:
    w = (1 - alpha_norm) * w + alpha_norm * DELTA
    k = k + 1
print("normalized beta (sigma_normal ~", round(sigma_normal, 4), "): alpha", alpha_norm, "rounds until AEWMA attacker trust < tau:", k)
pre = 100 * mean_abs
k = 0
while pre + DELTA * k < K_S * need:
    k = k + 1
print("static attacker: pre-switch w", pre, "rounds of +3 until trust < tau:", k)
for label in [["std x5", 5.0], ["var x5", math.sqrt(5.0)]]:
    crash_abs = mean_abs * label[1]
    total = 100 * mean_abs + 40 * crash_abs
    full = 140 * crash_abs
    print("E2", label[0], ": per-round |d|", round(crash_abs, 4), "static honest w-bar at 139 (window 100-139)", round(total, 2), "trust", round(math.exp(-total / K_S), 3), "; whole run volatile:", round(full, 2), "trust", round(math.exp(-full / K_S), 3))
for label in [["std x50", 50.0], ["var x50", math.sqrt(50.0)]]:
    crash_abs = mean_abs * label[1]
    sigma_crash = SIGMA * label[1] * math.sqrt(19 / 20)
    for beta_label in [["raw", 1.0], ["normalized", 1.0 / sigma_normal]]:
        alpha_crash = ALPHA / (1 + beta_label[1] * sigma_crash)
        w = mean_abs
        for r in range(11):
            w = (1 - alpha_crash) * w + alpha_crash * crash_abs
        print("E3", label[0], beta_label[0], "beta: alpha in crash", round(alpha_crash, 4), "E0 after 11 rounds", round(w - mean_abs, 3), "AEWMA trust at crash end", round(math.exp(-(19 / 20) * w / K_A), 3))
    static_w = 86 * mean_abs + 11 * crash_abs
    print("E3", label[0], "static w-bar at round 85", round(static_w, 2), "trust", round(math.exp(-(19 / 20) * static_w / K_S), 3))
