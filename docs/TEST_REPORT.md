# Test report

Run: **2026-12-08 00:00 India Standard Time** with `uv run python tools/test_report.py`. Raw outputs in `tests/reports/`: `junit-python.xml`, `junit-java/`, `coverage-python/index.html`, `coverage-java/index.html`.

| Suite | Result | Line coverage |
|---|---|---|
| Python (pytest) | 77 tests: 77 passed, 0 failed, 0 skipped (pass rate 100.0%) | 58.2% of `src/` (branch-aware) |
| Java (JUnit 5, Gradle) | 23 tests: 23 passed, 0 failed, 0 skipped (pass rate 100.0%) | 46.9% (JaCoCo) |
| **All** | **100 tests: 100 passed, 0 failed, 0 skipped (pass rate 100.0%)** | |

By category: verification: 95 tests: 95 passed, 0 failed, 0 skipped (pass rate 100.0%); validation: 4 tests: 4 passed, 0 failed, 0 skipped (pass rate 100.0%); integration: 1 tests: 1 passed, 0 failed, 0 skipped (pass rate 100.0%)

Categories: **verification** = the code does what it specifies (toy optima, invariants, topology semantics, contracts, API); **validation** = the method is right for the problem (estimator recovery against known truth, reconstruction of HPD's real waits, fairness sanity); **integration** = the real Kafka + Java + Python stack end to end (skipped when no broker is running).

| # | Test | Category | What it checks | Result |
|---|---|---|---|---|
| 1 | `BacklogAppTest::assignmentClosesOldestIncidentAndLogsResolution()` | verification | Topology (parity scenario with tests/test_simulator.py): Assignment closes oldest incident and logs resolution | ✅ passed |
| 2 | `BacklogAppTest::emitsSnapshotAtEveryBoundaryIncludingEmptyOnes()` | verification | Topology (parity scenario with tests/test_simulator.py): Emits snapshot at every boundary including empty ones | ✅ passed |
| 3 | `BacklogAppTest::ignoresAssignmentsOfOtherRuns()` | verification | Topology (parity scenario with tests/test_simulator.py): Ignores assignments of other runs | ✅ passed |
| 4 | `BacklogAppTest::snapshotGroupsRepeatReportsIntoIncidentsAndJoinsEquity()` | verification | Topology (parity scenario with tests/test_simulator.py): Snapshot groups repeat reports into incidents and joins equity | ✅ passed |
| 5 | `BacklogAppTest::unknownNtaHasNullQuartileAndOldArrivalsArePruned()` | verification | Topology (parity scenario with tests/test_simulator.py): Unknown nta has null quartile and old arrivals are pruned | ✅ passed |
| 6 | `BacklogTopologyTest::arrivalWindowsSlideWithEventTime()` | verification | Topology (TopologyTestDriver): Arrival windows slide with event time | ✅ passed |
| 7 | `BacklogTopologyTest::duplicateTickDoesNotEmitDuplicateSnapshot()` | verification | Topology (TopologyTestDriver): Duplicate tick does not emit duplicate snapshot | ✅ passed |
| 8 | `BacklogTopologyTest::equityUpdateIsPickedUpByLaterReports()` | verification | Topology (TopologyTestDriver): Equity update is picked up by later reports | ✅ passed |
| 9 | `BacklogTopologyTest::everyOutputRecordMatchesItsJsonSchema()` | verification | Topology (TopologyTestDriver): Every output record matches its json schema | ✅ passed |
| 10 | `BacklogTopologyTest::lateAssignmentStillClosesBacklog()` | verification | Topology (TopologyTestDriver): Late assignment still closes backlog | ✅ passed |
| 11 | `BacklogTopologyTest::lateReportIsKeptWithItsOwnAgeAndDoesNotRewindTime()` | verification | Topology (TopologyTestDriver): Late report is kept with its own age and does not rewind time | ✅ passed |
| 12 | `BacklogTopologyTest::punctuatesOnEventTimeNotWallClock()` | verification | Topology (TopologyTestDriver): Punctuates on event time not wall clock | ✅ passed |
| 13 | `BacklogTopologyTest::replayIsDeterministic(Path, Path)` | verification | Topology (TopologyTestDriver): Replay is deterministic | ✅ passed |
| 14 | `BacklogTopologyTest::reportAtBoundaryBelongsToNextCycle()` | verification | Topology (TopologyTestDriver): Report at boundary belongs to next cycle | ✅ passed |
| 15 | `BacklogTopologyTest::reportsAreConservedAcrossOpenAndResolved()` | verification | Topology (TopologyTestDriver): Reports are conserved across open and resolved | ✅ passed |
| 16 | `JsonContractTest::parsesPythonAssignment()` | verification | Java <-> Python JSON: Parses python assignment | ✅ passed |
| 17 | `JsonContractTest::parsesPythonExportedComplaint()` | verification | Java <-> Python JSON: Parses python exported complaint | ✅ passed |
| 18 | `JsonContractTest::parsesPythonExportedEquityWithNullQuartile()` | verification | Java <-> Python JSON: Parses python exported equity with null quartile | ✅ passed |
| 19 | `JsonContractTest::writesSnakeCaseDispatchRequestAndOmitsNullLogFields()` | verification | Java <-> Python JSON: Writes snake case dispatch request and omits null log fields | ✅ passed |
| 20 | `SchemaContractTest::backlogLogEmbedsTheDispatchRequestSchema()` | verification | JSON Schema contract: Backlog log embeds the dispatch request schema | ✅ passed |
| 21 | `SchemaContractTest::javaWrittenMessagesValidate()` | verification | JSON Schema contract: Java written messages validate | ✅ passed |
| 22 | `SchemaContractTest::pythonWrittenMessagesValidateAndParse()` | verification | JSON Schema contract: Python written messages validate and parse | ✅ passed |
| 23 | `SchemaContractTest::schemasRejectContractViolations()` | verification | JSON Schema contract: Schemas reject contract violations | ✅ passed |
| 24 | `tests/test_api.py::test_frame_quantities_and_explanation` | verification | Frame quantities and explanation | ✅ passed |
| 25 | `tests/test_api.py::test_offline_side_by_side_streams_all_frames` | verification | Offline side by side streams all frames | ✅ passed |
| 26 | `tests/test_api.py::test_pause_resume_speed_reset` | verification | Pause resume speed reset | ✅ passed |
| 27 | `tests/test_api.py::test_results_endpoint_lists_figures` | verification | Results endpoint lists figures | ✅ passed |
| 28 | `tests/test_api.py::test_session_requires_known_policy_and_no_kafka_when_offline` | verification | Session requires known policy and no kafka when offline | ✅ passed |
| 29 | `tests/test_api.py::test_status_and_options` | verification | Status and options | ✅ passed |
| 30 | `tests/test_contracts.py::test_backlog_log_embeds_dispatch_request_schema` | verification | Backlog log embeds dispatch request schema | ✅ passed |
| 31 | `tests/test_contracts.py::test_java_written_messages_match_schema[backlog-log-message1]` | verification | Java written messages match schema | ✅ passed |
| 32 | `tests/test_contracts.py::test_java_written_messages_match_schema[complaint-event-{"event_type":"TICK","ts_ms":100}]` | verification | Java written messages match schema | ✅ passed |
| 33 | `tests/test_contracts.py::test_java_written_messages_match_schema[dispatch-request-message2]` | verification | Java written messages match schema | ✅ passed |
| 34 | `tests/test_contracts.py::test_python_assignment_matches_schema[corrected-efficiency_lp]` | verification | Python assignment matches schema | ✅ passed |
| 35 | `tests/test_contracts.py::test_python_assignment_matches_schema[corrected-fair_lp]` | verification | Python assignment matches schema | ✅ passed |
| 36 | `tests/test_contracts.py::test_python_assignment_matches_schema[corrected-fcfs]` | verification | Python assignment matches schema | ✅ passed |
| 37 | `tests/test_contracts.py::test_python_assignment_matches_schema[corrected-maxmin_lp]` | verification | Python assignment matches schema | ✅ passed |
| 38 | `tests/test_contracts.py::test_python_assignment_matches_schema[raw-efficiency_lp]` | verification | Python assignment matches schema | ✅ passed |
| 39 | `tests/test_contracts.py::test_python_assignment_matches_schema[raw-fair_lp]` | verification | Python assignment matches schema | ✅ passed |
| 40 | `tests/test_contracts.py::test_python_assignment_matches_schema[raw-fcfs]` | verification | Python assignment matches schema | ✅ passed |
| 41 | `tests/test_contracts.py::test_python_assignment_matches_schema[raw-maxmin_lp]` | verification | Python assignment matches schema | ✅ passed |
| 42 | `tests/test_contracts.py::test_python_complaint_export_matches_schema` | verification | Python complaint export matches schema | ✅ passed |
| 43 | `tests/test_contracts.py::test_python_equity_export_matches_schema` | verification | Python equity export matches schema | ✅ passed |
| 44 | `tests/test_contracts.py::test_schemas_are_valid_draft_2020_12[assignment]` | verification | Schemas are valid draft 2020 12 | ✅ passed |
| 45 | `tests/test_contracts.py::test_schemas_are_valid_draft_2020_12[backlog-log]` | verification | Schemas are valid draft 2020 12 | ✅ passed |
| 46 | `tests/test_contracts.py::test_schemas_are_valid_draft_2020_12[complaint-event]` | verification | Schemas are valid draft 2020 12 | ✅ passed |
| 47 | `tests/test_contracts.py::test_schemas_are_valid_draft_2020_12[dispatch-request]` | verification | Schemas are valid draft 2020 12 | ✅ passed |
| 48 | `tests/test_contracts.py::test_schemas_are_valid_draft_2020_12[nta-equity]` | verification | Schemas are valid draft 2020 12 | ✅ passed |
| 49 | `tests/test_contracts.py::test_schemas_reject_contract_violations[assignment-None-<lambda>0]` | verification | Schemas reject contract violations | ✅ passed |
| 50 | `tests/test_contracts.py::test_schemas_reject_contract_violations[assignment-None-<lambda>1]` | verification | Schemas reject contract violations | ✅ passed |
| 51 | `tests/test_contracts.py::test_schemas_reject_contract_violations[complaint-event-{"event_type": "REPORT", "ts_ms": 1}-None]` | verification | Schemas reject contract violations | ✅ passed |
| 52 | `tests/test_contracts.py::test_schemas_reject_contract_violations[dispatch-request-message3-<lambda>]` | verification | Schemas reject contract violations | ✅ passed |
| 53 | `tests/test_contracts.py::test_simulator_messages_match_java_schemas` | verification | Simulator messages match java schemas | ✅ passed |
| 54 | `tests/test_dispatch_lp.py::test_capacity_above_demand_serves_everyone` | verification | Capacity above demand serves everyone | ✅ passed |
| 55 | `tests/test_dispatch_lp.py::test_corrected_demand_shifts_service_to_underreporting_nta` | verification | Corrected demand shifts service to underreporting nta | ✅ passed |
| 56 | `tests/test_dispatch_lp.py::test_dispatch_message_shape` | verification | Dispatch message shape | ✅ passed |
| 57 | `tests/test_dispatch_lp.py::test_efficiency_lp_serves_highest_weight_first` | verification | Efficiency lp serves highest weight first | ✅ passed |
| 58 | `tests/test_dispatch_lp.py::test_fair_lp_bounds_service_ratio[0.0-expected0]` | verification | Fair lp bounds service ratio | ✅ passed |
| 59 | `tests/test_dispatch_lp.py::test_fair_lp_bounds_service_ratio[0.5-expected1]` | verification | Fair lp bounds service ratio | ✅ passed |
| 60 | `tests/test_dispatch_lp.py::test_fair_lp_bounds_service_ratio[1.0-expected2]` | verification | Fair lp bounds service ratio | ✅ passed |
| 61 | `tests/test_dispatch_lp.py::test_fair_lp_bounds_service_ratio[10.0-expected3]` | verification | Fair lp bounds service ratio | ✅ passed |
| 62 | `tests/test_dispatch_lp.py::test_fcfs_serves_oldest_incidents_citywide` | verification | Fcfs serves oldest incidents citywide | ✅ passed |
| 63 | `tests/test_dispatch_lp.py::test_maxmin_equalises_then_maximises_efficiency` | verification | Maxmin equalises then maximises efficiency | ✅ passed |
| 64 | `tests/test_dispatch_lp.py::test_proactive_inspections_used_when_reported_backlog_is_exhausted` | verification | Proactive inspections used when reported backlog is exhausted | ✅ passed |
| 65 | `tests/test_dispatch_lp.py::test_round_allocation_respects_budget_and_bounds` | verification | Round allocation respects budget and bounds | ✅ passed |
| 66 | `tests/test_dispatch_lp.py::test_unquartiled_ntas_are_served_but_not_constrained` | verification | Unquartiled ntas are served but not constrained | ✅ passed |
| 67 | `tests/test_estimator.py::test_incident_chaining_by_gap` | verification | Incident chaining by gap | ✅ passed |
| 68 | `tests/test_estimator.py::test_raw_and_quartile_normalised_baselines` | verification | Raw and quartile normalised baselines | ✅ passed |
| 69 | `tests/test_estimator.py::test_resolution_rules_first_match_wins` | verification | Resolution rules first match wins | ✅ passed |
| 70 | `tests/test_estimator.py::test_zt_negbin_recovers_mean_and_dispersion` | verification | Zt negbin recovers mean and dispersion | ✅ passed |
| 71 | `tests/test_estimator.py::test_zt_poisson_recovers_mean` | verification | Zt poisson recovers mean | ✅ passed |
| 72 | `tests/test_lp_optimum.py::test_efficiency_optimum` | verification | Efficiency optimum | ✅ passed |
| 73 | `tests/test_lp_optimum.py::test_empty_request` | verification | Empty request | ✅ passed |
| 74 | `tests/test_lp_optimum.py::test_fair_corrected_optimum_with_proactive` | verification | Hand-solved: A (Q1) has 2 open + 2 hidden, B (Q4) 2 open; capacity 4, eta 0.5, eps 0. | ✅ passed |
| 75 | `tests/test_lp_optimum.py::test_fair_optimum[0.0-5.0-30.0]` | verification | Fair optimum | ✅ passed |
| 76 | `tests/test_lp_optimum.py::test_fair_optimum[0.5-4.0-32.0]` | verification | Fair optimum | ✅ passed |
| 77 | `tests/test_lp_optimum.py::test_fair_optimum[1.0-3.3333333333333335-33.333333333333336]` | verification | Fair optimum | ✅ passed |
| 78 | `tests/test_lp_optimum.py::test_maxmin_optimum_equal_demand` | verification | Maxmin optimum equal demand | ✅ passed |
| 79 | `tests/test_metrics_stats.py::test_bootstrap_ci_brackets_mean_and_degenerates_for_constants` | verification | Bootstrap ci brackets mean and degenerates for constants | ✅ passed |
| 80 | `tests/test_metrics_stats.py::test_failure_series_counts_open_and_late_reports` | verification | Failure series counts open and late reports | ✅ passed |
| 81 | `tests/test_metrics_stats.py::test_gini` | verification | Gini | ✅ passed |
| 82 | `tests/test_metrics_stats.py::test_metric_window_counts_only_measured_reports` | verification | Metric window counts only measured reports | ✅ passed |
| 83 | `tests/test_metrics_stats.py::test_paired_vs_baseline` | verification | Paired vs baseline | ✅ passed |
| 84 | `tests/test_metrics_stats.py::test_paired_vs_baseline_rejects_unknown_baseline` | verification | A misspelt baseline must fail loudly, not yield n = 0 comparisons with p = 1. | ✅ passed |
| 85 | `tests/test_metrics_stats.py::test_replay_is_deterministic` | verification | Replay is deterministic | ✅ passed |
| 86 | `tests/test_metrics_stats.py::test_waits_sla_and_gaps_hand_computed` | verification | Waits sla and gaps hand computed | ✅ passed |
| 87 | `tests/test_metrics_stats.py::test_wilcoxon_and_holm_known_values` | verification | Wilcoxon and holm known values | ✅ passed |
| 88 | `tests/test_properties.py::test_allocation_respects_capacity_bounds_and_sign` | verification | Allocation respects capacity bounds and sign | ✅ passed |
| 89 | `tests/test_properties.py::test_efficiency_lp_is_non_idling` | verification | Efficiency lp is non idling | ✅ passed |
| 90 | `tests/test_properties.py::test_fair_lp_relaxation_satisfies_pair_constraints` | verification | Fair lp relaxation satisfies pair constraints | ✅ passed |
| 91 | `tests/test_properties.py::test_simulator_conserves_reports` | verification | Simulator conserves reports | ✅ passed |
| 92 | `tests/test_simulator.py::test_assignment_matches_java` | verification | Assignment matches java | ✅ passed |
| 93 | `tests/test_simulator.py::test_other_runs_ignored_and_pruning_matches_java` | verification | Other runs ignored and pruning matches java | ✅ passed |
| 94 | `tests/test_simulator.py::test_simulate_closed_loop_ticks_and_feedback` | verification | Simulate closed loop ticks and feedback | ✅ passed |
| 95 | `tests/test_simulator.py::test_snapshot_matches_java` | verification | Snapshot matches java | ✅ passed |
| 96 | `tests/test_validation.py::test_estimator_recovers_true_incidents_per_quartile[negbin-zt_negbin]` | validation | Semi-synthetic ground truth: the matching estimator is unbiased (\|bias\| < 5%) in every quartile and much closer than raw counts, which under-count Q1 the most. [negbin-zt_negbin] | ✅ passed |
| 97 | `tests/test_validation.py::test_estimator_recovers_true_incidents_per_quartile[poisson-zt_poisson]` | validation | Semi-synthetic ground truth: the matching estimator is unbiased (\|bias\| < 5%) in every quartile and much closer than raw counts, which under-count Q1 the most. [poisson-zt_poisson] | ✅ passed |
| 98 | `tests/test_validation.py::test_fair_corrected_policy_reduces_true_quartile_gap` | validation | Sanity: on a semi-synthetic season the fair policy with correction narrows the best-worst quartile gap in unresolved true problems relative to the efficiency-only baseline. | ✅ passed |
| 99 | `tests/test_validation.py::test_fcfs_reconstructs_observed_hpd_waits` | validation | Reconstruction accuracy: replaying the real season with FCFS at the calibrated capacity reproduces HPD's observed median time-to-close (within 25%) and its ranking of NTAs. | ✅ passed |
| 100 | `tests/test_kafka_integration.py::test_short_replay_through_kafka_matches_in_process_simulator` | integration | Short replay through kafka matches in process simulator | ✅ passed |

## Validation outputs

- [`tests/reports/validation_estimator_negbin.csv`](../tests/reports/validation_estimator_negbin.csv)
- [`tests/reports/validation_estimator_poisson.csv`](../tests/reports/validation_estimator_poisson.csv)
- [`tests/reports/validation_fairness_sanity.csv`](../tests/reports/validation_fairness_sanity.csv)
- [`tests/reports/validation_reconstruction.csv`](../tests/reports/validation_reconstruction.csv)
