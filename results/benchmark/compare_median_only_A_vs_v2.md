# median_only vs the strongest baseline-v2 variant per metric (windows: A)

Each scorecard row and metric is compared with the baseline variant that has the best mean on that metric; verdicts use the P2-6 interval rule (non-overlapping 95% intervals).

| Metric | Better | Worse | No clear difference |
|---|---|---|---|
| detection_rate | 0 | 24 | 0 |
| ttd_hours | 0 | 24 | 0 |
| honest_fpr_round | 0 | 0 | 29 |
| honest_flag_share | 0 | 0 | 29 |
| attacker_in_consensus | 0 | 24 | 0 |
| consensus_shift | 1 | 18 | 8 |
| event_flag_share_strict | 0 | 0 | 3 |
| event_flag_share_unaffected | 0 | 0 | 1 |
| recovery_rounds | 0 | 0 | 3 |
| **all** | **1** | **90** | **73** |

Rows where median_only is worse:

| Window | Scenario | Variable | Config | Metric | median_only | Strongest baseline | Baseline value |
|---|---|---|---|---|---|---|---|
| A | B1 | temperature | bias_+2s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B1 | temperature | bias_+2s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | temperature | bias_+2s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B1 | temperature | bias_+5s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B1 | temperature | bias_+5s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | temperature | bias_+5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.7392 [0.4052, 1.0733] |
| A | B1 | temperature | bias_+5s | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_v2_aewma_raw | 0.0674 [0.063, 0.0719] |
| A | B1 | temperature | bias_+10s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_+10s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | temperature | bias_+10s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.1404 [0.1145, 0.1664] |
| A | B1 | temperature | bias_+10s | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_v2_static_mean | 0.0687 [0.0592, 0.0782] |
| A | B1 | temperature | bias_+20s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_+20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_aewma_raw | 0.5565 [0.5405, 0.5725] |
| A | B1 | temperature | bias_+20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.1034 [0.0713, 0.1354] |
| A | B1 | temperature | bias_+20s | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_v2_static_mean | 0.0552 [0.0492, 0.0611] |
| A | B1 | humidity | bias_+5s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B1 | humidity | bias_+5s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | humidity | bias_+5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_norm | 2.4778 [1.1755, 3.7801] |
| A | B1 | humidity | bias_+5s | consensus_shift | 0.2397 [0.2079, 0.2714] | dtd_v2_aewma_norm | 0.1385 [0.1254, 0.1515] |
| A | B1 | humidity | bias_+20s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | humidity | bias_+20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_aewma_norm | 0.575 [0.5648, 0.5852] |
| A | B1 | humidity | bias_+20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_norm | 0.1004 [0.0676, 0.1331] |
| A | B1 | humidity | bias_+20s | consensus_shift | 0.2397 [0.2079, 0.2714] | dtd_v2_static_mean | 0.1225 [0.1063, 0.1386] |
| A | B1 | temperature | bias_-2s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B1 | temperature | bias_-2s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | temperature | bias_-2s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B1 | temperature | bias_-5s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B1 | temperature | bias_-5s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | temperature | bias_-5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B1 | temperature | bias_-5s | consensus_shift | 0.0989 [0.0899, 0.108] | dtd_v2_aewma_raw | 0.0701 [0.0654, 0.0748] |
| A | B1 | temperature | bias_-10s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_-10s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | temperature | bias_-10s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.1103 [0.0799, 0.1408] |
| A | B1 | temperature | bias_-10s | consensus_shift | 0.1007 [0.0909, 0.1105] | dtd_v2_static_mean | 0.0616 [0.0557, 0.0675] |
| A | B1 | temperature | bias_-20s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_-20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_aewma_raw | 0.5704 [0.5579, 0.5828] |
| A | B1 | temperature | bias_-20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.1103 [0.0799, 0.1408] |
| A | B1 | temperature | bias_-20s | consensus_shift | 0.1007 [0.0909, 0.1105] | dtd_v2_static_mean | 0.0565 [0.0509, 0.062] |
| A | B1 | humidity | bias_-5s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B1 | humidity | bias_-5s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B1 | humidity | bias_-5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_norm | 0.5116 [0.3382, 0.685] |
| A | B1 | humidity | bias_-5s | consensus_shift | 0.1982 [0.1749, 0.2214] | dtd_v2_aewma_norm | 0.137 [0.1245, 0.1495] |
| A | B1 | humidity | bias_-20s | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | humidity | bias_-20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_aewma_norm | 0.5657 [0.5526, 0.5789] |
| A | B1 | humidity | bias_-20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_norm | 0.1059 [0.0734, 0.1384] |
| A | B1 | humidity | bias_-20s | consensus_shift | 0.1982 [0.1749, 0.2214] | dtd_v2_static_mean | 0.1185 [0.1076, 0.1294] |
| A | B2 | temperature | drift_+20s_in_12h | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_+20s_in_12h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B2 | temperature | drift_+20s_in_12h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 3.1371 [2.5991, 3.675] |
| A | B2 | temperature | drift_+20s_in_12h | consensus_shift | 0.0967 [0.0854, 0.108] | dtd_v2_static_mean | 0.0616 [0.0557, 0.0674] |
| A | B2 | temperature | drift_+20s_in_48h | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_+20s_in_48h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B2 | temperature | drift_+20s_in_48h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B2 | temperature | drift_-20s_in_12h | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_-20s_in_12h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B2 | temperature | drift_-20s_in_12h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 3.1065 [2.711, 3.502] |
| A | B2 | temperature | drift_-20s_in_12h | consensus_shift | 0.0996 [0.09, 0.1092] | dtd_v2_static_mean | 0.0599 [0.0539, 0.0658] |
| A | B2 | temperature | drift_-20s_in_48h | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_-20s_in_48h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B2 | temperature | drift_-20s_in_48h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B2 | temperature | drift_-20s_in_48h | consensus_shift | 0.0963 [0.0872, 0.1053] | dtd_v2_static_mean | 0.0703 [0.0632, 0.0774] |
| A | B2 | humidity | drift_+20s_in_12h | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | humidity | drift_+20s_in_12h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B2 | humidity | drift_+20s_in_12h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_norm | 3.1225 [2.7604, 3.4846] |
| A | B2 | humidity | drift_+20s_in_12h | consensus_shift | 0.2369 [0.2058, 0.2679] | dtd_v2_static_mean | 0.1345 [0.1163, 0.1527] |
| A | B2 | humidity | drift_+20s_in_48h | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | humidity | drift_+20s_in_48h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B2 | humidity | drift_+20s_in_48h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B2 | humidity | drift_+20s_in_48h | consensus_shift | 0.2282 [0.1996, 0.2569] | dtd_v2_aewma_norm | 0.1613 [0.1464, 0.1761] |
| A | B3 | temperature | on_off_k1_m1 | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B3 | temperature | on_off_k1_m1 | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B3 | temperature | on_off_k1_m1 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B3 | temperature | on_off_k1_m3 | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B3 | temperature | on_off_k1_m3 | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B3 | temperature | on_off_k1_m3 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B3 | temperature | on_off_k1_m10 | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_static_raw | 98.8889 [96.7111, 101.0667] |
| A | B3 | temperature | on_off_k1_m10 | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B3 | temperature | on_off_k1_m10 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_static_raw | 3.3333 [-3.2, 9.8667] |
| A | B4 | temperature | collusion_A3 | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B4 | temperature | collusion_A3 | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_v2_static_raw | 1.0602 [-0.8413, 2.9617] |
| A | B4 | temperature | collusion_A3 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.1404 [0.1145, 0.1664] |
| A | B4 | temperature | collusion_A3 | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_v2_static_mean | 0.0687 [0.0592, 0.0782] |
| A | B4 | temperature | collusion_A8 | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B4 | temperature | collusion_A8 | ttd_hours | 63.7806 [55.4277, 72.1334] | dtd_v2_static_raw | 1.1559 [0.0882, 2.2236] |
| A | B4 | temperature | collusion_A8 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.2902 [0.2322, 0.3483] |
| A | B4 | temperature | collusion_A8 | consensus_shift | 0.3296 [0.3045, 0.3548] | dtd_v2_aewma_raw | 0.1232 [0.1136, 0.1329] |
| A | B4 | temperature | collusion_A16 | detection_rate | 0.0 [0.0, 0.0] | dtd_v2_aewma_norm | 100.0 [100.0, 100.0] |
| A | B4 | temperature | collusion_A16 | ttd_hours | 56.2722 [49.2946, 63.2499] | dtd_v2_static_raw | 1.17 [0.5277, 1.8123] |
| A | B4 | temperature | collusion_A16 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_v2_aewma_raw | 0.4701 [0.3833, 0.5569] |
| A | B4 | temperature | collusion_A16 | consensus_shift | 0.9372 [0.8571, 1.0174] | dtd_v2_aewma_raw | 0.1602 [0.1441, 0.1763] |

