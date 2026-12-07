# Generated result tables

Means over replication units with 95% percentile-bootstrap CIs; p = Holm-adjusted two-sided Wilcoxon signed-rank test, paired by unit, against B (efficiency-only LP).

## Real data

| Policy | Mean wait (h) | SLA failures (%) | Worst-quartile SLA failures (%) | Best-worst gap (pp) | Gini (NTA waits) | Utilisation (%) | Price of fairness (%) | p vs B (worst-q SLA failures, Holm) |
|---|---|---|---|---|---|---|---|---|
| A. FCFS (no optimisation) | 33.5 [15.8, 52.0] | 16.3 [0.1, 31.3] | 18.0 [4.8, 35.2] | 2.3 [0.5, 4.6] | 0.099 [0.080, 0.120] | 78.5 [62.3, 92.8] | -4.8 [-6.7, -2.8] | 1.000 |
| B. Efficiency-only LP | 35.8 [16.5, 56.4] | 18.4 [4.6, 33.0] | 19.8 [6.2, 35.2] | 2.4 [0.8, 4.8] | 0.105 [0.085, 0.127] | 78.4 [62.3, 92.6] | 0.0 [0.0, 0.0] | — |
| C. Fair LP, observed demand ε=0 | 34.8 [16.0, 54.5] | 17.8 [5.3, 32.3] | 19.2 [5.8, 34.9] | 2.2 [0.8, 3.8] | 0.108 [0.092, 0.127] | 78.4 [62.3, 92.8] | -1.6 [-2.9, -0.5] | 1.000 |
| C. Fair LP, observed demand ε=0.1 | 34.9 [16.1, 54.6] | 17.8 [5.1, 32.6] | 19.1 [5.7, 34.9] | 1.9 [0.6, 3.4] | 0.107 [0.091, 0.126] | 78.4 [62.0, 92.4] | -1.5 [-2.5, -0.6] | 1.000 |
| C. Fair LP, observed demand ε=0.25 | 34.8 [16.1, 54.8] | 17.7 [5.0, 32.2] | 19.6 [6.0, 35.7] | 2.7 [1.0, 4.4] | 0.108 [0.090, 0.128] | 78.5 [62.1, 92.6] | -1.7 [-2.8, -0.7] | 1.000 |
| C. Fair LP, observed demand ε=0.5 | 35.0 [16.0, 55.1] | 17.9 [5.1, 32.4] | 19.8 [5.7, 35.9] | 2.8 [0.9, 4.8] | 0.109 [0.090, 0.130] | 78.4 [61.8, 92.6] | -1.4 [-2.4, -0.4] | 1.000 |
| D. Fair LP, corrected demand ε=0 | 34.8 [16.1, 54.4] | 17.8 [5.2, 32.1] | 18.9 [5.7, 34.1] | 2.6 [1.4, 3.7] | 0.109 [0.092, 0.128] | 78.6 [62.2, 92.7] | -1.2 [-2.7, 0.5] | 1.000 |
| D. Fair LP, corrected demand ε=0.1 | 34.8 [16.0, 54.0] | 17.8 [5.1, 32.9] | 18.7 [5.7, 34.0] | 1.7 [0.7, 2.9] | 0.106 [0.090, 0.125] | 78.7 [62.6, 92.7] | -1.8 [-2.9, -0.8] | 0.625 |
| D. Fair LP, corrected demand ε=0.25 | 34.7 [16.3, 54.2] | 17.7 [5.3, 32.6] | 19.2 [5.8, 35.2] | 2.3 [0.8, 4.0] | 0.107 [0.090, 0.126] | 78.7 [62.6, 92.8] | -1.8 [-3.1, -0.7] | 1.000 |
| D. Fair LP, corrected demand ε=0.5 | 34.7 [16.2, 54.7] | 17.7 [5.1, 32.3] | 19.6 [6.0, 34.9] | 2.8 [1.1, 4.6] | 0.107 [0.089, 0.127] | 78.6 [62.2, 92.9] | -1.9 [-2.9, -0.9] | 1.000 |
| Max-min LP, corrected | 34.9 [15.9, 54.6] | 17.8 [5.2, 32.4] | 18.9 [6.1, 33.9] | 2.6 [1.3, 3.6] | 0.108 [0.092, 0.127] | 78.7 [62.3, 92.9] | -1.5 [-2.7, -0.4] | 0.844 |
| Max-min LP, observed | 34.9 [16.4, 54.7] | 17.7 [5.1, 32.4] | 18.9 [5.9, 34.8] | 1.9 [0.6, 3.5] | 0.108 [0.091, 0.127] | 78.4 [62.1, 92.5] | -1.5 [-2.7, -0.4] | 0.344 |

## Synthetic data

| Policy | Mean wait (h) | True problems unresolved (%) | Worst-quartile unresolved (%) | Unresolved gap (pp) | SLA failures (%) | Worst-quartile SLA failures (%) | Best-worst gap (pp) | Gini (NTA waits) | Utilisation (%) | Price of fairness (%) | p vs B (worst-q unresolved, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A. FCFS (no optimisation) | 43.5 [42.9, 44.1] | 66.3 [66.2, 66.4] | 74.2 [74.1, 74.3] | 34.3 [34.0, 34.6] | 25.8 [25.4, 26.3] | 29.2 [28.7, 29.7] | 6.5 [6.2, 6.7] | 0.058 [0.056, 0.060] | 72.0 [71.9, 72.1] | -24.1 [-24.5, -23.6] | 0.021 |
| B. Efficiency-only LP | 57.3 [56.3, 58.4] | 67.4 [67.3, 67.5] | 75.4 [75.3, 75.5] | 35.1 [34.8, 35.3] | 32.5 [31.8, 33.2] | 36.7 [35.9, 37.5] | 8.9 [8.5, 9.3] | 0.074 [0.073, 0.076] | 72.1 [72.0, 72.2] | 0.0 [0.0, 0.0] | — |
| C. Fair LP, observed demand ε=0 | 51.8 [51.0, 52.6] | 67.0 [66.9, 67.1] | 74.7 [74.6, 74.8] | 33.7 [33.4, 34.0] | 30.5 [29.9, 31.0] | 33.0 [32.4, 33.7] | 5.2 [5.0, 5.5] | 0.103 [0.101, 0.105] | 72.1 [72.0, 72.1] | -9.5 [-10.1, -9.1] | 0.021 |
| C. Fair LP, observed demand ε=0.1 | 51.8 [50.9, 52.6] | 66.9 [66.9, 67.0] | 74.6 [74.5, 74.7] | 33.7 [33.4, 33.9] | 30.4 [29.8, 31.0] | 32.5 [31.8, 33.1] | 4.7 [4.5, 4.9] | 0.100 [0.098, 0.101] | 72.0 [72.0, 72.1] | -9.7 [-10.2, -9.2] | 0.021 |
| C. Fair LP, observed demand ε=0.25 | 52.0 [51.1, 52.8] | 67.0 [66.9, 67.0] | 74.6 [74.5, 74.7] | 33.6 [33.3, 33.9] | 30.5 [30.0, 31.1] | 32.5 [31.9, 33.0] | 4.8 [4.5, 5.0] | 0.098 [0.096, 0.100] | 72.0 [72.0, 72.1] | -9.3 [-9.7, -8.9] | 0.021 |
| C. Fair LP, observed demand ε=0.5 | 52.2 [51.4, 52.9] | 67.0 [66.9, 67.1] | 74.6 [74.5, 74.7] | 33.7 [33.4, 34.0] | 30.7 [30.1, 31.2] | 32.5 [31.9, 33.0] | 4.7 [4.5, 4.9] | 0.097 [0.096, 0.099] | 72.1 [72.0, 72.1] | -9.0 [-9.4, -8.5] | 0.021 |
| D. Fair LP, corrected demand ε=0 | 55.6 [54.6, 56.5] | 62.8 [62.7, 62.9] | 67.3 [67.2, 67.4] | 19.6 [19.3, 19.9] | 31.3 [30.8, 31.9] | 41.8 [41.1, 42.4] | 20.8 [20.4, 21.2] | 0.153 [0.152, 0.154] | 80.8 [80.6, 80.9] | -3.0 [-3.5, -2.6] | 0.021 |
| D. Fair LP, corrected demand ε=0.1 | 54.7 [53.7, 55.7] | 62.9 [62.8, 63.0] | 67.7 [67.6, 67.8] | 20.7 [20.4, 21.1] | 31.2 [30.5, 31.8] | 40.5 [39.8, 41.2] | 17.9 [17.5, 18.3] | 0.139 [0.137, 0.140] | 80.8 [80.7, 80.9] | -4.6 [-4.9, -4.1] | 0.021 |
| D. Fair LP, corrected demand ε=0.25 | 53.7 [52.8, 54.7] | 63.0 [62.9, 63.1] | 68.2 [68.1, 68.3] | 22.2 [21.9, 22.5] | 31.0 [30.4, 31.6] | 38.7 [38.0, 39.3] | 14.1 [13.6, 14.4] | 0.121 [0.119, 0.122] | 80.8 [80.7, 81.0] | -6.2 [-6.5, -5.9] | 0.021 |
| D. Fair LP, corrected demand ε=0.5 | 52.9 [52.0, 53.7] | 63.3 [63.2, 63.4] | 69.0 [68.9, 69.1] | 24.5 [24.3, 24.8] | 30.8 [30.3, 31.4] | 35.8 [35.1, 36.3] | 8.4 [8.1, 8.7] | 0.102 [0.101, 0.104] | 80.6 [80.5, 80.7] | -7.8 [-8.1, -7.4] | 0.021 |
| Max-min LP, corrected | 55.5 [54.5, 56.4] | 62.8 [62.7, 62.9] | 67.3 [67.2, 67.4] | 19.6 [19.3, 20.0] | 31.3 [30.7, 31.9] | 41.7 [41.0, 42.4] | 20.8 [20.4, 21.2] | 0.153 [0.151, 0.154] | 80.9 [80.8, 81.0] | -3.2 [-3.6, -2.8] | 0.021 |
| Max-min LP, observed | 51.8 [51.0, 52.6] | 67.0 [66.9, 67.1] | 74.7 [74.6, 74.8] | 33.7 [33.3, 34.0] | 30.5 [29.9, 31.0] | 33.0 [32.4, 33.7] | 5.2 [5.0, 5.5] | 0.103 [0.101, 0.104] | 72.1 [72.0, 72.1] | -9.6 [-10.1, -9.1] | 0.021 |

## Paired tests vs B (main study)

| dataset | policy_key | metric | n | baseline_mean | policy_mean | diff_mean | diff_ci_lo | diff_ci_hi | wins | losses | wilcoxon_p | holm_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | fair_lp-corrected-e0 | mean_wait_h | 8 | 35.7528 | 34.7943 | -0.9584 | -1.8224 | -0.2097 | 5 | 3 | 0.1094 | 0.25 |
| real | fair_lp-corrected-e0 | p90_wait_h | 8 | 77.5164 | 73.8238 | -3.6926 | -6.4906 | -1.2134 | 6 | 2 | 0.0391 | 0.25 |
| real | fair_lp-corrected-e0 | sla_fail_share | 8 | 0.184 | 0.1777 | -0.0063 | -0.0106 | -0.0025 | 6 | 0 | 0.0312 | 0.3438 |
| real | fair_lp-corrected-e0 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1889 | -0.0087 | -0.0186 | -0.0006 | 5 | 1 | 0.1562 | 1.0 |
| real | fair_lp-corrected-e0 | sla_fail_share_gap | 8 | 0.0243 | 0.0257 | 0.0015 | -0.0157 | 0.0134 | 1 | 5 | 0.4375 | 1.0 |
| real | fair_lp-corrected-e0 | mean_wait_h_worst_q | 8 | 37.2268 | 36.0118 | -1.2151 | -2.46 | -0.1356 | 5 | 3 | 0.25 | 0.875 |
| real | fair_lp-corrected-e0 | mean_wait_h_gap | 8 | 2.6822 | 2.8882 | 0.206 | -1.5067 | 1.5163 | 1 | 7 | 0.1953 | 1.0 |
| real | fair_lp-corrected-e0 | mean_wait_h_ratio | 8 | 1.067 | 1.0952 | 0.0282 | -0.0096 | 0.0564 | 1 | 7 | 0.1953 | 1.0 |
| real | fair_lp-corrected-e0 | gini_nta_wait | 8 | 0.1052 | 0.1088 | 0.0036 | -0.0012 | 0.0085 | 2 | 6 | 0.25 | 1.0 |
| real | fair_lp-corrected-e0 | utilisation | 8 | 0.7845 | 0.7863 | 0.0018 | 0.0007 | 0.0031 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0 | proactive_inspections | 8 | 0.0 | 75.75 | 75.75 | 31.7469 | 127.2531 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0 | pof_mean_wait | 8 | 0.0 | -0.0119 | -0.0119 | -0.0274 | 0.0043 | 5 | 3 | 0.1953 | 0.25 |
| real | fair_lp-corrected-e0.1 | mean_wait_h | 8 | 35.7528 | 34.7644 | -0.9884 | -1.9387 | -0.2407 | 7 | 1 | 0.0156 | 0.1562 |
| real | fair_lp-corrected-e0.1 | p90_wait_h | 8 | 77.5164 | 73.6374 | -3.8789 | -6.6423 | -1.4015 | 7 | 1 | 0.0156 | 0.1562 |
| real | fair_lp-corrected-e0.1 | sla_fail_share | 8 | 0.184 | 0.1778 | -0.0062 | -0.0105 | -0.0018 | 5 | 1 | 0.0625 | 0.3438 |
| real | fair_lp-corrected-e0.1 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1869 | -0.0108 | -0.0167 | -0.0044 | 5 | 1 | 0.0625 | 0.625 |
| real | fair_lp-corrected-e0.1 | sla_fail_share_gap | 8 | 0.0243 | 0.017 | -0.0073 | -0.0235 | 0.0057 | 4 | 2 | 0.5625 | 1.0 |
| real | fair_lp-corrected-e0.1 | mean_wait_h_worst_q | 8 | 37.2268 | 35.5852 | -1.6416 | -2.7384 | -0.6193 | 7 | 1 | 0.0156 | 0.1562 |
| real | fair_lp-corrected-e0.1 | mean_wait_h_gap | 8 | 2.6822 | 1.647 | -1.0352 | -2.7769 | 0.0942 | 6 | 2 | 0.1484 | 1.0 |
| real | fair_lp-corrected-e0.1 | mean_wait_h_ratio | 8 | 1.067 | 1.0493 | -0.0177 | -0.0495 | 0.0053 | 6 | 2 | 0.25 | 1.0 |
| real | fair_lp-corrected-e0.1 | gini_nta_wait | 8 | 0.1052 | 0.1064 | 0.0012 | -0.0028 | 0.0055 | 3 | 5 | 0.6406 | 1.0 |
| real | fair_lp-corrected-e0.1 | utilisation | 8 | 0.7845 | 0.7866 | 0.0021 | 0.0008 | 0.0035 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0.1 | proactive_inspections | 8 | 0.0 | 71.875 | 71.875 | 29.25 | 122.0062 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0.1 | pof_mean_wait | 8 | 0.0 | -0.0183 | -0.0183 | -0.0295 | -0.0082 | 7 | 1 | 0.0156 | 0.1562 |
| real | fair_lp-corrected-e0.25 | mean_wait_h | 8 | 35.7528 | 34.7438 | -1.009 | -1.9321 | -0.2529 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-corrected-e0.25 | p90_wait_h | 8 | 77.5164 | 73.812 | -3.7044 | -6.3873 | -1.3033 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-corrected-e0.25 | sla_fail_share | 8 | 0.184 | 0.1766 | -0.0074 | -0.012 | -0.0035 | 6 | 0 | 0.0312 | 0.3438 |
| real | fair_lp-corrected-e0.25 | sla_fail_share_worst_q | 8 | 0.1976 | 0.192 | -0.0056 | -0.0136 | 0.0024 | 4 | 2 | 0.2188 | 1.0 |
| real | fair_lp-corrected-e0.25 | sla_fail_share_gap | 8 | 0.0243 | 0.0226 | -0.0017 | -0.0177 | 0.0127 | 3 | 3 | 1.0 | 1.0 |
| real | fair_lp-corrected-e0.25 | mean_wait_h_worst_q | 8 | 37.2268 | 36.6457 | -0.5812 | -1.1073 | -0.1536 | 7 | 0 | 0.0156 | 0.1562 |
| real | fair_lp-corrected-e0.25 | mean_wait_h_gap | 8 | 2.6822 | 2.8941 | 0.2118 | -1.2316 | 1.4109 | 3 | 4 | 0.5781 | 1.0 |
| real | fair_lp-corrected-e0.25 | mean_wait_h_ratio | 8 | 1.067 | 1.07 | 0.003 | -0.023 | 0.0241 | 2 | 5 | 0.5781 | 1.0 |
| real | fair_lp-corrected-e0.25 | gini_nta_wait | 8 | 0.1052 | 0.1074 | 0.0022 | -0.0016 | 0.0059 | 2 | 5 | 0.375 | 1.0 |
| real | fair_lp-corrected-e0.25 | utilisation | 8 | 0.7845 | 0.7866 | 0.0021 | 0.0008 | 0.0035 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0.25 | proactive_inspections | 8 | 0.0 | 73.125 | 73.125 | 29.4969 | 122.8844 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0.25 | pof_mean_wait | 8 | 0.0 | -0.0185 | -0.0185 | -0.0306 | -0.0074 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-corrected-e0.5 | mean_wait_h | 8 | 35.7528 | 34.7256 | -1.0271 | -1.869 | -0.3246 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-corrected-e0.5 | p90_wait_h | 8 | 77.5164 | 73.9979 | -3.5185 | -6.0628 | -1.1862 | 5 | 2 | 0.0781 | 0.25 |
| real | fair_lp-corrected-e0.5 | sla_fail_share | 8 | 0.184 | 0.1769 | -0.0071 | -0.011 | -0.0034 | 6 | 0 | 0.0312 | 0.3438 |
| real | fair_lp-corrected-e0.5 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1961 | -0.0015 | -0.0094 | 0.0063 | 3 | 3 | 0.8438 | 1.0 |
| real | fair_lp-corrected-e0.5 | sla_fail_share_gap | 8 | 0.0243 | 0.0275 | 0.0032 | -0.0135 | 0.0187 | 2 | 4 | 0.6875 | 1.0 |
| real | fair_lp-corrected-e0.5 | mean_wait_h_worst_q | 8 | 37.2268 | 36.7565 | -0.4703 | -1.0595 | -0.0474 | 5 | 1 | 0.0938 | 0.6562 |
| real | fair_lp-corrected-e0.5 | mean_wait_h_gap | 8 | 2.6822 | 3.1778 | 0.4956 | -0.942 | 1.7845 | 3 | 4 | 0.6875 | 1.0 |
| real | fair_lp-corrected-e0.5 | mean_wait_h_ratio | 8 | 1.067 | 1.0775 | 0.0105 | -0.016 | 0.0347 | 3 | 4 | 0.5781 | 1.0 |
| real | fair_lp-corrected-e0.5 | gini_nta_wait | 8 | 0.1052 | 0.1069 | 0.0017 | -0.0015 | 0.0054 | 4 | 3 | 0.6875 | 1.0 |
| real | fair_lp-corrected-e0.5 | utilisation | 8 | 0.7845 | 0.7865 | 0.002 | 0.0008 | 0.0034 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0.5 | proactive_inspections | 8 | 0.0 | 74.0 | 74.0 | 28.875 | 124.5 | 0 | 8 | 0.0078 | 0.0859 |
| real | fair_lp-corrected-e0.5 | pof_mean_wait | 8 | 0.0 | -0.019 | -0.019 | -0.029 | -0.0088 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-raw-e0 | mean_wait_h | 8 | 35.7528 | 34.8268 | -0.926 | -1.7635 | -0.1706 | 5 | 2 | 0.0781 | 0.25 |
| real | fair_lp-raw-e0 | p90_wait_h | 8 | 77.5164 | 73.8688 | -3.6476 | -6.2071 | -1.2873 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-raw-e0 | sla_fail_share | 8 | 0.184 | 0.1776 | -0.0064 | -0.0112 | -0.0017 | 5 | 1 | 0.0625 | 0.3438 |
| real | fair_lp-raw-e0 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1915 | -0.0061 | -0.0115 | -0.0009 | 4 | 2 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0 | sla_fail_share_gap | 8 | 0.0243 | 0.022 | -0.0023 | -0.0148 | 0.0078 | 3 | 3 | 1.0 | 1.0 |
| real | fair_lp-raw-e0 | mean_wait_h_worst_q | 8 | 37.2268 | 36.1343 | -1.0925 | -1.7728 | -0.4109 | 5 | 3 | 0.1094 | 0.6562 |
| real | fair_lp-raw-e0 | mean_wait_h_gap | 8 | 2.6822 | 1.9949 | -0.6873 | -1.6851 | -0.0102 | 5 | 3 | 0.25 | 1.0 |
| real | fair_lp-raw-e0 | mean_wait_h_ratio | 8 | 1.067 | 1.0476 | -0.0194 | -0.0431 | 0.0002 | 5 | 3 | 0.25 | 1.0 |
| real | fair_lp-raw-e0 | gini_nta_wait | 8 | 0.1052 | 0.108 | 0.0028 | -0.0014 | 0.0074 | 2 | 6 | 0.3828 | 1.0 |
| real | fair_lp-raw-e0 | utilisation | 8 | 0.7845 | 0.7844 | -0.0 | -0.0002 | 0.0001 | 3 | 4 | 1.0 | 1.0 |
| real | fair_lp-raw-e0 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0 | pof_mean_wait | 8 | 0.0 | -0.0162 | -0.0162 | -0.0283 | -0.0048 | 5 | 2 | 0.0781 | 0.25 |
| real | fair_lp-raw-e0.1 | mean_wait_h | 8 | 35.7528 | 34.8997 | -0.853 | -1.6791 | -0.1718 | 7 | 0 | 0.0156 | 0.1562 |
| real | fair_lp-raw-e0.1 | p90_wait_h | 8 | 77.5164 | 73.9651 | -3.5512 | -6.189 | -1.23 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-raw-e0.1 | sla_fail_share | 8 | 0.184 | 0.1781 | -0.0059 | -0.0101 | -0.0024 | 6 | 0 | 0.0312 | 0.3438 |
| real | fair_lp-raw-e0.1 | sla_fail_share_worst_q | 8 | 0.1976 | 0.191 | -0.0066 | -0.0143 | 0.0005 | 5 | 1 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.1 | sla_fail_share_gap | 8 | 0.0243 | 0.0192 | -0.005 | -0.0225 | 0.0091 | 4 | 2 | 0.8438 | 1.0 |
| real | fair_lp-raw-e0.1 | mean_wait_h_worst_q | 8 | 37.2268 | 36.533 | -0.6939 | -1.2697 | -0.1989 | 6 | 2 | 0.1094 | 0.6562 |
| real | fair_lp-raw-e0.1 | mean_wait_h_gap | 8 | 2.6822 | 2.4944 | -0.1878 | -1.4542 | 0.745 | 4 | 4 | 0.9453 | 1.0 |
| real | fair_lp-raw-e0.1 | mean_wait_h_ratio | 8 | 1.067 | 1.0616 | -0.0054 | -0.0293 | 0.0127 | 4 | 4 | 0.8438 | 1.0 |
| real | fair_lp-raw-e0.1 | gini_nta_wait | 8 | 0.1052 | 0.1072 | 0.002 | -0.0018 | 0.0063 | 3 | 5 | 0.6406 | 1.0 |
| real | fair_lp-raw-e0.1 | utilisation | 8 | 0.7845 | 0.7845 | -0.0 | -0.0002 | 0.0002 | 3 | 4 | 0.9062 | 1.0 |
| real | fair_lp-raw-e0.1 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0.1 | pof_mean_wait | 8 | 0.0 | -0.0148 | -0.0148 | -0.0253 | -0.0057 | 7 | 0 | 0.0156 | 0.1562 |
| real | fair_lp-raw-e0.25 | mean_wait_h | 8 | 35.7528 | 34.8171 | -0.9356 | -1.8906 | -0.2026 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-raw-e0.25 | p90_wait_h | 8 | 77.5164 | 74.0521 | -3.4642 | -5.9639 | -1.2487 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-raw-e0.25 | sla_fail_share | 8 | 0.184 | 0.1772 | -0.0068 | -0.0108 | -0.003 | 6 | 0 | 0.0312 | 0.3438 |
| real | fair_lp-raw-e0.25 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1959 | -0.0017 | -0.0077 | 0.0041 | 3 | 3 | 0.6875 | 1.0 |
| real | fair_lp-raw-e0.25 | sla_fail_share_gap | 8 | 0.0243 | 0.0265 | 0.0022 | -0.0132 | 0.016 | 2 | 4 | 0.6875 | 1.0 |
| real | fair_lp-raw-e0.25 | mean_wait_h_worst_q | 8 | 37.2268 | 37.0264 | -0.2004 | -0.4455 | 0.0706 | 6 | 1 | 0.2188 | 0.875 |
| real | fair_lp-raw-e0.25 | mean_wait_h_gap | 8 | 2.6822 | 3.4494 | 0.7672 | -0.4503 | 2.0788 | 3 | 4 | 0.4688 | 1.0 |
| real | fair_lp-raw-e0.25 | mean_wait_h_ratio | 8 | 1.067 | 1.0809 | 0.0139 | -0.01 | 0.0372 | 3 | 4 | 0.375 | 1.0 |
| real | fair_lp-raw-e0.25 | gini_nta_wait | 8 | 0.1052 | 0.1081 | 0.0029 | 0.0001 | 0.0064 | 2 | 5 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.25 | utilisation | 8 | 0.7845 | 0.7846 | 0.0001 | -0.0 | 0.0003 | 2 | 3 | 0.875 | 1.0 |
| real | fair_lp-raw-e0.25 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0.25 | pof_mean_wait | 8 | 0.0 | -0.0168 | -0.0168 | -0.0278 | -0.0064 | 6 | 1 | 0.0312 | 0.25 |
| real | fair_lp-raw-e0.5 | mean_wait_h | 8 | 35.7528 | 34.9712 | -0.7816 | -1.4461 | -0.2009 | 5 | 1 | 0.0625 | 0.25 |
| real | fair_lp-raw-e0.5 | p90_wait_h | 8 | 77.5164 | 74.2189 | -3.2975 | -5.6459 | -1.1415 | 7 | 0 | 0.0156 | 0.1562 |
| real | fair_lp-raw-e0.5 | sla_fail_share | 8 | 0.184 | 0.1792 | -0.0048 | -0.0082 | -0.0017 | 5 | 1 | 0.0625 | 0.3438 |
| real | fair_lp-raw-e0.5 | sla_fail_share_worst_q | 8 | 0.1976 | 0.1976 | 0.0 | -0.0074 | 0.0078 | 3 | 3 | 0.8438 | 1.0 |
| real | fair_lp-raw-e0.5 | sla_fail_share_gap | 8 | 0.0243 | 0.0279 | 0.0036 | -0.0102 | 0.0185 | 3 | 3 | 0.6875 | 1.0 |
| real | fair_lp-raw-e0.5 | mean_wait_h_worst_q | 8 | 37.2268 | 37.2658 | 0.039 | -0.3759 | 0.5676 | 4 | 3 | 0.8125 | 0.875 |
| real | fair_lp-raw-e0.5 | mean_wait_h_gap | 8 | 2.6822 | 3.5275 | 0.8453 | -0.3475 | 2.2009 | 1 | 6 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.5 | mean_wait_h_ratio | 8 | 1.067 | 1.0846 | 0.0177 | -0.0026 | 0.0366 | 1 | 6 | 0.1562 | 1.0 |
| real | fair_lp-raw-e0.5 | gini_nta_wait | 8 | 0.1052 | 0.1087 | 0.0034 | 0.001 | 0.0065 | 1 | 6 | 0.0312 | 0.3125 |
| real | fair_lp-raw-e0.5 | utilisation | 8 | 0.7845 | 0.7845 | -0.0 | -0.0002 | 0.0002 | 5 | 1 | 0.4062 | 1.0 |
| real | fair_lp-raw-e0.5 | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fair_lp-raw-e0.5 | pof_mean_wait | 8 | 0.0 | -0.0141 | -0.0141 | -0.024 | -0.0048 | 5 | 1 | 0.0625 | 0.25 |
| real | fcfs-raw | mean_wait_h | 8 | 35.7528 | 33.4632 | -2.2896 | -3.9728 | -0.8171 | 8 | 0 | 0.0078 | 0.0859 |
| real | fcfs-raw | p90_wait_h | 8 | 77.5164 | 66.1085 | -11.4079 | -18.679 | -4.7127 | 8 | 0 | 0.0078 | 0.0859 |
| real | fcfs-raw | sla_fail_share | 8 | 0.184 | 0.1625 | -0.0215 | -0.0407 | -0.0053 | 5 | 1 | 0.0625 | 0.3438 |
| real | fcfs-raw | sla_fail_share_worst_q | 8 | 0.1976 | 0.1801 | -0.0176 | -0.0443 | 0.0059 | 4 | 2 | 0.3125 | 1.0 |
| real | fcfs-raw | sla_fail_share_gap | 8 | 0.0243 | 0.0235 | -0.0008 | -0.0155 | 0.0169 | 4 | 2 | 0.6875 | 1.0 |
| real | fcfs-raw | mean_wait_h_worst_q | 8 | 37.2268 | 35.3435 | -1.8834 | -2.9147 | -0.8805 | 8 | 0 | 0.0078 | 0.0859 |
| real | fcfs-raw | mean_wait_h_gap | 8 | 2.6822 | 2.6129 | -0.0693 | -1.2223 | 0.9905 | 5 | 3 | 0.8438 | 1.0 |
| real | fcfs-raw | mean_wait_h_ratio | 8 | 1.067 | 1.0593 | -0.0077 | -0.0302 | 0.014 | 5 | 3 | 0.5469 | 1.0 |
| real | fcfs-raw | gini_nta_wait | 8 | 0.1052 | 0.0993 | -0.006 | -0.0105 | -0.0019 | 7 | 1 | 0.0234 | 0.2578 |
| real | fcfs-raw | utilisation | 8 | 0.7845 | 0.7846 | 0.0001 | -0.0001 | 0.0005 | 3 | 4 | 0.7188 | 1.0 |
| real | fcfs-raw | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | fcfs-raw | pof_mean_wait | 8 | 0.0 | -0.0477 | -0.0477 | -0.067 | -0.0283 | 8 | 0 | 0.0078 | 0.0859 |
| real | maxmin_lp-corrected | mean_wait_h | 8 | 35.7528 | 34.8812 | -0.8715 | -1.6988 | -0.1662 | 5 | 3 | 0.1094 | 0.25 |
| real | maxmin_lp-corrected | p90_wait_h | 8 | 77.5164 | 73.9393 | -3.577 | -6.228 | -1.1112 | 6 | 2 | 0.0391 | 0.25 |
| real | maxmin_lp-corrected | sla_fail_share | 8 | 0.184 | 0.1782 | -0.0059 | -0.0097 | -0.0021 | 5 | 1 | 0.0625 | 0.3438 |
| real | maxmin_lp-corrected | sla_fail_share_worst_q | 8 | 0.1976 | 0.189 | -0.0086 | -0.0181 | -0.001 | 5 | 1 | 0.0938 | 0.8438 |
| real | maxmin_lp-corrected | sla_fail_share_gap | 8 | 0.0243 | 0.0255 | 0.0013 | -0.0163 | 0.0149 | 1 | 5 | 0.4375 | 1.0 |
| real | maxmin_lp-corrected | mean_wait_h_worst_q | 8 | 37.2268 | 35.9275 | -1.2993 | -2.508 | -0.2404 | 4 | 4 | 0.3125 | 0.875 |
| real | maxmin_lp-corrected | mean_wait_h_gap | 8 | 2.6822 | 2.6855 | 0.0033 | -1.7637 | 1.2064 | 1 | 7 | 0.1953 | 1.0 |
| real | maxmin_lp-corrected | mean_wait_h_ratio | 8 | 1.067 | 1.084 | 0.017 | -0.0213 | 0.0485 | 1 | 7 | 0.1953 | 1.0 |
| real | maxmin_lp-corrected | gini_nta_wait | 8 | 0.1052 | 0.1085 | 0.0033 | -0.0015 | 0.0081 | 2 | 6 | 0.3125 | 1.0 |
| real | maxmin_lp-corrected | utilisation | 8 | 0.7845 | 0.7865 | 0.002 | 0.0008 | 0.0035 | 0 | 8 | 0.0078 | 0.0859 |
| real | maxmin_lp-corrected | proactive_inspections | 8 | 0.0 | 74.75 | 74.75 | 31.625 | 124.0 | 0 | 8 | 0.0078 | 0.0859 |
| real | maxmin_lp-corrected | pof_mean_wait | 8 | 0.0 | -0.015 | -0.015 | -0.0265 | -0.0044 | 5 | 3 | 0.1094 | 0.25 |
| real | maxmin_lp-raw | mean_wait_h | 8 | 35.7528 | 34.9025 | -0.8502 | -1.7405 | -0.1339 | 6 | 1 | 0.0469 | 0.25 |
| real | maxmin_lp-raw | p90_wait_h | 8 | 77.5164 | 73.8804 | -3.636 | -6.2017 | -1.3281 | 6 | 1 | 0.0312 | 0.25 |
| real | maxmin_lp-raw | sla_fail_share | 8 | 0.184 | 0.1771 | -0.0069 | -0.0114 | -0.0032 | 6 | 0 | 0.0312 | 0.3438 |
| real | maxmin_lp-raw | sla_fail_share_worst_q | 8 | 0.1976 | 0.1894 | -0.0082 | -0.0134 | -0.0032 | 6 | 0 | 0.0312 | 0.3438 |
| real | maxmin_lp-raw | sla_fail_share_gap | 8 | 0.0243 | 0.0193 | -0.005 | -0.0167 | 0.0055 | 4 | 2 | 0.5625 | 1.0 |
| real | maxmin_lp-raw | mean_wait_h_worst_q | 8 | 37.2268 | 36.0013 | -1.2255 | -1.9993 | -0.4925 | 6 | 2 | 0.0391 | 0.3125 |
| real | maxmin_lp-raw | mean_wait_h_gap | 8 | 2.6822 | 1.7753 | -0.9069 | -1.9279 | -0.168 | 7 | 1 | 0.0391 | 0.4297 |
| real | maxmin_lp-raw | mean_wait_h_ratio | 8 | 1.067 | 1.0443 | -0.0227 | -0.0467 | -0.0035 | 6 | 2 | 0.0781 | 0.8594 |
| real | maxmin_lp-raw | gini_nta_wait | 8 | 0.1052 | 0.1078 | 0.0026 | -0.0013 | 0.0068 | 2 | 6 | 0.3828 | 1.0 |
| real | maxmin_lp-raw | utilisation | 8 | 0.7845 | 0.7844 | -0.0001 | -0.0003 | 0.0001 | 4 | 3 | 0.7188 | 1.0 |
| real | maxmin_lp-raw | proactive_inspections | 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| real | maxmin_lp-raw | pof_mean_wait | 8 | 0.0 | -0.0147 | -0.0147 | -0.0267 | -0.0036 | 6 | 1 | 0.0469 | 0.25 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h | 10 | 57.3087 | 55.5639 | -1.7448 | -2.0019 | -1.49 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | p90_wait_h | 10 | 153.2258 | 147.2458 | -5.98 | -6.8839 | -5.1913 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | sla_fail_share | 10 | 0.3252 | 0.3134 | -0.0118 | -0.0135 | -0.0102 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | sla_fail_share_worst_q | 10 | 0.3671 | 0.4175 | 0.0504 | 0.0479 | 0.0528 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | sla_fail_share_gap | 10 | 0.0889 | 0.2077 | 0.1188 | 0.1134 | 0.1238 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h_worst_q | 10 | 63.8076 | 75.4139 | 11.6064 | 11.2304 | 11.9918 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h_gap | 10 | 14.1512 | 36.4833 | 22.3321 | 21.6594 | 23.1192 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | mean_wait_h_ratio | 10 | 1.2851 | 1.9372 | 0.6521 | 0.6333 | 0.6707 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | gini_nta_wait | 10 | 0.0744 | 0.1529 | 0.0785 | 0.0763 | 0.0808 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | utilisation | 10 | 0.7212 | 0.8075 | 0.0863 | 0.0854 | 0.0874 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | proactive_inspections | 10 | 0.0 | 19342.9 | 19342.9 | 19146.9975 | 19549.1025 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | pof_mean_wait | 10 | 0.0 | -0.0304 | -0.0304 | -0.0347 | -0.026 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | true_unresolved_share | 10 | 0.6742 | 0.6284 | -0.0458 | -0.0464 | -0.0452 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6733 | -0.0808 | -0.0817 | -0.0799 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | true_unresolved_share_gap | 10 | 0.3509 | 0.1963 | -0.1547 | -0.1567 | -0.1526 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0 | proactive_wasted_share | 10 | 0.0 | 0.5162 | 0.5162 | 0.513 | 0.5198 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h | 10 | 57.3087 | 54.6982 | -2.6105 | -2.8458 | -2.3515 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | p90_wait_h | 10 | 153.2258 | 144.152 | -9.0738 | -9.9992 | -8.2084 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | sla_fail_share | 10 | 0.3252 | 0.3117 | -0.0134 | -0.0148 | -0.0119 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | sla_fail_share_worst_q | 10 | 0.3671 | 0.4051 | 0.038 | 0.0349 | 0.0414 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | sla_fail_share_gap | 10 | 0.0889 | 0.1789 | 0.09 | 0.0848 | 0.0951 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h_worst_q | 10 | 63.8076 | 72.176 | 8.3684 | 7.8934 | 8.8526 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h_gap | 10 | 14.1512 | 31.3045 | 17.1533 | 16.516 | 17.8931 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | mean_wait_h_ratio | 10 | 1.2851 | 1.7659 | 0.4808 | 0.4637 | 0.4976 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | gini_nta_wait | 10 | 0.0744 | 0.1387 | 0.0643 | 0.0624 | 0.0662 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | utilisation | 10 | 0.7212 | 0.8081 | 0.0869 | 0.0859 | 0.0879 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | proactive_inspections | 10 | 0.0 | 18972.2 | 18972.2 | 18765.8875 | 19181.9025 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | pof_mean_wait | 10 | 0.0 | -0.0455 | -0.0455 | -0.0493 | -0.0413 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | true_unresolved_share | 10 | 0.6742 | 0.6292 | -0.045 | -0.0453 | -0.0446 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6769 | -0.0772 | -0.0779 | -0.0764 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | true_unresolved_share_gap | 10 | 0.3509 | 0.2074 | -0.1435 | -0.1459 | -0.141 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.1 | proactive_wasted_share | 10 | 0.0 | 0.5178 | 0.5178 | 0.5151 | 0.5207 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h | 10 | 57.3087 | 53.734 | -3.5747 | -3.7812 | -3.3813 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | p90_wait_h | 10 | 153.2258 | 140.6887 | -12.5371 | -13.2871 | -11.8323 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | sla_fail_share | 10 | 0.3252 | 0.3102 | -0.015 | -0.0165 | -0.0136 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3868 | 0.0196 | 0.0168 | 0.0223 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | sla_fail_share_gap | 10 | 0.0889 | 0.1407 | 0.0518 | 0.0457 | 0.0575 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h_worst_q | 10 | 63.8076 | 67.7635 | 3.9559 | 3.5642 | 4.3642 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h_gap | 10 | 14.1512 | 24.2683 | 10.1171 | 9.4549 | 10.8386 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | mean_wait_h_ratio | 10 | 1.2851 | 1.558 | 0.2729 | 0.2551 | 0.2906 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | gini_nta_wait | 10 | 0.0744 | 0.1208 | 0.0464 | 0.0446 | 0.0482 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | utilisation | 10 | 0.7212 | 0.8083 | 0.0872 | 0.0862 | 0.0882 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | proactive_inspections | 10 | 0.0 | 18560.1 | 18560.1 | 18352.4975 | 18775.3 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | pof_mean_wait | 10 | 0.0 | -0.0623 | -0.0623 | -0.0652 | -0.0594 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | true_unresolved_share | 10 | 0.6742 | 0.6303 | -0.0438 | -0.0442 | -0.0433 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6817 | -0.0723 | -0.0731 | -0.0715 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | true_unresolved_share_gap | 10 | 0.3509 | 0.2224 | -0.1285 | -0.1303 | -0.1265 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.25 | proactive_wasted_share | 10 | 0.0 | 0.518 | 0.518 | 0.5153 | 0.5208 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h | 10 | 57.3087 | 52.853 | -4.4556 | -4.7452 | -4.204 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | p90_wait_h | 10 | 153.2258 | 138.0425 | -15.1833 | -16.0176 | -14.4212 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | sla_fail_share | 10 | 0.3252 | 0.3082 | -0.0169 | -0.0185 | -0.0155 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3576 | -0.0095 | -0.0127 | -0.0069 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | sla_fail_share_gap | 10 | 0.0889 | 0.0839 | -0.005 | -0.01 | -0.0005 | 7 | 3 | 0.1055 | 0.1055 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h_worst_q | 10 | 63.8076 | 61.4573 | -2.3502 | -2.8017 | -1.9199 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h_gap | 10 | 14.1512 | 14.3336 | 0.1824 | -0.5015 | 0.8455 | 5 | 5 | 0.5566 | 0.5566 |
| synthetic | fair_lp-corrected-e0.5 | mean_wait_h_ratio | 10 | 1.2851 | 1.3042 | 0.0191 | 0.0031 | 0.0352 | 4 | 6 | 0.1309 | 0.1309 |
| synthetic | fair_lp-corrected-e0.5 | gini_nta_wait | 10 | 0.0744 | 0.1022 | 0.0278 | 0.0263 | 0.0293 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | utilisation | 10 | 0.7212 | 0.8059 | 0.0847 | 0.0838 | 0.0857 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | proactive_inspections | 10 | 0.0 | 17722.5 | 17722.5 | 17514.3975 | 17934.4075 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | pof_mean_wait | 10 | 0.0 | -0.0776 | -0.0776 | -0.0812 | -0.0743 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | true_unresolved_share | 10 | 0.6742 | 0.6326 | -0.0415 | -0.0419 | -0.0411 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.6902 | -0.0639 | -0.0647 | -0.0632 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | true_unresolved_share_gap | 10 | 0.3509 | 0.2454 | -0.1055 | -0.1071 | -0.1038 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-corrected-e0.5 | proactive_wasted_share | 10 | 0.0 | 0.5177 | 0.5177 | 0.515 | 0.5205 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | mean_wait_h | 10 | 57.3087 | 51.8295 | -5.4792 | -5.8463 | -5.1363 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | p90_wait_h | 10 | 153.2258 | 134.6918 | -18.534 | -19.7048 | -17.467 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | sla_fail_share | 10 | 0.3252 | 0.3046 | -0.0206 | -0.0226 | -0.0187 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3304 | -0.0367 | -0.0391 | -0.0344 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | sla_fail_share_gap | 10 | 0.0889 | 0.0521 | -0.0368 | -0.039 | -0.0344 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | mean_wait_h_worst_q | 10 | 63.8076 | 55.549 | -8.2586 | -8.6714 | -7.8629 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | mean_wait_h_gap | 10 | 14.1512 | 7.4812 | -6.67 | -7.1072 | -6.2824 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | mean_wait_h_ratio | 10 | 1.2851 | 1.1557 | -0.1295 | -0.1389 | -0.1205 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | gini_nta_wait | 10 | 0.0744 | 0.1026 | 0.0281 | 0.0267 | 0.0293 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0 | pof_mean_wait | 10 | 0.0 | -0.0955 | -0.0955 | -0.1005 | -0.0907 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | true_unresolved_share | 10 | 0.6742 | 0.6698 | -0.0044 | -0.0048 | -0.004 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7472 | -0.0069 | -0.0073 | -0.0065 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | true_unresolved_share_gap | 10 | 0.3509 | 0.3369 | -0.014 | -0.015 | -0.0131 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h | 10 | 57.3087 | 51.7601 | -5.5485 | -5.9201 | -5.2166 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | p90_wait_h | 10 | 153.2258 | 134.6606 | -18.5651 | -19.7935 | -17.4999 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | sla_fail_share | 10 | 0.3252 | 0.3038 | -0.0213 | -0.0231 | -0.0198 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3246 | -0.0425 | -0.0447 | -0.0403 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | sla_fail_share_gap | 10 | 0.0889 | 0.0469 | -0.042 | -0.0449 | -0.0388 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h_worst_q | 10 | 63.8076 | 54.7409 | -9.0667 | -9.507 | -8.6598 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h_gap | 10 | 14.1512 | 6.8461 | -7.3051 | -7.7882 | -6.8559 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | mean_wait_h_ratio | 10 | 1.2851 | 1.143 | -0.1421 | -0.1527 | -0.1319 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | gini_nta_wait | 10 | 0.0744 | 0.0995 | 0.0251 | 0.0237 | 0.0263 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0009 | -0.0006 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.1 | pof_mean_wait | 10 | 0.0 | -0.0967 | -0.0967 | -0.1018 | -0.0922 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | true_unresolved_share | 10 | 0.6742 | 0.6695 | -0.0047 | -0.0052 | -0.0042 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7463 | -0.0078 | -0.0083 | -0.0072 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | true_unresolved_share_gap | 10 | 0.3509 | 0.3367 | -0.0142 | -0.0153 | -0.0132 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.1 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h | 10 | 57.3087 | 51.9705 | -5.3382 | -5.6601 | -5.0571 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | p90_wait_h | 10 | 153.2258 | 135.24 | -17.9858 | -18.9585 | -17.1689 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | sla_fail_share | 10 | 0.3252 | 0.3055 | -0.0197 | -0.0214 | -0.018 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3247 | -0.0424 | -0.0453 | -0.0395 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | sla_fail_share_gap | 10 | 0.0889 | 0.0478 | -0.0411 | -0.0451 | -0.0365 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h_worst_q | 10 | 63.8076 | 54.5377 | -9.2699 | -9.751 | -8.8466 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h_gap | 10 | 14.1512 | 6.5981 | -7.5531 | -8.0645 | -7.0322 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | mean_wait_h_ratio | 10 | 1.2851 | 1.1378 | -0.1473 | -0.158 | -0.1367 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | gini_nta_wait | 10 | 0.0744 | 0.0982 | 0.0238 | 0.0221 | 0.0251 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.25 | pof_mean_wait | 10 | 0.0 | -0.093 | -0.093 | -0.0972 | -0.0893 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | true_unresolved_share | 10 | 0.6742 | 0.6696 | -0.0045 | -0.005 | -0.0042 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7461 | -0.008 | -0.0084 | -0.0075 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | true_unresolved_share_gap | 10 | 0.3509 | 0.3361 | -0.0148 | -0.016 | -0.0136 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.25 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h | 10 | 57.3087 | 52.1566 | -5.1521 | -5.505 | -4.8248 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | p90_wait_h | 10 | 153.2258 | 135.7956 | -17.4302 | -18.478 | -16.4124 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | sla_fail_share | 10 | 0.3252 | 0.3068 | -0.0184 | -0.0206 | -0.0163 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | sla_fail_share_worst_q | 10 | 0.3671 | 0.3248 | -0.0423 | -0.0449 | -0.0395 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | sla_fail_share_gap | 10 | 0.0889 | 0.0469 | -0.0421 | -0.0456 | -0.0382 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h_worst_q | 10 | 63.8076 | 54.573 | -9.2345 | -9.7069 | -8.8134 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h_gap | 10 | 14.1512 | 6.6887 | -7.4625 | -8.0349 | -6.9339 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | mean_wait_h_ratio | 10 | 1.2851 | 1.1397 | -0.1454 | -0.1577 | -0.1334 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | gini_nta_wait | 10 | 0.0744 | 0.0973 | 0.0229 | 0.0212 | 0.0241 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fair_lp-raw-e0.5 | pof_mean_wait | 10 | 0.0 | -0.0897 | -0.0897 | -0.0942 | -0.0854 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | true_unresolved_share | 10 | 0.6742 | 0.6698 | -0.0044 | -0.0048 | -0.0039 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7461 | -0.008 | -0.0084 | -0.0075 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | true_unresolved_share_gap | 10 | 0.3509 | 0.3366 | -0.0144 | -0.0153 | -0.0134 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fair_lp-raw-e0.5 | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fcfs-raw | mean_wait_h | 10 | 57.3087 | 43.511 | -13.7977 | -14.2899 | -13.3089 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | p90_wait_h | 10 | 153.2258 | 106.163 | -47.0628 | -48.4998 | -45.5732 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | sla_fail_share | 10 | 0.3252 | 0.2583 | -0.0668 | -0.0697 | -0.064 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | sla_fail_share_worst_q | 10 | 0.3671 | 0.2922 | -0.0749 | -0.0788 | -0.0712 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | sla_fail_share_gap | 10 | 0.0889 | 0.0646 | -0.0244 | -0.0282 | -0.0209 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | mean_wait_h_worst_q | 10 | 63.8076 | 47.2408 | -16.5668 | -17.1816 | -15.9472 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | mean_wait_h_gap | 10 | 14.1512 | 7.6336 | -6.5176 | -6.9823 | -6.0945 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | mean_wait_h_ratio | 10 | 1.2851 | 1.1928 | -0.0923 | -0.1016 | -0.0831 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | gini_nta_wait | 10 | 0.0744 | 0.058 | -0.0164 | -0.0173 | -0.0154 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | utilisation | 10 | 0.7212 | 0.72 | -0.0012 | -0.0014 | -0.001 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | fcfs-raw | pof_mean_wait | 10 | 0.0 | -0.2406 | -0.2406 | -0.2453 | -0.2358 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | true_unresolved_share | 10 | 0.6742 | 0.6629 | -0.0113 | -0.0118 | -0.0108 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7421 | -0.012 | -0.0126 | -0.0114 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | true_unresolved_share_gap | 10 | 0.3509 | 0.3427 | -0.0083 | -0.0092 | -0.0073 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | fcfs-raw | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | maxmin_lp-corrected | mean_wait_h | 10 | 57.3087 | 55.4598 | -1.8489 | -2.0974 | -1.5992 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | p90_wait_h | 10 | 153.2258 | 147.2402 | -5.9856 | -6.8788 | -5.1618 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | sla_fail_share | 10 | 0.3252 | 0.3128 | -0.0124 | -0.014 | -0.0108 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | sla_fail_share_worst_q | 10 | 0.3671 | 0.4171 | 0.05 | 0.0474 | 0.0525 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | sla_fail_share_gap | 10 | 0.0889 | 0.2078 | 0.1189 | 0.1134 | 0.1242 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | mean_wait_h_worst_q | 10 | 63.8076 | 75.2123 | 11.4047 | 11.0295 | 11.8091 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | mean_wait_h_gap | 10 | 14.1512 | 36.3133 | 22.1621 | 21.4642 | 22.9562 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | mean_wait_h_ratio | 10 | 1.2851 | 1.9336 | 0.6485 | 0.6285 | 0.6684 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | gini_nta_wait | 10 | 0.0744 | 0.1528 | 0.0784 | 0.0762 | 0.0806 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | utilisation | 10 | 0.7212 | 0.8091 | 0.0879 | 0.0869 | 0.0889 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | proactive_inspections | 10 | 0.0 | 19260.7 | 19260.7 | 19063.2 | 19465.1 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | pof_mean_wait | 10 | 0.0 | -0.0322 | -0.0322 | -0.0362 | -0.0279 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | true_unresolved_share | 10 | 0.6742 | 0.6283 | -0.0459 | -0.0463 | -0.0453 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | true_unresolved_share_worst_q | 10 | 0.7541 | 0.673 | -0.0811 | -0.082 | -0.0803 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | true_unresolved_share_gap | 10 | 0.3509 | 0.1964 | -0.1545 | -0.1565 | -0.1524 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-corrected | proactive_wasted_share | 10 | 0.0 | 0.5163 | 0.5163 | 0.5138 | 0.5187 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | mean_wait_h | 10 | 57.3087 | 51.8063 | -5.5024 | -5.8742 | -5.1633 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | p90_wait_h | 10 | 153.2258 | 134.7779 | -18.4479 | -19.5869 | -17.4155 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | sla_fail_share | 10 | 0.3252 | 0.3046 | -0.0206 | -0.0225 | -0.0189 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | sla_fail_share_worst_q | 10 | 0.3671 | 0.3303 | -0.0368 | -0.0391 | -0.0349 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | sla_fail_share_gap | 10 | 0.0889 | 0.0524 | -0.0365 | -0.0387 | -0.0339 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | mean_wait_h_worst_q | 10 | 63.8076 | 55.5348 | -8.2727 | -8.7156 | -7.8574 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | mean_wait_h_gap | 10 | 14.1512 | 7.5024 | -6.6488 | -7.1146 | -6.2477 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | mean_wait_h_ratio | 10 | 1.2851 | 1.1562 | -0.1289 | -0.1387 | -0.12 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | gini_nta_wait | 10 | 0.0744 | 0.1026 | 0.0282 | 0.0267 | 0.0294 | 0 | 10 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | utilisation | 10 | 0.7212 | 0.7205 | -0.0007 | -0.0008 | -0.0006 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | proactive_inspections | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |
| synthetic | maxmin_lp-raw | pof_mean_wait | 10 | 0.0 | -0.0959 | -0.0959 | -0.1011 | -0.0911 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | true_unresolved_share | 10 | 0.6742 | 0.6698 | -0.0044 | -0.0048 | -0.004 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | true_unresolved_share_worst_q | 10 | 0.7541 | 0.7473 | -0.0068 | -0.0072 | -0.0064 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | true_unresolved_share_gap | 10 | 0.3509 | 0.3368 | -0.0141 | -0.0152 | -0.0132 | 10 | 0 | 0.002 | 0.0215 |
| synthetic | maxmin_lp-raw | proactive_wasted_share | 10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | 0 | 1.0 | 1.0 |

## Sensitivity (means)

| dataset | metric | inspectors | cycle_hours | B. Efficiency-only LP | C. Fair LP, observed demand ε=0.1 | D. Fair LP, corrected demand ε=0.1 |
|---|---|---|---|---|---|---|
| real | mean_wait_h | 25 | 4 | 76.988 | 74.576 | 74.279 |
| real | mean_wait_h | 30 | 4 | 52.368 | 50.799 | 50.646 |
| real | mean_wait_h | 35 | 2 | 34.718 | 34.096 | 34.092 |
| real | mean_wait_h | 35 | 4 | 35.753 | 34.9 | 34.764 |
| real | mean_wait_h | 35 | 8 | 36.618 | 36.04 | 36.231 |
| real | mean_wait_h | 40 | 4 | 24.788 | 24.425 | 24.357 |
| real | mean_wait_h | 45 | 4 | 17.992 | 17.742 | 17.736 |
| real | sla_fail_share_worst_q | 25 | 4 | 0.42 | 0.423 | 0.418 |
| real | sla_fail_share_worst_q | 30 | 4 | 0.309 | 0.312 | 0.306 |
| real | sla_fail_share_worst_q | 35 | 2 | 0.191 | 0.193 | 0.184 |
| real | sla_fail_share_worst_q | 35 | 4 | 0.198 | 0.191 | 0.187 |
| real | sla_fail_share_worst_q | 35 | 8 | 0.194 | 0.193 | 0.189 |
| real | sla_fail_share_worst_q | 40 | 4 | 0.111 | 0.109 | 0.105 |
| real | sla_fail_share_worst_q | 45 | 4 | 0.061 | 0.056 | 0.056 |
| synthetic | mean_wait_h | 25 | 4 | 361.902 | 356.108 | 384.357 |
| synthetic | mean_wait_h | 30 | 4 | 147.454 | 138.947 | 149.304 |
| synthetic | mean_wait_h | 35 | 2 | 53.881 | 47.529 | 50.165 |
| synthetic | mean_wait_h | 35 | 4 | 57.309 | 51.76 | 54.698 |
| synthetic | mean_wait_h | 35 | 8 | 58.55 | 54.836 | 58.048 |
| synthetic | mean_wait_h | 40 | 4 | 28.95 | 27.467 | 28.397 |
| synthetic | mean_wait_h | 45 | 4 | 18.539 | 18.06 | 18.528 |
| synthetic | sla_fail_share_worst_q | 25 | 4 | 0.801 | 0.798 | 0.808 |
| synthetic | sla_fail_share_worst_q | 30 | 4 | 0.609 | 0.608 | 0.616 |
| synthetic | sla_fail_share_worst_q | 35 | 2 | 0.367 | 0.308 | 0.387 |
| synthetic | sla_fail_share_worst_q | 35 | 4 | 0.367 | 0.325 | 0.405 |
| synthetic | sla_fail_share_worst_q | 35 | 8 | 0.355 | 0.33 | 0.41 |
| synthetic | sla_fail_share_worst_q | 40 | 4 | 0.161 | 0.14 | 0.207 |
| synthetic | sla_fail_share_worst_q | 45 | 4 | 0.073 | 0.061 | 0.107 |
| synthetic | true_unresolved_share_worst_q | 25 | 4 | 0.907 | 0.903 | 0.868 |
| synthetic | true_unresolved_share_worst_q | 30 | 4 | 0.831 | 0.823 | 0.765 |
| synthetic | true_unresolved_share_worst_q | 35 | 2 | 0.754 | 0.744 | 0.68 |
| synthetic | true_unresolved_share_worst_q | 35 | 4 | 0.754 | 0.746 | 0.677 |
| synthetic | true_unresolved_share_worst_q | 35 | 8 | 0.754 | 0.749 | 0.672 |
| synthetic | true_unresolved_share_worst_q | 40 | 4 | 0.715 | 0.713 | 0.633 |
| synthetic | true_unresolved_share_worst_q | 45 | 4 | 0.698 | 0.697 | 0.6 |
