# dtd_v2_aewma_raw vs the strongest baseline-v1 variant per metric (windows: A)

Each scorecard row and metric is compared with the baseline variant that has the best mean on that metric; verdicts use the P2-6 interval rule (non-overlapping 95% intervals).

| Metric | Better | Worse | No clear difference |
|---|---|---|---|
| detection_rate | 0 | 0 | 24 |
| ttd_hours | 0 | 3 | 21 |
| bias_at_detection_s | 0 | 1 | 5 |
| honest_fpr_round | 0 | 1 | 28 |
| honest_flag_share | 0 | 1 | 28 |
| attacker_in_consensus | 0 | 3 | 21 |
| consensus_shift | 0 | 12 | 15 |
| event_flag_share_strict | 0 | 1 | 2 |
| event_flag_share_unaffected | 0 | 1 | 0 |
| recovery_rounds | 0 | 2 | 1 |
| **all** | **0** | **25** | **145** |

Rows where dtd_v2_aewma_raw is worse:

| Window | Scenario | Variable | Config | Metric | dtd_v2_aewma_raw | Strongest baseline | Baseline value |
|---|---|---|---|---|---|---|---|
| A | B1 | temperature | bias_+20s | consensus_shift | 0.0947 [0.0898, 0.0995] | dtd_static_mean | 0.0553 [0.0494, 0.0613] |
| A | B1 | humidity | bias_+20s | ttd_hours | 1.137 [1.1218, 1.1522] | dtd_aewma_norm | 0.575 [0.5648, 0.5852] |
| A | B1 | humidity | bias_+20s | attacker_in_consensus | 0.2684 [0.2043, 0.3325] | dtd_aewma_norm | 0.1036 [0.0715, 0.1356] |
| A | B1 | humidity | bias_+20s | consensus_shift | 0.2169 [0.1968, 0.2371] | dtd_static_mean | 0.1224 [0.1062, 0.1386] |
| A | B1 | temperature | bias_-10s | consensus_shift | 0.0784 [0.0737, 0.0831] | dtd_static_mean | 0.0608 [0.0547, 0.0668] |
| A | B1 | temperature | bias_-20s | consensus_shift | 0.0935 [0.089, 0.0981] | dtd_static_mean | 0.0561 [0.0505, 0.0617] |
| A | B1 | humidity | bias_-5s | attacker_in_consensus | 0.7257 [0.6015, 0.8499] | dtd_aewma_norm | 0.4463 [0.3136, 0.5791] |
| A | B1 | humidity | bias_-20s | ttd_hours | 1.113 [1.0905, 1.1354] | dtd_aewma_norm | 0.5657 [0.5526, 0.5789] |
| A | B1 | humidity | bias_-20s | attacker_in_consensus | 0.2581 [0.206, 0.3102] | dtd_aewma_norm | 0.106 [0.0735, 0.1385] |
| A | B1 | humidity | bias_-20s | consensus_shift | 0.2163 [0.1952, 0.2373] | dtd_static_mean | 0.1185 [0.1076, 0.1294] |
| A | B2 | temperature | drift_+20s_in_12h | consensus_shift | 0.1024 [0.0966, 0.1081] | dtd_static_mean | 0.0615 [0.0556, 0.0674] |
| A | B2 | temperature | drift_-20s_in_12h | consensus_shift | 0.1024 [0.0965, 0.1083] | dtd_static_mean | 0.0595 [0.0535, 0.0655] |
| A | B2 | temperature | drift_-20s_in_48h | consensus_shift | 0.0828 [0.0773, 0.0883] | dtd_static_mean | 0.07 [0.0629, 0.0772] |
| A | B2 | humidity | drift_+20s_in_12h | ttd_hours | 6.4722 [6.2978, 6.6467] | dtd_aewma_norm | 5.9694 [5.7999, 6.139] |
| A | B2 | humidity | drift_+20s_in_12h | bias_at_detection_s | 10.6481 [10.3574, 10.9389] | dtd_aewma_norm | 9.8102 [9.5276, 10.0928] |
| A | B2 | humidity | drift_+20s_in_12h | consensus_shift | 0.2181 [0.198, 0.2383] | dtd_static_mean | 0.1343 [0.116, 0.1525] |
| A | B3 | temperature | on_off_k1_m3 | consensus_shift | 0.0559 [0.0526, 0.0593] | dtd_static_mean | 0.0317 [0.0293, 0.0341] |
| A | B3 | temperature | on_off_k1_m10 | consensus_shift | 0.0304 [0.0274, 0.0335] | dtd_static_mean | 0.0117 [0.0094, 0.014] |
| A | B5 | temperature | event_gradient | honest_fpr_round | 2.6596 [1.8326, 3.4865] | dtd_static_mean | 0.0 [0.0, 0.0] |
| A | B5 | temperature | event_gradient | honest_flag_share | 0.0468 [0.0328, 0.0607] | dtd_static_mean | 0.0 [0.0, 0.0] |
| A | B5 | temperature | event_gradient | event_flag_share_strict | 10.6944 [8.0335, 13.3554] | dtd_static_mean | 0.0 [0.0, 0.0] |
| A | B5 | temperature | event_gradient | event_flag_share_unaffected | 55.0 [37.2005, 72.7995] | dtd_static_mean | 0.0 [0.0, 0.0] |
| A | B5 | temperature | event_gradient | recovery_rounds | 8.8333 [7.2634, 10.4033] | dtd_static_mean | 1.6333 [0.392, 2.8747] |
| A | B5 | temperature | event_noise_burst | consensus_shift | 2.3498 [2.1298, 2.5699] | dtd_static_mean | 1.3822 [1.2813, 1.4832] |
| A | B5 | temperature | event_noise_burst | recovery_rounds | 8.3 [6.7076, 9.8925] | dtd_static_mean | 1.0 [1.0, 1.0] |

