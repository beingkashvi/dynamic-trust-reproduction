# median_only vs the strongest baseline-v1 variant per metric (windows: A)

Each scorecard row and metric is compared with the baseline variant that has the best mean on that metric; verdicts use the P2-6 interval rule (non-overlapping 95% intervals).

| Metric | Better | Worse | No clear difference |
|---|---|---|---|
| detection_rate | 0 | 20 | 4 |
| ttd_hours | 0 | 17 | 7 |
| honest_fpr_round | 0 | 0 | 29 |
| honest_flag_share | 0 | 0 | 29 |
| attacker_in_consensus | 0 | 24 | 0 |
| consensus_shift | 1 | 18 | 8 |
| event_flag_share_strict | 0 | 0 | 3 |
| event_flag_share_unaffected | 0 | 0 | 1 |
| recovery_rounds | 0 | 0 | 3 |
| **all** | **1** | **79** | **84** |

Rows where median_only is worse:

| Window | Scenario | Variable | Config | Metric | median_only | Strongest baseline | Baseline value |
|---|---|---|---|---|---|---|---|
| A | B1 | temperature | bias_+2s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 6.6667 [1.8138, 11.5195] |
| A | B1 | temperature | bias_+2s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 84.5252 [79.1868, 89.8636] |
| A | B1 | temperature | bias_+5s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 21.1111 [10.0435, 32.1788] |
| A | B1 | temperature | bias_+5s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 49.3528 [42.1171, 56.5885] |
| A | B1 | temperature | bias_+5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.6841 [0.3896, 0.9786] |
| A | B1 | temperature | bias_+5s | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_aewma_norm | 0.0757 [0.0712, 0.0803] |
| A | B1 | temperature | bias_+10s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_+10s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 1.3241 [1.11, 1.5382] |
| A | B1 | temperature | bias_+10s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.1404 [0.1145, 0.1664] |
| A | B1 | temperature | bias_+10s | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_static_mean | 0.0685 [0.0591, 0.0778] |
| A | B1 | temperature | bias_+20s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_+20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 0.5574 [0.5415, 0.5733] |
| A | B1 | temperature | bias_+20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.1065 [0.0753, 0.1378] |
| A | B1 | temperature | bias_+20s | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_static_mean | 0.0553 [0.0494, 0.0613] |
| A | B1 | humidity | bias_+5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 2.1764 [0.995, 3.3579] |
| A | B1 | humidity | bias_+5s | consensus_shift | 0.2397 [0.2079, 0.2714] | dtd_aewma_norm | 0.1505 [0.1357, 0.1653] |
| A | B1 | humidity | bias_+20s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | humidity | bias_+20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_norm | 0.575 [0.5648, 0.5852] |
| A | B1 | humidity | bias_+20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 0.1036 [0.0715, 0.1356] |
| A | B1 | humidity | bias_+20s | consensus_shift | 0.2397 [0.2079, 0.2714] | dtd_static_mean | 0.1224 [0.1062, 0.1386] |
| A | B1 | temperature | bias_-2s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 92.2869 [89.9355, 94.6383] |
| A | B1 | temperature | bias_-5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 3.5982 [2.0399, 5.1565] |
| A | B1 | temperature | bias_-5s | consensus_shift | 0.0989 [0.0899, 0.108] | dtd_aewma_norm | 0.0764 [0.0719, 0.0809] |
| A | B1 | temperature | bias_-10s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_-10s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 1.5204 [1.1382, 1.9025] |
| A | B1 | temperature | bias_-10s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.1142 [0.0847, 0.1438] |
| A | B1 | temperature | bias_-10s | consensus_shift | 0.1007 [0.0909, 0.1105] | dtd_static_mean | 0.0608 [0.0547, 0.0668] |
| A | B1 | temperature | bias_-20s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | temperature | bias_-20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 0.5704 [0.5569, 0.5839] |
| A | B1 | temperature | bias_-20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.1042 [0.0721, 0.1362] |
| A | B1 | temperature | bias_-20s | consensus_shift | 0.1007 [0.0909, 0.1105] | dtd_static_mean | 0.0561 [0.0505, 0.0617] |
| A | B1 | humidity | bias_-5s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 8.8889 [2.6763, 15.1014] |
| A | B1 | humidity | bias_-5s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 0.4463 [0.3136, 0.5791] |
| A | B1 | humidity | bias_-5s | consensus_shift | 0.1982 [0.1749, 0.2214] | dtd_aewma_norm | 0.1504 [0.1362, 0.1647] |
| A | B1 | humidity | bias_-20s | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B1 | humidity | bias_-20s | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_norm | 0.5657 [0.5526, 0.5789] |
| A | B1 | humidity | bias_-20s | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 0.106 [0.0735, 0.1385] |
| A | B1 | humidity | bias_-20s | consensus_shift | 0.1982 [0.1749, 0.2214] | dtd_static_mean | 0.1185 [0.1076, 0.1294] |
| A | B2 | temperature | drift_+20s_in_12h | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_+20s_in_12h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 5.5731 [5.3747, 5.7716] |
| A | B2 | temperature | drift_+20s_in_12h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 3.1688 [2.6203, 3.7173] |
| A | B2 | temperature | drift_+20s_in_12h | consensus_shift | 0.0967 [0.0854, 0.108] | dtd_static_mean | 0.0615 [0.0556, 0.0674] |
| A | B2 | temperature | drift_+20s_in_48h | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_+20s_in_48h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 20.0611 [18.9978, 21.1245] |
| A | B2 | temperature | drift_+20s_in_48h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 11.509 [9.4739, 13.544] |
| A | B2 | temperature | drift_-20s_in_12h | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_-20s_in_12h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 6.0519 [5.8109, 6.2928] |
| A | B2 | temperature | drift_-20s_in_12h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 3.0832 [2.687, 3.4794] |
| A | B2 | temperature | drift_-20s_in_12h | consensus_shift | 0.0996 [0.09, 0.1092] | dtd_static_mean | 0.0595 [0.0535, 0.0655] |
| A | B2 | temperature | drift_-20s_in_48h | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | temperature | drift_-20s_in_48h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_norm | 21.4926 [20.9874, 21.9978] |
| A | B2 | temperature | drift_-20s_in_48h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 12.6377 [10.7822, 14.4933] |
| A | B2 | temperature | drift_-20s_in_48h | consensus_shift | 0.0963 [0.0872, 0.1053] | dtd_static_mean | 0.07 [0.0629, 0.0772] |
| A | B2 | humidity | drift_+20s_in_12h | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | humidity | drift_+20s_in_12h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_norm | 5.9694 [5.7999, 6.139] |
| A | B2 | humidity | drift_+20s_in_12h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 3.1552 [2.7808, 3.5295] |
| A | B2 | humidity | drift_+20s_in_12h | consensus_shift | 0.2369 [0.2058, 0.2679] | dtd_static_mean | 0.1343 [0.116, 0.1525] |
| A | B2 | humidity | drift_+20s_in_48h | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B2 | humidity | drift_+20s_in_48h | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_norm | 21.55 [21.0695, 22.0305] |
| A | B2 | humidity | drift_+20s_in_48h | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_norm | 12.3798 [10.5682, 14.1914] |
| A | B2 | humidity | drift_+20s_in_48h | consensus_shift | 0.2282 [0.1996, 0.2569] | dtd_static_mean | 0.1691 [0.1479, 0.1904] |
| A | B3 | temperature | on_off_k1_m1 | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_raw | 23.3333 [12.4144, 34.2522] |
| A | B3 | temperature | on_off_k1_m1 | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 48.962 [41.7015, 56.2226] |
| A | B3 | temperature | on_off_k1_m1 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 36.0539 [34.4062, 37.7016] |
| A | B3 | temperature | on_off_k1_m3 | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 6.6667 [1.8138, 11.5195] |
| A | B3 | temperature | on_off_k1_m3 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 82.1326 [80.1649, 84.1003] |
| A | B3 | temperature | on_off_k1_m10 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 96.3919 [94.9392, 97.8446] |
| A | B4 | temperature | collusion_A3 | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B4 | temperature | collusion_A3 | ttd_hours | 64.0667 [56.615, 71.5183] | dtd_aewma_raw | 1.3241 [1.11, 1.5382] |
| A | B4 | temperature | collusion_A3 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.1404 [0.1145, 0.1664] |
| A | B4 | temperature | collusion_A3 | consensus_shift | 0.0977 [0.0864, 0.109] | dtd_static_mean | 0.0685 [0.0591, 0.0778] |
| A | B4 | temperature | collusion_A8 | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B4 | temperature | collusion_A8 | ttd_hours | 63.7806 [55.4277, 72.1334] | dtd_aewma_raw | 1.791 [1.5847, 1.9973] |
| A | B4 | temperature | collusion_A8 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.3017 [0.2427, 0.3607] |
| A | B4 | temperature | collusion_A8 | consensus_shift | 0.3296 [0.3045, 0.3548] | dtd_aewma_norm | 0.1219 [0.1133, 0.1306] |
| A | B4 | temperature | collusion_A16 | detection_rate | 0.0 [0.0, 0.0] | dtd_aewma_norm | 100.0 [100.0, 100.0] |
| A | B4 | temperature | collusion_A16 | ttd_hours | 56.2722 [49.2946, 63.2499] | dtd_aewma_raw | 2.1035 [1.9653, 2.2416] |
| A | B4 | temperature | collusion_A16 | attacker_in_consensus | 100.0 [100.0, 100.0] | dtd_aewma_raw | 0.512 [0.4304, 0.5937] |
| A | B4 | temperature | collusion_A16 | consensus_shift | 0.9372 [0.8571, 1.0174] | dtd_aewma_norm | 0.1544 [0.1401, 0.1687] |

