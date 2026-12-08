# Generated result tables

Means over replication units with 95% percentile-bootstrap CIs; p = Holm-adjusted two-sided Wilcoxon signed-rank test, paired by unit, against B (efficiency-only LP).

## Real data

| Policy | Mean wait (h) | SLA failures (%) | Worst-quartile SLA failures (%) | Best-worst gap (pp) | Gini (NTA waits) | Utilisation (%) | Price of fairness (%) | p vs B (worst-q SLA failures, Holm) |
|---|---|---|---|---|---|---|---|---|
| A. FCFS (no optimisation) | 33.5 [15.3, 52.4] | 16.3 [4.2, 31.8] | 18.0 [4.8, 35.3] | 2.3 [0.5, 4.7] | 0.099 [0.080, 0.120] | 78.5 [62.0, 92.8] | -4.8 [-6.7, -2.8] | 1.000 |
| B. Efficiency-only LP | 35.8 [16.9, 56.2] | 18.4 [5.3, 33.5] | 19.8 [6.5, 35.2] | 2.4 [0.8, 4.9] | 0.105 [0.086, 0.127] | 78.4 [61.9, 92.7] | 0.0 [0.0, 0.0] | — |
| C. Fair LP, observed demand ε=0 | 34.8 [16.1, 54.5] | 17.8 [5.2, 32.6] | 19.2 [5.9, 35.1] | 2.2 [0.8, 3.8] | 0.108 [0.092, 0.127] | 78.4 [62.0, 92.4] | -1.6 [-2.8, -0.5] | 1.000 |
| C. Fair LP, observed demand ε=0.1 | 34.9 [16.2, 54.9] | 17.8 [5.0, 32.4] | 19.1 [5.7, 35.0] | 1.9 [0.6, 3.4] | 0.107 [0.091, 0.126] | 78.4 [62.1, 92.6] | -1.5 [-2.6, -0.6] | 1.000 |
| C. Fair LP, observed demand ε=0.25 | 34.8 [15.9, 54.7] | 17.7 [5.1, 32.1] | 19.6 [5.7, 35.4] | 2.7 [1.0, 4.4] | 0.108 [0.090, 0.129] | 78.5 [61.8, 92.6] | -1.7 [-2.8, -0.7] | 1.000 |
| C. Fair LP, observed demand ε=0.5 | 35.0 [16.5, 54.3] | 17.9 [4.1, 32.5] | 19.8 [5.9, 36.0] | 2.8 [1.0, 4.8] | 0.109 [0.090, 0.129] | 78.4 [62.3, 92.8] | -1.4 [-2.4, -0.5] | 1.000 |
| D. Fair LP, corrected demand ε=0 | 34.8 [16.3, 54.4] | 17.8 [5.2, 32.6] | 18.9 [5.7, 34.3] | 2.6 [1.3, 3.7] | 0.109 [0.092, 0.128] | 78.6 [62.6, 92.7] | -1.2 [-2.7, 0.4] | 1.000 |
| D. Fair LP, corrected demand ε=0.1 | 34.8 [16.0, 54.0] | 17.8 [5.1, 32.4] | 18.7 [5.9, 34.5] | 1.7 [0.6, 3.0] | 0.106 [0.090, 0.126] | 78.7 [62.4, 92.8] | -1.8 [-2.9, -0.8] | 0.688 |
| D. Fair LP, corrected demand ε=0.25 | 34.7 [16.2, 54.8] | 17.7 [5.2, 32.1] | 19.2 [5.7, 34.9] | 2.3 [0.8, 4.0] | 0.107 [0.090, 0.127] | 78.7 [62.6, 92.9] | -1.8 [-3.1, -0.7] | 1.000 |
| D. Fair LP, corrected demand ε=0.5 | 34.7 [16.3, 54.6] | 17.7 [5.0, 32.4] | 19.6 [5.9, 35.3] | 2.8 [1.1, 4.6] | 0.107 [0.089, 0.127] | 78.6 [62.3, 92.8] | -1.9 [-2.9, -0.9] | 1.000 |
| E. Efficiency LP, corrected demand | 35.8 [16.5, 56.4] | 18.4 [4.6, 33.0] | 19.8 [6.2, 35.2] | 2.4 [0.8, 4.8] | 0.105 [0.085, 0.127] | 78.7 [62.6, 92.7] | 0.0 [0.0, 0.0] | 1.000 |
| Max-min LP, corrected | 34.9 [16.3, 54.6] | 17.8 [4.0, 32.4] | 18.9 [5.8, 33.8] | 2.6 [1.3, 3.7] | 0.108 [0.092, 0.127] | 78.7 [62.4, 92.9] | -1.5 [-2.7, -0.4] | 0.938 |
| Max-min LP, observed | 34.9 [16.9, 55.1] | 17.7 [4.7, 32.0] | 18.9 [6.1, 34.7] | 1.9 [0.6, 3.5] | 0.108 [0.091, 0.126] | 78.4 [62.1, 92.7] | -1.5 [-2.7, -0.4] | 0.375 |

## Synthetic data

| Policy | Mean wait (h) | True problems unresolved (%) | Worst-quartile unresolved (%) | Unresolved gap (pp) | SLA failures (%) | Worst-quartile SLA failures (%) | Best-worst gap (pp) | Gini (NTA waits) | Utilisation (%) | Price of fairness (%) | p vs B (worst-q unresolved, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A. FCFS (no optimisation) | 43.5 [42.9, 44.1] | 66.3 [66.2, 66.4] | 74.2 [74.1, 74.3] | 34.3 [34.0, 34.6] | 25.8 [25.4, 26.3] | 29.2 [28.7, 29.7] | 6.5 [6.2, 6.7] | 0.058 [0.056, 0.060] | 72.0 [71.9, 72.1] | -24.1 [-24.5, -23.6] | 0.023 |
| B. Efficiency-only LP | 57.3 [56.3, 58.4] | 67.4 [67.3, 67.5] | 75.4 [75.3, 75.5] | 35.1 [34.8, 35.4] | 32.5 [31.9, 33.2] | 36.7 [35.9, 37.5] | 8.9 [8.5, 9.3] | 0.074 [0.073, 0.076] | 72.1 [72.1, 72.2] | 0.0 [0.0, 0.0] | — |
| C. Fair LP, observed demand ε=0 | 51.8 [51.0, 52.6] | 67.0 [66.9, 67.1] | 74.7 [74.6, 74.8] | 33.7 [33.4, 33.9] | 30.5 [29.9, 31.0] | 33.0 [32.4, 33.7] | 5.2 [5.0, 5.5] | 0.103 [0.101, 0.105] | 72.1 [72.0, 72.1] | -9.5 [-10.1, -9.0] | 0.023 |
| C. Fair LP, observed demand ε=0.1 | 51.8 [50.9, 52.5] | 66.9 [66.9, 67.0] | 74.6 [74.5, 74.7] | 33.7 [33.4, 33.9] | 30.4 [29.8, 31.0] | 32.5 [31.8, 33.1] | 4.7 [4.5, 4.9] | 0.100 [0.098, 0.101] | 72.0 [72.0, 72.1] | -9.7 [-10.2, -9.2] | 0.023 |
| C. Fair LP, observed demand ε=0.25 | 52.0 [51.1, 52.8] | 67.0 [66.9, 67.0] | 74.6 [74.5, 74.7] | 33.6 [33.3, 33.9] | 30.5 [29.9, 31.1] | 32.5 [31.9, 33.0] | 4.8 [4.5, 5.0] | 0.098 [0.096, 0.100] | 72.0 [72.0, 72.1] | -9.3 [-9.7, -8.9] | 0.023 |
| C. Fair LP, observed demand ε=0.5 | 52.2 [51.4, 52.9] | 67.0 [66.9, 67.1] | 74.6 [74.5, 74.7] | 33.7 [33.4, 34.0] | 30.7 [30.1, 31.2] | 32.5 [31.9, 33.0] | 4.7 [4.5, 4.9] | 0.097 [0.096, 0.099] | 72.1 [72.0, 72.1] | -9.0 [-9.4, -8.6] | 0.023 |
| D. Fair LP, corrected demand ε=0 | 55.6 [54.6, 56.5] | 62.8 [62.7, 62.9] | 67.3 [67.2, 67.4] | 19.6 [19.3, 19.9] | 31.3 [30.7, 31.9] | 41.8 [41.1, 42.4] | 20.8 [20.4, 21.2] | 0.153 [0.152, 0.154] | 80.8 [80.6, 80.9] | -3.0 [-3.5, -2.6] | 0.023 |
| D. Fair LP, corrected demand ε=0.1 | 54.7 [53.7, 55.7] | 62.9 [62.8, 63.0] | 67.7 [67.6, 67.8] | 20.7 [20.4, 21.1] | 31.2 [30.5, 31.8] | 40.5 [39.8, 41.2] | 17.9 [17.5, 18.3] | 0.139 [0.137, 0.140] | 80.8 [80.7, 80.9] | -4.6 [-4.9, -4.1] | 0.023 |
| D. Fair LP, corrected demand ε=0.25 | 53.7 [52.8, 54.7] | 63.0 [62.9, 63.1] | 68.2 [68.1, 68.3] | 22.2 [21.9, 22.5] | 31.0 [30.4, 31.6] | 38.7 [38.0, 39.3] | 14.1 [13.6, 14.4] | 0.121 [0.119, 0.122] | 80.8 [80.7, 81.0] | -6.2 [-6.5, -5.9] | 0.023 |
| D. Fair LP, corrected demand ε=0.5 | 52.9 [52.0, 53.7] | 63.3 [63.2, 63.4] | 69.0 [68.9, 69.1] | 24.5 [24.3, 24.8] | 30.8 [30.3, 31.4] | 35.8 [35.1, 36.3] | 8.4 [8.1, 8.7] | 0.102 [0.101, 0.104] | 80.6 [80.5, 80.7] | -7.8 [-8.1, -7.4] | 0.023 |
| E. Efficiency LP, corrected demand | 57.3 [56.3, 58.4] | 64.2 [64.1, 64.3] | 71.4 [71.2, 71.5] | 31.2 [30.9, 31.4] | 32.5 [31.8, 33.2] | 36.7 [35.9, 37.5] | 8.9 [8.5, 9.3] | 0.074 [0.073, 0.076] | 80.3 [80.1, 80.4] | 0.0 [0.0, 0.0] | 0.023 |
| Max-min LP, corrected | 55.5 [54.5, 56.4] | 62.8 [62.7, 62.9] | 67.3 [67.2, 67.4] | 19.6 [19.3, 20.0] | 31.3 [30.7, 31.9] | 41.7 [41.1, 42.4] | 20.8 [20.4, 21.2] | 0.153 [0.151, 0.154] | 80.9 [80.8, 81.0] | -3.2 [-3.6, -2.8] | 0.023 |
| Max-min LP, observed | 51.8 [51.0, 52.6] | 67.0 [66.9, 67.1] | 74.7 [74.6, 74.8] | 33.7 [33.4, 34.0] | 30.5 [29.8, 31.0] | 33.0 [32.4, 33.7] | 5.2 [5.0, 5.5] | 0.103 [0.101, 0.104] | 72.1 [72.0, 72.1] | -9.6 [-10.1, -9.1] | 0.023 |

## Paired tests vs B (main study)

| dataset | policy_key | metric | n | baseline_mean | policy_mean | diff_mean | diff_ci_lo | diff_ci_hi | wins | losses | wilcoxon_p | holm_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | efficiency_lp-corrected | mean_wait_h | 8 | 35.7528 | 35.7528 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | p90_wait_h | 8 | 77.5164 | 77.5164 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | sla_fail_share | 8 | 0.184 | 0.184 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | sla_fail_share_worst_q | 8 | 0.1976 | 0.1976 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | sla_fail_share_gap | 8 | 0.0243 | 0.0243 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | mean_wait_h_worst_q | 8 | 37.2268 | 37.2269 | 0.0001 | 0.0 | 0.0002 | 0 | 1 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | mean_wait_h_gap | 8 | 2.6822 | 2.6823 | 0.0001 | 0.0 | 0.0004 | 0 | 1 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | mean_wait_h_ratio | 8 | 1.067 | 1.067 | 0.0 | 0.0 | 0.0 | 0 | 1 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | gini_nta_wait | 8 | 0.1052 | 0.1052 | 0.0 | 0.0 | 0.0 | 0 | 1 | 1.0 | 1.0 |
| real | efficiency_lp-corrected | utilisation | 8 | 0.7845 | 0.7866 | 0.0021 | 0.0008 | 0.0036 | 0 | 8 | 0.0078 | 0.0938 |
| real | efficiency_lp-corrected | proactive_inspections | 8 | 0.0 | 73.5 | 73.5 | 29.6219 | 123.7531 | 0 | 8 | 0.0078 | 0.0938 |
| real | efficiency_lp-corrected | pof_mean_wait | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-corrected-e0 | mean_wait_h | 8 | 35.7528 | 34.7943 | -0.9584 | -1.8382 | -0.2132 | 5 | 3 | 0.1094 | 0.3281 |
| real | fair_lp-corrected-e0 | p90_wait_h | 8 | 77.5164 | 73.8238 | -3.6926 | -6.4896 | -1.2009 | 6 | 2 | 0.0391 | 0.2812 |
| real | fair_lp-corrected-e0 | sla_fail_share | 8 | 0.184 | 0.1777 | -0.0063 | -0.0108 | -0.0026 | 6 | 0 | 0.0312 | 0.375 |
| real | fair_lp-corrected-e0 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1889 | -0.0087 | -0.019 | -0.0006 | 5 | 1 | 0.1562 | 1.0 |
| real | fair_lp-corrected-e0 | sla_fail_share_gap | 8 | 0.0243 | 0.0257 | 0.0015 | -0.016 | 0.0133 | 1 | 5 | 0.4375 | 1.0 |
| real | fair_lp-corrected-e0 | mean_wait_h_worst_q | 8 | 37.2268 | 36.0118 | -1.2151 | -2.4509 | -0.1308 | 5 | 3 | 0.25 | 1.0 |
| real | fair_lp-corrected-e0 | mean_wait_h_gap | 8 | 2.6822 | 2.8882 | 0.206 | -1.5673 | 1.5355 | 1 | 7 | 0.1953 | 1.0 |
| real | fair_lp-corrected-e0 | mean_wait_h_ratio | 8 | 1.067 | 1.0952 | 0.0282 | -0.0099 | 0.0566 | 1 | 7 | 0.1953 | 1.0 |
| real | fair_lp-corrected-e0 | gini_nta_wait | 8 | 0.1052 | 0.1088 | 0.0036 | -0.0012 | 0.0084 | 2 | 6 | 0.25 | 1.0 |
| real | fair_lp-corrected-e0 | utilisation | 8 | 0.7845 | 0.7863 | 0.0018 | 0.0007 | 0.0031 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0 | proactive_inspections | 8 | 0.0 | 75.75 | 75.75 | 31.25 | 125.5031 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0 | pof_mean_wait | 8 | 0.0 | -0.0119 | -0.0119 | -0.0271 | 0.0052 | 5 | 3 | 0.1953 | 0.3906 |
| real | fair_lp-corrected-e0.1 | mean_wait_h | 8 | 35.7528 | 34.7644 | -0.9884 | -1.9144 | -0.2397 | 7 | 1 | 0.0156 | 0.1719 |
| real | fair_lp-corrected-e0.1 | p90_wait_h | 8 | 77.5164 | 73.6374 | -3.8789 | -6.6709 | -1.3427 | 7 | 1 | 0.0156 | 0.1719 |
| real | fair_lp-corrected-e0.1 | sla_fail_share | 8 | 0.184 | 0.1778 | -0.0062 | -0.0105 | -0.0018 | 5 | 1 | 0.0625 | 0.375 |
| real | fair_lp-corrected-e0.1 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1869 | -0.0108 | -0.0167 | -0.0044 | 5 | 1 | 0.0625 | 0.6875 |
| real | fair_lp-corrected-e0.1 | sla_fail_share_gap | 8 | 0.0243 | 0.017 | -0.0073 | -0.0235 | 0.0057 | 4 | 2 | 0.5625 | 1.0 |
| real | fair_lp-corrected-e0.1 | mean_wait_h_worst_q | 8 | 37.2268 | 35.5852 | -1.6416 | -2.7416 | -0.6224 | 7 | 1 | 0.0156 | 0.1719 |
| real | fair_lp-corrected-e0.1 | mean_wait_h_gap | 8 | 2.6822 | 1.647 | -1.0352 | -2.7922 | 0.0961 | 6 | 2 | 0.1484 | 1.0 |
| real | fair_lp-corrected-e0.1 | mean_wait_h_ratio | 8 | 1.067 | 1.0493 | -0.0177 | -0.0499 | 0.0054 | 6 | 2 | 0.25 | 1.0 |
| real | fair_lp-corrected-e0.1 | gini_nta_wait | 8 | 0.1052 | 0.1064 | 0.0012 | -0.0028 | 0.0056 | 3 | 5 | 0.6406 | 1.0 |
| real | fair_lp-corrected-e0.1 | utilisation | 8 | 0.7845 | 0.7866 | 0.0021 | 0.0008 | 0.0035 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0.1 | proactive_inspections | 8 | 0.0 | 71.875 | 71.875 | 29.0 | 121.375 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0.1 | pof_mean_wait | 8 | 0.0 | -0.0183 | -0.0183 | -0.0292 | -0.0081 | 7 | 1 | 0.0156 | 0.1719 |
| real | fair_lp-corrected-e0.25 | mean_wait_h | 8 | 35.7528 | 34.7438 | -1.009 | -1.9084 | -0.2526 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-corrected-e0.25 | p90_wait_h | 8 | 77.5164 | 73.812 | -3.7044 | -6.3392 | -1.3959 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-corrected-e0.25 | sla_fail_share | 8 | 0.184 | 0.1766 | -0.0074 | -0.0119 | -0.0035 | 6 | 0 | 0.0312 | 0.375 |
| real | fair_lp-corrected-e0.25 | sla_fail_share_worst_q | 8 | 0.1976 | 0.192 | -0.0056 | -0.0134 | 0.0023 | 4 | 2 | 0.2188 | 1.0 |
| real | fair_lp-corrected-e0.25 | sla_fail_share_gap | 8 | 0.0243 | 0.0226 | -0.0017 | -0.0184 | 0.0122 | 3 | 3 | 1.0 | 1.0 |
| real | fair_lp-corrected-e0.25 | mean_wait_h_worst_q | 8 | 37.2268 | 36.6457 | -0.5812 | -1.1078 | -0.149 | 7 | 0 | 0.0156 | 0.1719 |
| real | fair_lp-corrected-e0.25 | mean_wait_h_gap | 8 | 2.6822 | 2.8941 | 0.2118 | -1.1915 | 1.3954 | 3 | 4 | 0.5781 | 1.0 |
| real | fair_lp-corrected-e0.25 | mean_wait_h_ratio | 8 | 1.067 | 1.07 | 0.003 | -0.0239 | 0.0241 | 2 | 5 | 0.5781 | 1.0 |
| real | fair_lp-corrected-e0.25 | gini_nta_wait | 8 | 0.1052 | 0.1074 | 0.0022 | -0.0016 | 0.0059 | 2 | 5 | 0.375 | 1.0 |
| real | fair_lp-corrected-e0.25 | utilisation | 8 | 0.7845 | 0.7866 | 0.0021 | 0.0008 | 0.0035 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0.25 | proactive_inspections | 8 | 0.0 | 73.125 | 73.125 | 29.75 | 121.8781 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0.25 | pof_mean_wait | 8 | 0.0 | -0.0185 | -0.0185 | -0.0306 | -0.0071 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-corrected-e0.5 | mean_wait_h | 8 | 35.7528 | 34.7256 | -1.0271 | -1.8484 | -0.3073 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-corrected-e0.5 | p90_wait_h | 8 | 77.5164 | 73.9979 | -3.5185 | -6.0854 | -1.1852 | 5 | 2 | 0.0781 | 0.2812 |
| real | fair_lp-corrected-e0.5 | sla_fail_share | 8 | 0.184 | 0.1769 | -0.0071 | -0.011 | -0.0034 | 6 | 0 | 0.0312 | 0.375 |
| real | fair_lp-corrected-e0.5 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1961 | -0.0015 | -0.01 | 0.0063 | 3 | 3 | 0.8438 | 1.0 |
| real | fair_lp-corrected-e0.5 | sla_fail_share_gap | 8 | 0.0243 | 0.0275 | 0.0032 | -0.0139 | 0.0185 | 2 | 4 | 0.6875 | 1.0 |
| real | fair_lp-corrected-e0.5 | mean_wait_h_worst_q | 8 | 37.2268 | 36.7565 | -0.4703 | -1.0651 | -0.0452 | 5 | 1 | 0.0938 | 0.75 |
| real | fair_lp-corrected-e0.5 | mean_wait_h_gap | 8 | 2.6822 | 3.1778 | 0.4956 | -0.9229 | 1.7856 | 3 | 4 | 0.6875 | 1.0 |
| real | fair_lp-corrected-e0.5 | mean_wait_h_ratio | 8 | 1.067 | 1.0775 | 0.0105 | -0.0158 | 0.0345 | 3 | 4 | 0.5781 | 1.0 |
| real | fair_lp-corrected-e0.5 | gini_nta_wait | 8 | 0.1052 | 0.1069 | 0.0017 | -0.0015 | 0.0053 | 4 | 3 | 0.6875 | 1.0 |
| real | fair_lp-corrected-e0.5 | utilisation | 8 | 0.7845 | 0.7865 | 0.002 | 0.0008 | 0.0035 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0.5 | proactive_inspections | 8 | 0.0 | 74.0 | 74.0 | 30.375 | 125.1312 | 0 | 8 | 0.0078 | 0.0938 |
| real | fair_lp-corrected-e0.5 | pof_mean_wait | 8 | 0.0 | -0.019 | -0.019 | -0.0293 | -0.0087 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-raw-e0 | mean_wait_h | 8 | 35.7528 | 34.8268 | -0.926 | -1.9013 | -0.174 | 5 | 2 | 0.0781 | 0.3125 |
| real | fair_lp-raw-e0 | p90_wait_h | 8 | 77.5164 | 73.8688 | -3.6476 | -6.3336 | -1.2559 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-raw-e0 | sla_fail_share | 8 | 0.184 | 0.1776 | -0.0064 | -0.0113 | -0.0016 | 5 | 1 | 0.0625 | 0.375 |
| real | fair_lp-raw-e0 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1915 | -0.0061 | -0.0118 | -0.0009 | 4 | 2 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0 | sla_fail_share_gap | 8 | 0.0243 | 0.022 | -0.0023 | -0.015 | 0.0076 | 3 | 3 | 1.0 | 1.0 |
| real | fair_lp-raw-e0 | mean_wait_h_worst_q | 8 | 37.2268 | 36.1343 | -1.0925 | -1.7659 | -0.3957 | 5 | 3 | 0.1094 | 0.7656 |
| real | fair_lp-raw-e0 | mean_wait_h_gap | 8 | 2.6822 | 1.9949 | -0.6873 | -1.6679 | -0.0148 | 5 | 3 | 0.25 | 1.0 |
| real | fair_lp-raw-e0 | mean_wait_h_ratio | 8 | 1.067 | 1.0476 | -0.0194 | -0.042 | 0.0002 | 5 | 3 | 0.25 | 1.0 |
| real | fair_lp-raw-e0 | gini_nta_wait | 8 | 0.1052 | 0.108 | 0.0028 | -0.0014 | 0.0075 | 2 | 6 | 0.3828 | 1.0 |
| real | fair_lp-raw-e0 | utilisation | 8 | 0.7845 | 0.7844 | -0.0 | -0.0002 | 0.0001 | 3 | 4 | 1.0 | 1.0 |
| real | fair_lp-raw-e0 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0 | pof_mean_wait | 8 | 0.0 | -0.0162 | -0.0162 | -0.0283 | -0.005 | 5 | 2 | 0.0781 | 0.3125 |
| real | fair_lp-raw-e0.1 | mean_wait_h | 8 | 35.7528 | 34.8997 | -0.853 | -1.6723 | -0.1718 | 7 | 0 | 0.0156 | 0.1719 |
| real | fair_lp-raw-e0.1 | p90_wait_h | 8 | 77.5164 | 73.9651 | -3.5512 | -6.1432 | -1.2087 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-raw-e0.1 | sla_fail_share | 8 | 0.184 | 0.1781 | -0.0059 | -0.01 | -0.0023 | 6 | 0 | 0.0312 | 0.375 |
| real | fair_lp-raw-e0.1 | sla_fail_share_worst_q | 8 | 0.1976 | 0.191 | -0.0066 | -0.0144 | 0.0006 | 5 | 1 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.1 | sla_fail_share_gap | 8 | 0.0243 | 0.0192 | -0.005 | -0.0232 | 0.0087 | 4 | 2 | 0.8438 | 1.0 |
| real | fair_lp-raw-e0.1 | mean_wait_h_worst_q | 8 | 37.2268 | 36.533 | -0.6939 | -1.2745 | -0.1938 | 6 | 2 | 0.1094 | 0.7656 |
| real | fair_lp-raw-e0.1 | mean_wait_h_gap | 8 | 2.6822 | 2.4944 | -0.1878 | -1.4906 | 0.7427 | 4 | 4 | 0.9453 | 1.0 |
| real | fair_lp-raw-e0.1 | mean_wait_h_ratio | 8 | 1.067 | 1.0616 | -0.0054 | -0.0298 | 0.0127 | 4 | 4 | 0.8438 | 1.0 |
| real | fair_lp-raw-e0.1 | gini_nta_wait | 8 | 0.1052 | 0.1072 | 0.002 | -0.0018 | 0.0064 | 3 | 5 | 0.6406 | 1.0 |
| real | fair_lp-raw-e0.1 | utilisation | 8 | 0.7845 | 0.7845 | -0.0 | -0.0002 | 0.0001 | 3 | 4 | 0.9062 | 1.0 |
| real | fair_lp-raw-e0.1 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0.1 | pof_mean_wait | 8 | 0.0 | -0.0148 | -0.0148 | -0.0253 | -0.0056 | 7 | 0 | 0.0156 | 0.1719 |
| real | fair_lp-raw-e0.25 | mean_wait_h | 8 | 35.7528 | 34.8171 | -0.9356 | -1.8896 | -0.2019 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-raw-e0.25 | p90_wait_h | 8 | 77.5164 | 74.0521 | -3.4642 | -5.9372 | -1.2527 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-raw-e0.25 | sla_fail_share | 8 | 0.184 | 0.1772 | -0.0068 | -0.0107 | -0.0031 | 6 | 0 | 0.0312 | 0.375 |
| real | fair_lp-raw-e0.25 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1959 | -0.0017 | -0.0076 | 0.0039 | 3 | 3 | 0.6875 | 1.0 |
| real | fair_lp-raw-e0.25 | sla_fail_share_gap | 8 | 0.0243 | 0.0265 | 0.0022 | -0.0126 | 0.016 | 2 | 4 | 0.6875 | 1.0 |
| real | fair_lp-raw-e0.25 | mean_wait_h_worst_q | 8 | 37.2268 | 37.0264 | -0.2004 | -0.4423 | 0.0721 | 6 | 1 | 0.2188 | 1.0 |
| real | fair_lp-raw-e0.25 | mean_wait_h_gap | 8 | 2.6822 | 3.4494 | 0.7672 | -0.4429 | 2.0462 | 3 | 4 | 0.4688 | 1.0 |
| real | fair_lp-raw-e0.25 | mean_wait_h_ratio | 8 | 1.067 | 1.0809 | 0.0139 | -0.0095 | 0.0379 | 3 | 4 | 0.375 | 1.0 |
| real | fair_lp-raw-e0.25 | gini_nta_wait | 8 | 0.1052 | 0.1081 | 0.0029 | 0.0002 | 0.0063 | 2 | 5 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.25 | utilisation | 8 | 0.7845 | 0.7846 | 0.0001 | -0.0 | 0.0003 | 2 | 3 | 0.875 | 1.0 |
| real | fair_lp-raw-e0.25 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0.25 | pof_mean_wait | 8 | 0.0 | -0.0168 | -0.0168 | -0.0277 | -0.0064 | 6 | 1 | 0.0312 | 0.2812 |
| real | fair_lp-raw-e0.5 | mean_wait_h | 8 | 35.7528 | 34.9712 | -0.7816 | -1.4535 | -0.2005 | 5 | 1 | 0.0625 | 0.3125 |
| real | fair_lp-raw-e0.5 | p90_wait_h | 8 | 77.5164 | 74.2189 | -3.2975 | -5.6738 | -1.1418 | 7 | 0 | 0.0156 | 0.1719 |
| real | fair_lp-raw-e0.5 | sla_fail_share | 8 | 0.184 | 0.1792 | -0.0048 | -0.0081 | -0.0017 | 5 | 1 | 0.0625 | 0.375 |
| real | fair_lp-raw-e0.5 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1976 | 0.0 | -0.0076 | 0.0079 | 3 | 3 | 0.8438 | 1.0 |
| real | fair_lp-raw-e0.5 | sla_fail_share_gap | 8 | 0.0243 | 0.0279 | 0.0036 | -0.0101 | 0.0185 | 3 | 3 | 0.6875 | 1.0 |
| real | fair_lp-raw-e0.5 | mean_wait_h_worst_q | 8 | 37.2268 | 37.2658 | 0.039 | -0.3845 | 0.5514 | 4 | 3 | 0.8125 | 1.0 |
| real | fair_lp-raw-e0.5 | mean_wait_h_gap | 8 | 2.6822 | 3.5275 | 0.8453 | -0.3362 | 2.1608 | 1 | 6 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.5 | mean_wait_h_ratio | 8 | 1.067 | 1.0846 | 0.0177 | -0.0029 | 0.0369 | 1 | 6 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.5 | gini_nta_wait | 8 | 0.1052 | 0.1087 | 0.0034 | 0.001 | 0.0064 | 1 | 6 | 0.0312 | 0.3438 |
| real | fair_lp-raw-e0.5 | utilisation | 8 | 0.7845 | 0.7845 | -0.0 | -0.0002 | 0.0002 | 5 | 1 | 0.4062 | 1.0 |
| real | fair_lp-raw-e0.5 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0.5 | pof_mean_wait | 8 | 0.0 | -0.0141 | -0.0141 | -0.0237 | -0.0046 | 5 | 1 | 0.0625 | 0.3125 |
| real | fcfs-raw | mean_wait_h | 8 | 35.7528 | 33.4632 | -2.2896 | -4.0055 | -0.8255 | 8 | 0 | 0.0078 | 0.0938 |
| real | fcfs-raw | p90_wait_h | 8 | 77.5164 | 66.1085 | -11.4079 | -18.8184 | -4.8006 | 8 | 0 | 0.0078 | 0.0938 |
| real | fcfs-raw | sla_fail_share | 8 | 0.184 | 0.1625 | -0.0215 | -0.0406 | -0.0052 | 5 | 1 | 0.0625 | 0.375 |
| real | fcfs-raw | sla_fail_share_worst_q | 8 | 0.1976 | 0.1801 | -0.0176 | -0.0435 | 0.0066 | 4 | 2 | 0.3125 | 1.0 |
| real | fcfs-raw | sla_fail_share_gap | 8 | 0.0243 | 0.0235 | -0.0008 | -0.0154 | 0.0166 | 4 | 2 | 0.6875 | 1.0 |
| real | fcfs-raw | mean_wait_h_worst_q | 8 | 37.2268 | 35.3435 | -1.8834 | -2.9022 | -0.863 | 8 | 0 | 0.0078 | 0.0938 |
| real | fcfs-raw | mean_wait_h_gap | 8 | 2.6822 | 2.6129 | -0.0693 | -1.27 | 1.0005 | 5 | 3 | 0.8438 | 1.0 |
| real | fcfs-raw | mean_wait_h_ratio | 8 | 1.067 | 1.0593 | -0.0077 | -0.0298 | 0.014 | 5 | 3 | 0.5469 | 1.0 |
| real | fcfs-raw | gini_nta_wait | 8 | 0.1052 | 0.0993 | -0.006 | -0.0106 | -0.0019 | 7 | 1 | 0.0234 | 0.2812 |
| real | fcfs-raw | utilisation | 8 | 0.7845 | 0.7846 | 0.0001 | -0.0001 | 0.0005 | 3 | 4 | 0.7188 | 1.0 |
| real | fcfs-raw | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fcfs-raw | pof_mean_wait | 8 | 0.0 | -0.0477 | -0.0477 | -0.067 | -0.0282 | 8 | 0 | 0.0078 | 0.0938 |
| real | maxmin_lp-corrected | mean_wait_h | 8 | 35.7528 | 34.8812 | -0.8715 | -1.7456 | -0.1637 | 5 | 3 | 0.1094 | 0.3281 |
| real | maxmin_lp-corrected | p90_wait_h | 8 | 77.5164 | 73.9393 | -3.577 | -6.242 | -1.1819 | 6 | 2 | 0.0391 | 0.2812 |
| real | maxmin_lp-corrected | sla_fail_share | 8 | 0.184 | 0.1782 | -0.0059 | -0.0098 | -0.0021 | 5 | 1 | 0.0625 | 0.375 |
| real | maxmin_lp-corrected | sla_fail_share_worst_q | 8 | 0.1976 | 0.189 | -0.0086 | -0.0181 | -0.001 | 5 | 1 | 0.0938 | 0.9375 |
| real | maxmin_lp-corrected | sla_fail_share_gap | 8 | 0.0243 | 0.0255 | 0.0013 | -0.0167 | 0.0149 | 1 | 5 | 0.4375 | 1.0 |
| real | maxmin_lp-corrected | mean_wait_h_worst_q | 8 | 37.2268 | 35.9275 | -1.2993 | -2.5233 | -0.2227 | 4 | 4 | 0.3125 | 1.0 |
| real | maxmin_lp-corrected | mean_wait_h_gap | 8 | 2.6822 | 2.6855 | 0.0033 | -1.753 | 1.2165 | 1 | 7 | 0.1953 | 1.0 |
| real | maxmin_lp-corrected | mean_wait_h_ratio | 8 | 1.067 | 1.084 | 0.017 | -0.0223 | 0.048 | 1 | 7 | 0.1953 | 1.0 |
| real | maxmin_lp-corrected | gini_nta_wait | 8 | 0.1052 | 0.1085 | 0.0033 | -0.0014 | 0.0079 | 2 | 6 | 0.3125 | 1.0 |
| real | maxmin_lp-corrected | utilisation | 8 | 0.7845 | 0.7865 | 0.002 | 0.0008 | 0.0034 | 0 | 8 | 0.0078 | 0.0938 |
| real | maxmin_lp-corrected | proactive_inspections | 8 | 0.0 | 74.75 | 74.75 | 31.25 | 125.6281 | 0 | 8 | 0.0078 | 0.0938 |
| real | maxmin_lp-corrected | pof_mean_wait | 8 | 0.0 | -0.015 | -0.015 | -0.0266 | -0.0045 | 5 | 3 | 0.1094 | 0.3281 |
| real | maxmin_lp-raw | mean_wait_h | 8 | 35.7528 | 34.9025 | -0.8502 | -1.7459 | -0.1327 | 6 | 1 | 0.0469 | 0.2812 |
| real | maxmin_lp-raw | p90_wait_h | 8 | 77.5164 | 73.8804 | -3.636 | -6.2401 | -1.3275 | 6 | 1 | 0.0312 | 0.2812 |
| real | maxmin_lp-raw | sla_fail_share | 8 | 0.184 | 0.1771 | -0.0069 | -0.0112 | -0.0031 | 6 | 0 | 0.0312 | 0.375 |
| real | maxmin_lp-raw | sla_fail_share_worst_q | 8 | 0.1976 | 0.1894 | -0.0082 | -0.0133 | -0.0032 | 6 | 0 | 0.0312 | 0.375 |
| real | maxmin_lp-raw | sla_fail_share_gap | 8 | 0.0243 | 0.0193 | -0.005 | -0.0169 | 0.0052 | 4 | 2 | 0.5625 | 1.0 |
| real | maxmin_lp-raw | mean_wait_h_worst_q | 8 | 37.2268 | 36.0013 | -1.2255 | -2.0043 | -0.486 | 6 | 2 | 0.0391 | 0.3516 |
| real | maxmin_lp-raw | mean_wait_h_gap | 8 | 2.6822 | 1.7753 | -0.9069 | -1.9249 | -0.1676 | 7 | 1 | 0.0391 | 0.4688 |
| real | maxmin_lp-raw | mean_wait_h_ratio | 8 | 1.067 | 1.0443 | -0.0227 | -0.0468 | -0.0034 | 6 | 2 | 0.0781 | 0.9375 |
| real | maxmin_lp-raw | gini_nta_wait | 8 | 0.1052 | 0.1078 | 0.0026 | -0.0013 | 0.0068 | 2 | 6 | 0.3828 | 1.0 |
| real | maxmin_lp-raw | utilisation | 8 | 0.7845 | 0.7844 | -0.0001 | -0.0003 | 0.0001 | 4 | 3 | 0.7188 | 1.0 |
| real | maxmin_lp-raw | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | maxmin_lp-raw | pof_mean_wait | 8 | 0.0 | -0.0147 | -0.0147 | -0.0269 | -0.0037 | 6 | 1 | 0.0469 | 0.2812 |
| synthetic | efficiency_lp-corrected | mean_wait_h | 10 | 57.3087 | 57.3087 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | p90_wait_h | 10 | 153.2258 | 153.2258 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | sla_fail_share | 10 | 0.3252 | 0.3252 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | sla_fail_share_worst_q | 10 | 0.3671 | 0.3671 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | sla_fail_share_gap | 10 | 0.0889 | 0.0889 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | mean_wait_h_worst_q | 10 | 63.8076 | 63.8076 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | mean_wait_h_gap | 10 | 14.1512 | 14.1512 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | mean_wait_h_ratio | 10 | 1.2851 | 1.2851 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | gini_nta_wait | 10 | 0.0744 | 0.0744 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | utilisation | 10 | 0.7212 | 0.8025 | 0.0813 | 0.0804 | 0.0824 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | efficiency_lp-corrected | proactive_inspections | 10 | 0.0 | 16606.9 | 16606.9 | 16411.8 | 16822.215 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | efficiency_lp-corrected | pof_mean_wait | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | efficiency_lp-corrected | true_unresolved_share | 10 | 0.6742 | 0.6423 | -0.0319 | -0.0323 | -0.0314 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | efficiency_lp-corrected | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7136 | -0.0405 | -0.041 | -0.0401 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | efficiency_lp-corrected | true_unresolved_share_gap | 10 | 0.3509 | 0.3116 | -0.0394 | -0.0399 | -0.0388 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | efficiency_lp-corrected | proactive_wasted_share | 10 | 0.0 | 0.5192 | 0.5192 | 0.5155 | 0.5229 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h | 10 | 57.3087 | 55.5639 | -1.7448 | -2.0093 | -1.4798 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | p90_wait_h | 10 | 153.2258 | 147.2458 | -5.98 | -6.897 | -5.1414 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | sla_fail_share | 10 | 0.3252 | 0.3134 | -0.0118 | -0.0135 | -0.0101 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | sla_fail_share_worst_q | 10 | 0.3671 | 0.4176 | 0.0505 | 0.0478 | 0.0529 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | sla_fail_share_gap | 10 | 0.0889 | 0.2077 | 0.1188 | 0.1133 | 0.124 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h_worst_q | 10 | 63.8076 | 75.4139 | 11.6064 | 11.2291 | 11.9741 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h_gap | 10 | 14.1512 | 36.4833 | 22.3321 | 21.6591 | 23.0908 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h_ratio | 10 | 1.2851 | 1.9372 | 0.6521 | 0.6336 | 0.671 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | gini_nta_wait | 10 | 0.0744 | 0.1529 | 0.0785 | 0.0763 | 0.0807 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | utilisation | 10 | 0.7212 | 0.8075 | 0.0863 | 0.0854 | 0.0873 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | proactive_inspections | 10 | 0.0 | 19343.0 | 19343.0 | 19149.5 | 19545.4 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | pof_mean_wait | 10 | 0.0 | -0.0304 | -0.0304 | -0.0347 | -0.026 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | true_unresolved_share | 10 | 0.6742 | 0.6284 | -0.0458 | -0.0464 | -0.0452 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6733 | -0.0808 | -0.0817 | -0.0798 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | true_unresolved_share_gap | 10 | 0.3509 | 0.1963 | -0.1547 | -0.1567 | -0.1526 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0 | proactive_wasted_share | 10 | 0.0 | 0.5162 | 0.5162 | 0.513 | 0.5198 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h | 10 | 57.3087 | 54.6982 | -2.6105 | -2.8425 | -2.3622 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | p90_wait_h | 10 | 153.2258 | 144.152 | -9.0738 | -10.0127 | -8.2058 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | sla_fail_share | 10 | 0.3252 | 0.3117 | -0.0134 | -0.0148 | -0.0119 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | sla_fail_share_worst_q | 10 | 0.3671 | 0.4051 | 0.038 | 0.035 | 0.0414 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | sla_fail_share_gap | 10 | 0.0889 | 0.1789 | 0.09 | 0.0847 | 0.0951 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h_worst_q | 10 | 63.8076 | 72.176 | 8.3684 | 7.8949 | 8.8542 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h_gap | 10 | 14.1512 | 31.3045 | 17.1533 | 16.5267 | 17.8782 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h_ratio | 10 | 1.2851 | 1.7659 | 0.4808 | 0.4639 | 0.4976 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | gini_nta_wait | 10 | 0.0744 | 0.1387 | 0.0643 | 0.0624 | 0.0662 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | utilisation | 10 | 0.7212 | 0.8081 | 0.0869 | 0.0859 | 0.0879 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | proactive_inspections | 10 | 0.0 | 18972.4 | 18972.4 | 18770.7975 | 19188.7025 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | pof_mean_wait | 10 | 0.0 | -0.0455 | -0.0455 | -0.0493 | -0.0413 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | true_unresolved_share | 10 | 0.6742 | 0.6292 | -0.045 | -0.0453 | -0.0446 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6769 | -0.0771 | -0.0779 | -0.0763 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | true_unresolved_share_gap | 10 | 0.3509 | 0.2075 | -0.1435 | -0.1459 | -0.1409 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.1 | proactive_wasted_share | 10 | 0.0 | 0.5178 | 0.5178 | 0.5152 | 0.5207 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h | 10 | 57.3087 | 53.734 | -3.5747 | -3.7814 | -3.3704 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | p90_wait_h | 10 | 153.2258 | 140.6887 | -12.5371 | -13.2845 | -11.8258 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | sla_fail_share | 10 | 0.3252 | 0.3102 | -0.015 | -0.0166 | -0.0136 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3868 | 0.0196 | 0.0167 | 0.0224 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | sla_fail_share_gap | 10 | 0.0889 | 0.1407 | 0.0518 | 0.0458 | 0.0575 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h_worst_q | 10 | 63.8076 | 67.7635 | 3.9559 | 3.5634 | 4.344 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h_gap | 10 | 14.1512 | 24.2683 | 10.1171 | 9.4488 | 10.8451 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h_ratio | 10 | 1.2851 | 1.558 | 0.2729 | 0.2551 | 0.2911 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | gini_nta_wait | 10 | 0.0744 | 0.1208 | 0.0464 | 0.0446 | 0.0482 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | utilisation | 10 | 0.7212 | 0.8083 | 0.0872 | 0.0862 | 0.0882 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | proactive_inspections | 10 | 0.0 | 18560.1 | 18560.1 | 18358.895 | 18778.7025 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | pof_mean_wait | 10 | 0.0 | -0.0623 | -0.0623 | -0.0651 | -0.0594 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | true_unresolved_share | 10 | 0.6742 | 0.6303 | -0.0438 | -0.0442 | -0.0434 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6817 | -0.0723 | -0.0731 | -0.0715 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | true_unresolved_share_gap | 10 | 0.3509 | 0.2224 | -0.1285 | -0.1303 | -0.1265 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.25 | proactive_wasted_share | 10 | 0.0 | 0.518 | 0.518 | 0.5152 | 0.5209 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h | 10 | 57.3087 | 52.853 | -4.4556 | -4.7397 | -4.1953 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | p90_wait_h | 10 | 153.2258 | 138.0425 | -15.1833 | -16.0435 | -14.4053 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | sla_fail_share | 10 | 0.3252 | 0.3082 | -0.0169 | -0.0185 | -0.0155 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3576 | -0.0095 | -0.0127 | -0.0068 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | sla_fail_share_gap | 10 | 0.0889 | 0.0839 | -0.005 | -0.01 | -0.0006 | 7 | 3 | 0.1055 | 0.2109 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h_worst_q | 10 | 63.8076 | 61.4573 | -2.3502 | -2.7913 | -1.9362 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h_gap | 10 | 14.1512 | 14.3336 | 0.1824 | -0.5002 | 0.8703 | 5 | 5 | 0.5566 | 1.0 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h_ratio | 10 | 1.2851 | 1.3042 | 0.0191 | 0.0035 | 0.0348 | 4 | 6 | 0.1309 | 0.2617 |
| synthetic | fair_lp-corrected-e0.5 | gini_nta_wait | 10 | 0.0744 | 0.1022 | 0.0278 | 0.0263 | 0.0293 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | utilisation | 10 | 0.7212 | 0.8059 | 0.0847 | 0.0838 | 0.0857 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | proactive_inspections | 10 | 0.0 | 17722.5 | 17722.5 | 17516.39 | 17935.51 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | pof_mean_wait | 10 | 0.0 | -0.0776 | -0.0776 | -0.0812 | -0.0743 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | true_unresolved_share | 10 | 0.6742 | 0.6326 | -0.0415 | -0.0419 | -0.0411 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6902 | -0.0639 | -0.0647 | -0.0632 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | true_unresolved_share_gap | 10 | 0.3509 | 0.2454 | -0.1055 | -0.1071 | -0.1039 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-corrected-e0.5 | proactive_wasted_share | 10 | 0.0 | 0.5177 | 0.5177 | 0.515 | 0.5205 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | mean_wait_h | 10 | 57.3087 | 51.8295 | -5.4792 | -5.8549 | -5.1337 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | p90_wait_h | 10 | 153.2258 | 134.6918 | -18.534 | -19.7045 | -17.4504 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | sla_fail_share | 10 | 0.3252 | 0.3046 | -0.0206 | -0.0226 | -0.0187 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3304 | -0.0367 | -0.0391 | -0.0344 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | sla_fail_share_gap | 10 | 0.0889 | 0.0521 | -0.0368 | -0.039 | -0.0343 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | mean_wait_h_worst_q | 10 | 63.8076 | 55.549 | -8.2586 | -8.6849 | -7.8597 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | mean_wait_h_gap | 10 | 14.1512 | 7.4812 | -6.67 | -7.1067 | -6.2781 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | mean_wait_h_ratio | 10 | 1.2851 | 1.1557 | -0.1295 | -0.1391 | -0.1204 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | gini_nta_wait | 10 | 0.0744 | 0.1026 | 0.0281 | 0.0267 | 0.0294 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0 | pof_mean_wait | 10 | 0.0 | -0.0955 | -0.0955 | -0.1005 | -0.0908 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | true_unresolved_share | 10 | 0.6742 | 0.6698 | -0.0044 | -0.0048 | -0.004 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7472 | -0.0069 | -0.0073 | -0.0065 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | true_unresolved_share_gap | 10 | 0.3509 | 0.3369 | -0.014 | -0.0149 | -0.0131 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h | 10 | 57.3087 | 51.7601 | -5.5485 | -5.9096 | -5.2123 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | p90_wait_h | 10 | 153.2258 | 134.6606 | -18.5651 | -19.7345 | -17.4977 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | sla_fail_share | 10 | 0.3252 | 0.3038 | -0.0213 | -0.0231 | -0.0199 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3246 | -0.0425 | -0.0447 | -0.0403 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | sla_fail_share_gap | 10 | 0.0889 | 0.0469 | -0.042 | -0.0449 | -0.0389 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h_worst_q | 10 | 63.8076 | 54.7409 | -9.0667 | -9.5019 | -8.6624 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h_gap | 10 | 14.1512 | 6.8461 | -7.3051 | -7.7931 | -6.8479 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h_ratio | 10 | 1.2851 | 1.143 | -0.1421 | -0.1529 | -0.1319 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | gini_nta_wait | 10 | 0.0744 | 0.0995 | 0.0251 | 0.0237 | 0.0263 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0009 | -0.0006 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.1 | pof_mean_wait | 10 | 0.0 | -0.0967 | -0.0967 | -0.1017 | -0.0921 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | true_unresolved_share | 10 | 0.6742 | 0.6695 | -0.0047 | -0.0052 | -0.0042 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7463 | -0.0078 | -0.0083 | -0.0072 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | true_unresolved_share_gap | 10 | 0.3509 | 0.3367 | -0.0142 | -0.0153 | -0.0132 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.1 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h | 10 | 57.3087 | 51.9705 | -5.3382 | -5.6662 | -5.0573 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | p90_wait_h | 10 | 153.2258 | 135.24 | -17.9858 | -18.9568 | -17.1705 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | sla_fail_share | 10 | 0.3252 | 0.3055 | -0.0197 | -0.0214 | -0.018 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3247 | -0.0424 | -0.0453 | -0.0396 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | sla_fail_share_gap | 10 | 0.0889 | 0.0478 | -0.0411 | -0.0451 | -0.0365 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h_worst_q | 10 | 63.8076 | 54.5377 | -9.2699 | -9.7431 | -8.8546 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h_gap | 10 | 14.1512 | 6.5981 | -7.5531 | -8.066 | -7.0345 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h_ratio | 10 | 1.2851 | 1.1378 | -0.1473 | -0.1582 | -0.1368 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | gini_nta_wait | 10 | 0.0744 | 0.0982 | 0.0238 | 0.0221 | 0.0252 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.25 | pof_mean_wait | 10 | 0.0 | -0.093 | -0.093 | -0.0972 | -0.0893 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | true_unresolved_share | 10 | 0.6742 | 0.6696 | -0.0045 | -0.005 | -0.0042 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7461 | -0.008 | -0.0084 | -0.0075 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | true_unresolved_share_gap | 10 | 0.3509 | 0.3361 | -0.0148 | -0.016 | -0.0136 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.25 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h | 10 | 57.3087 | 52.1566 | -5.1521 | -5.4974 | -4.8191 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | p90_wait_h | 10 | 153.2258 | 135.7956 | -17.4302 | -18.4727 | -16.4076 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | sla_fail_share | 10 | 0.3252 | 0.3068 | -0.0184 | -0.0206 | -0.0163 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3248 | -0.0423 | -0.045 | -0.0395 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | sla_fail_share_gap | 10 | 0.0889 | 0.0469 | -0.0421 | -0.0457 | -0.0382 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h_worst_q | 10 | 63.8076 | 54.573 | -9.2345 | -9.6996 | -8.8158 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h_gap | 10 | 14.1512 | 6.6887 | -7.4625 | -8.0341 | -6.9479 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h_ratio | 10 | 1.2851 | 1.1397 | -0.1454 | -0.1575 | -0.1333 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | gini_nta_wait | 10 | 0.0744 | 0.0973 | 0.0229 | 0.0213 | 0.024 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.5 | pof_mean_wait | 10 | 0.0 | -0.0897 | -0.0897 | -0.0943 | -0.0855 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | true_unresolved_share | 10 | 0.6742 | 0.6698 | -0.0044 | -0.0048 | -0.0039 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7461 | -0.008 | -0.0084 | -0.0075 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | true_unresolved_share_gap | 10 | 0.3509 | 0.3366 | -0.0144 | -0.0153 | -0.0134 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fair_lp-raw-e0.5 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fcfs-raw | mean_wait_h | 10 | 57.3087 | 43.511 | -13.7977 | -14.2804 | -13.2992 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | p90_wait_h | 10 | 153.2258 | 106.163 | -47.0628 | -48.5706 | -45.5747 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | sla_fail_share | 10 | 0.3252 | 0.2583 | -0.0668 | -0.0697 | -0.064 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | sla_fail_share_worst_q | 10 | 0.3671 | 0.2922 | -0.0749 | -0.079 | -0.0712 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | sla_fail_share_gap | 10 | 0.0889 | 0.0646 | -0.0244 | -0.0283 | -0.0209 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | mean_wait_h_worst_q | 10 | 63.8076 | 47.2408 | -16.5668 | -17.1889 | -15.9407 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | mean_wait_h_gap | 10 | 14.1512 | 7.6336 | -6.5176 | -6.9699 | -6.0999 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | mean_wait_h_ratio | 10 | 1.2851 | 1.1928 | -0.0923 | -0.1014 | -0.0834 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | gini_nta_wait | 10 | 0.0744 | 0.058 | -0.0164 | -0.0173 | -0.0154 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | utilisation | 10 | 0.7212 | 0.72 | -0.0012 | -0.0014 | -0.001 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fcfs-raw | pof_mean_wait | 10 | 0.0 | -0.2406 | -0.2406 | -0.2452 | -0.2358 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | true_unresolved_share | 10 | 0.6742 | 0.6629 | -0.0113 | -0.0118 | -0.0107 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7421 | -0.012 | -0.0126 | -0.0114 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | true_unresolved_share_gap | 10 | 0.3509 | 0.3427 | -0.0083 | -0.0092 | -0.0073 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | fcfs-raw | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | maxmin_lp-corrected | mean_wait_h | 10 | 57.3087 | 55.4598 | -1.8489 | -2.0983 | -1.5953 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | p90_wait_h | 10 | 153.2258 | 147.2402 | -5.9856 | -6.9078 | -5.153 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | sla_fail_share | 10 | 0.3252 | 0.3128 | -0.0124 | -0.014 | -0.0108 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | sla_fail_share_worst_q | 10 | 0.3671 | 0.4171 | 0.05 | 0.0473 | 0.0526 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | sla_fail_share_gap | 10 | 0.0889 | 0.2078 | 0.1189 | 0.1133 | 0.1242 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | mean_wait_h_worst_q | 10 | 63.8076 | 75.2123 | 11.4047 | 11.0356 | 11.7972 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | mean_wait_h_gap | 10 | 14.1512 | 36.3133 | 22.1621 | 21.4764 | 22.9547 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | mean_wait_h_ratio | 10 | 1.2851 | 1.9336 | 0.6485 | 0.6285 | 0.6685 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | gini_nta_wait | 10 | 0.0744 | 0.1528 | 0.0784 | 0.0762 | 0.0806 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | utilisation | 10 | 0.7212 | 0.8091 | 0.0879 | 0.0869 | 0.0889 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | proactive_inspections | 10 | 0.0 | 19260.7 | 19260.7 | 19065.7925 | 19467.7 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | pof_mean_wait | 10 | 0.0 | -0.0322 | -0.0322 | -0.0362 | -0.028 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | true_unresolved_share | 10 | 0.6742 | 0.6283 | -0.0459 | -0.0463 | -0.0453 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | true_unresolved_share_worst_q | 10 | 0.7541 | 0.673 | -0.0811 | -0.082 | -0.0803 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | true_unresolved_share_gap | 10 | 0.3509 | 0.1964 | -0.1545 | -0.1565 | -0.1524 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-corrected | proactive_wasted_share | 10 | 0.0 | 0.5163 | 0.5163 | 0.5138 | 0.5187 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | mean_wait_h | 10 | 57.3087 | 51.8063 | -5.5024 | -5.8653 | -5.1649 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | p90_wait_h | 10 | 153.2258 | 134.7779 | -18.4479 | -19.5616 | -17.4205 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | sla_fail_share | 10 | 0.3252 | 0.3046 | -0.0206 | -0.0226 | -0.0189 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | sla_fail_share_worst_q | 10 | 0.3671 | 0.3303 | -0.0368 | -0.0391 | -0.0348 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | sla_fail_share_gap | 10 | 0.0889 | 0.0524 | -0.0365 | -0.0388 | -0.034 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | mean_wait_h_worst_q | 10 | 63.8076 | 55.5348 | -8.2727 | -8.7184 | -7.8582 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | mean_wait_h_gap | 10 | 14.1512 | 7.5024 | -6.6488 | -7.108 | -6.2435 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | mean_wait_h_ratio | 10 | 1.2851 | 1.1562 | -0.1289 | -0.1388 | -0.12 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | gini_nta_wait | 10 | 0.0744 | 0.1026 | 0.0282 | 0.0267 | 0.0294 | 0 | 10 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | maxmin_lp-raw | pof_mean_wait | 10 | 0.0 | -0.0959 | -0.0959 | -0.1011 | -0.0911 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | true_unresolved_share | 10 | 0.6742 | 0.6698 | -0.0044 | -0.0048 | -0.004 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7473 | -0.0068 | -0.0072 | -0.0064 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | true_unresolved_share_gap | 10 | 0.3509 | 0.3368 | -0.0141 | -0.0152 | -0.0132 | 10 | 0 | 0.002 | 0.0234 |
| synthetic | maxmin_lp-raw | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |

## Sensitivity (means)

| dataset | metric | inspectors | cycle_hours | B. Efficiency-only LP | C. Fair LP, observed demand ε=0.1 | D. Fair LP, corrected demand ε=0.1 | E. Efficiency LP, corrected demand |
|---|---|---|---|---|---|---|---|
| real | mean_wait_h | 25 | 4 | 76.988 | 74.576 | 74.279 | 77.057 |
| real | mean_wait_h | 30 | 4 | 52.368 | 50.799 | 50.646 | 52.368 |
| real | mean_wait_h | 35 | 2 | 34.718 | 34.096 | 34.092 | 34.718 |
| real | mean_wait_h | 35 | 4 | 35.753 | 34.9 | 34.764 | 35.753 |
| real | mean_wait_h | 35 | 8 | 36.618 | 36.04 | 36.231 | 36.618 |
| real | mean_wait_h | 40 | 4 | 24.788 | 24.425 | 24.357 | 24.788 |
| real | mean_wait_h | 45 | 4 | 17.992 | 17.742 | 17.736 | 17.992 |
| real | sla_fail_share_worst_q | 25 | 4 | 0.42 | 0.423 | 0.418 | 0.42 |
| real | sla_fail_share_worst_q | 30 | 4 | 0.309 | 0.312 | 0.306 | 0.309 |
| real | sla_fail_share_worst_q | 35 | 2 | 0.191 | 0.193 | 0.184 | 0.191 |
| real | sla_fail_share_worst_q | 35 | 4 | 0.198 | 0.191 | 0.187 | 0.198 |
| real | sla_fail_share_worst_q | 35 | 8 | 0.194 | 0.193 | 0.189 | 0.194 |
| real | sla_fail_share_worst_q | 40 | 4 | 0.111 | 0.109 | 0.105 | 0.111 |
| real | sla_fail_share_worst_q | 45 | 4 | 0.061 | 0.056 | 0.056 | 0.061 |
| synthetic | mean_wait_h | 25 | 4 | 361.902 | 356.108 | 384.357 | 361.902 |
| synthetic | mean_wait_h | 30 | 4 | 147.454 | 138.947 | 149.304 | 147.454 |
| synthetic | mean_wait_h | 35 | 2 | 53.881 | 47.529 | 50.165 | 53.881 |
| synthetic | mean_wait_h | 35 | 4 | 57.309 | 51.76 | 54.698 | 57.309 |
| synthetic | mean_wait_h | 35 | 8 | 58.55 | 54.836 | 58.048 | 58.55 |
| synthetic | mean_wait_h | 40 | 4 | 28.95 | 27.467 | 28.397 | 28.95 |
| synthetic | mean_wait_h | 45 | 4 | 18.539 | 18.06 | 18.528 | 18.539 |
| synthetic | sla_fail_share_worst_q | 25 | 4 | 0.801 | 0.798 | 0.808 | 0.801 |
| synthetic | sla_fail_share_worst_q | 30 | 4 | 0.609 | 0.608 | 0.616 | 0.609 |
| synthetic | sla_fail_share_worst_q | 35 | 2 | 0.367 | 0.308 | 0.387 | 0.367 |
| synthetic | sla_fail_share_worst_q | 35 | 4 | 0.367 | 0.325 | 0.405 | 0.367 |
| synthetic | sla_fail_share_worst_q | 35 | 8 | 0.355 | 0.33 | 0.41 | 0.355 |
| synthetic | sla_fail_share_worst_q | 40 | 4 | 0.161 | 0.14 | 0.207 | 0.161 |
| synthetic | sla_fail_share_worst_q | 45 | 4 | 0.073 | 0.061 | 0.107 | 0.073 |
| synthetic | true_unresolved_share_worst_q | 25 | 4 | 0.907 | 0.903 | 0.868 | 0.894 |
| synthetic | true_unresolved_share_worst_q | 30 | 4 | 0.831 | 0.823 | 0.765 | 0.804 |
| synthetic | true_unresolved_share_worst_q | 35 | 2 | 0.754 | 0.744 | 0.68 | 0.717 |
| synthetic | true_unresolved_share_worst_q | 35 | 4 | 0.754 | 0.746 | 0.677 | 0.714 |
| synthetic | true_unresolved_share_worst_q | 35 | 8 | 0.754 | 0.749 | 0.672 | 0.708 |
| synthetic | true_unresolved_share_worst_q | 40 | 4 | 0.715 | 0.713 | 0.633 | 0.661 |
| synthetic | true_unresolved_share_worst_q | 45 | 4 | 0.698 | 0.697 | 0.6 | 0.629 |

## Robustness (semi-synthetic; difference vs B on the same seeds, mean [95% CI], Holm p)

| Variant | Policy | Worst-q unresolved (pp) | Unresolved gap (pp) | All unresolved (pp) | Worst-q SLA failures (pp) |
|---|---|---|---|---|---|
| default | E. Efficiency LP, corrected demand | -4.1 [-4.1, -4.0] p=0.006 | -3.9 [-4.0, -3.9] p=0.006 | -3.2 [-3.2, -3.1] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| default | D. Fair LP, corrected demand ε=0.1 | -7.7 [-7.8, -7.6] p=0.006 | -14.3 [-14.6, -14.1] p=0.006 | -4.5 [-4.5, -4.5] p=0.006 | +3.8 [+3.5, +4.1] p=0.006 |
| default | C. Fair LP, observed demand ε=0.1 | -0.8 [-0.8, -0.7] p=0.006 | -1.4 [-1.5, -1.3] p=0.006 | -0.5 [-0.5, -0.4] p=0.006 | -4.3 [-4.5, -4.0] p=0.006 |
| gradient:mild | E. Efficiency LP, corrected demand | -2.7 [-2.8, -2.6] p=0.006 | -2.6 [-2.7, -2.5] p=0.006 | -1.8 [-1.9, -1.8] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| gradient:mild | D. Fair LP, corrected demand ε=0.1 | -5.9 [-6.0, -5.7] p=0.006 | -10.0 [-10.3, -9.8] p=0.006 | -3.0 [-3.1, -2.9] p=0.006 | -1.0 [-1.6, -0.6] p=0.008 |
| gradient:mild | C. Fair LP, observed demand ε=0.1 | -1.3 [-1.4, -1.3] p=0.006 | -2.0 [-2.1, -1.8] p=0.006 | -0.7 [-0.8, -0.7] p=0.006 | -4.7 [-4.9, -4.4] p=0.006 |
| gradient:none | E. Efficiency LP, corrected demand | -1.3 [-1.3, -1.2] p=0.006 | -0.5 [-0.6, -0.4] p=0.006 | -1.2 [-1.2, -1.1] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| gradient:none | D. Fair LP, corrected demand ε=0.1 | -1.9 [-2.0, -1.7] p=0.006 | -1.2 [-1.4, -0.9] p=0.006 | -1.9 [-2.0, -1.8] p=0.006 | -4.1 [-4.4, -3.8] p=0.006 |
| gradient:none | C. Fair LP, observed demand ε=0.1 | -0.6 [-0.7, -0.4] p=0.006 | -1.0 [-1.2, -0.8] p=0.006 | -0.7 [-0.7, -0.6] p=0.006 | -4.1 [-4.5, -3.8] p=0.006 |
| gradient:reversed | E. Efficiency LP, corrected demand | -3.6 [-3.7, -3.6] p=0.006 | -3.4 [-3.5, -3.3] p=0.006 | -1.6 [-1.6, -1.5] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| gradient:reversed | D. Fair LP, corrected demand ε=0.1 | -8.7 [-8.9, -8.5] p=0.006 | -9.8 [-10.0, -9.6] p=0.006 | -3.1 [-3.2, -3.1] p=0.006 | +1.7 [+1.5, +2.0] p=0.006 |
| gradient:reversed | C. Fair LP, observed demand ε=0.1 | +0.3 [+0.2, +0.4] p=0.006 | +1.8 [+1.8, +1.9] p=0.006 | -0.5 [-0.5, -0.4] p=0.006 | -1.1 [-1.3, -0.8] p=0.006 |
| gradient:strong | E. Efficiency LP, corrected demand | -4.4 [-4.5, -4.4] p=0.006 | -4.3 [-4.4, -4.3] p=0.006 | -3.7 [-3.8, -3.7] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| gradient:strong | D. Fair LP, corrected demand ε=0.1 | -8.0 [-8.1, -7.9] p=0.006 | -17.6 [-17.9, -17.4] p=0.006 | -5.2 [-5.2, -5.1] p=0.006 | +8.5 [+8.0, +8.9] p=0.006 |
| gradient:strong | C. Fair LP, observed demand ε=0.1 | -0.4 [-0.4, -0.4] p=0.006 | -1.3 [-1.5, -1.2] p=0.006 | -0.2 [-0.3, -0.2] p=0.006 | -3.0 [-3.3, -2.8] p=0.006 |
| hit:0.1 | E. Efficiency LP, corrected demand | -0.8 [-0.8, -0.8] p=0.006 | -0.8 [-0.8, -0.8] p=0.006 | -0.6 [-0.7, -0.6] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| hit:0.1 | D. Fair LP, corrected demand ε=0.1 | -3.7 [-3.7, -3.6] p=0.006 | -10.6 [-10.7, -10.4] p=0.006 | -1.6 [-1.6, -1.5] p=0.006 | +3.9 [+3.5, +4.2] p=0.006 |
| hit:0.1 | C. Fair LP, observed demand ε=0.1 | -0.8 [-0.8, -0.7] p=0.006 | -1.4 [-1.5, -1.3] p=0.006 | -0.5 [-0.5, -0.4] p=0.006 | -4.3 [-4.5, -4.0] p=0.006 |
| hit:0.25 | E. Efficiency LP, corrected demand | -2.0 [-2.1, -2.0] p=0.006 | -2.0 [-2.0, -2.0] p=0.006 | -1.6 [-1.6, -1.6] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| hit:0.25 | D. Fair LP, corrected demand ε=0.1 | -5.3 [-5.4, -5.3] p=0.006 | -12.1 [-12.3, -11.9] p=0.006 | -2.7 [-2.8, -2.7] p=0.006 | +3.8 [+3.5, +4.2] p=0.006 |
| hit:0.25 | C. Fair LP, observed demand ε=0.1 | -0.8 [-0.8, -0.7] p=0.006 | -1.4 [-1.5, -1.3] p=0.006 | -0.5 [-0.5, -0.4] p=0.006 | -4.3 [-4.5, -4.0] p=0.006 |
| hit:0.75 | E. Efficiency LP, corrected demand | -5.9 [-6.0, -5.8] p=0.006 | -5.7 [-5.8, -5.6] p=0.006 | -4.6 [-4.7, -4.6] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| hit:0.75 | D. Fair LP, corrected demand ε=0.1 | -9.6 [-9.6, -9.5] p=0.006 | -16.1 [-16.2, -15.8] p=0.006 | -6.0 [-6.0, -5.9] p=0.006 | +3.9 [+3.6, +4.3] p=0.006 |
| hit:0.75 | C. Fair LP, observed demand ε=0.1 | -0.8 [-0.8, -0.7] p=0.006 | -1.4 [-1.5, -1.3] p=0.006 | -0.5 [-0.5, -0.4] p=0.006 | -4.3 [-4.5, -4.0] p=0.006 |
| scenario:hurdle | E. Efficiency LP, corrected demand | -0.0 [-0.0, -0.0] p=0.006 | -0.0 [-0.0, -0.0] p=0.027 | -0.0 [-0.0, -0.0] p=0.006 | +0.0 [+0.0, +0.0] p=1.000 |
| scenario:hurdle | D. Fair LP, corrected demand ε=0.1 | -1.0 [-1.0, -0.9] p=0.006 | -1.5 [-1.6, -1.4] p=0.006 | -0.6 [-0.6, -0.6] p=0.006 | -4.3 [-4.6, -4.0] p=0.006 |
| scenario:hurdle | C. Fair LP, observed demand ε=0.1 | -0.9 [-1.0, -0.9] p=0.006 | -1.5 [-1.7, -1.3] p=0.006 | -0.6 [-0.6, -0.5] p=0.006 | -4.2 [-4.5, -3.9] p=0.006 |
