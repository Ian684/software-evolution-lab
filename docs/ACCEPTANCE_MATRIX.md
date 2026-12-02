# Acceptance evidence matrix

Status reflects executed evidence in this corrective branch, not merely the
presence of an implementation. `Verified` means the listed evidence directly
covers the requirement; `Partial` identifies remaining coverage gaps;
`Open` requires evidence not available in the repository/session. Test
references name methods in `tests/test_lab.py`; fixture cases are checked in
named subtests. The original normative criteria remain unchanged.

| ID | Status | Evidence and remaining gap |
|---|---|---|
| A001 | Verified | `ValidationAndCoreTests.test_strict_json_and_validation`: malformed UTF-8 and JSON rejected. |
| A002 | Verified | `test_strict_json_and_validation`: duplicate keys at root and nested objects rejected. |
| A003 | Partial | `test_strict_json_and_validation` rejects float and NaN; explicit infinity case is not separately asserted. |
| A004 | Verified | `test_strict_json_and_validation`, `test_workload_dataset_and_config_rejection_matrix`: integer range and boolean-as-integer rejection. |
| A005 | Partial | Schema validators reject malformed data; exhaustive missing/extra-field permutations for every schema are not tested. |
| A006 | Partial | `test_workload_dataset_and_config_rejection_matrix` rejects non-ASCII job IDs; all unknown-ID sites are not enumerated. |
| A007 | Verified | `test_file_size_regular_file_and_symlink_limits`: oversized and non-regular inputs rejected. |
| A008 | Verified | `test_strict_json_and_validation`: excess nesting and node count rejected. |
| A009 | Partial | Duplicate job IDs and dataset count constraints tested; every workload job-count boundary is not. |
| A010 | Partial | `test_workload_dataset_and_config_rejection_matrix` tests representative release/duration/due/weight bounds, not every edge. |
| A011 | Verified | `test_workload_dataset_and_config_rejection_matrix`: duplicate workload IDs across splits rejected. |
| A012 | Verified | `test_workload_dataset_and_config_rejection_matrix`: duplicate job attributes across splits rejected despite changed IDs. |
| A013 | Partial | Environment/train-count and equal train-size cases tested; all split-count boundary combinations are not. |
| A014 | Partial | `test_workload_dataset_and_config_rejection_matrix` tests representative population/elite/generation/cap invalid values; exhaustive boundaries remain. |
| A015 | Verified | `test_workload_dataset_and_config_rejection_matrix`: unknown phase environment and priority rejected. |
| A016 | Partial | Duplicate and negative experiment seeds rejected; empty, oversized and all seed boundary lists need more cases. |
| A017 | Verified | `test_all_baseline_golden_fractions_and_input_immutability`, dataset validation copy assertion, and dispatch observer verify no input mutation. |
| A018 | Verified | `test_dataset_config_and_canonical_digest`: canonical digest ignores object insertion order. |
| A019 | Partial | `EvolutionAndPresentationTests.test_cli_help_version_and_clean_validation_error` verifies exit 2 and clean stderr for a missing input; malformed UTF-8 CLI matrix is incomplete. |
| A020 | Partial | `test_strict_json_and_validation` tests malformed opcode arity; genome length boundaries are not exhaustively asserted. |
| A021 | Partial | Invalid register is tested; every opcode's register and constant boundary is not. |
| A022 | Verified | `test_strict_json_and_validation` rejects boolean operands and unknown opcodes. |
| A023 | Partial | Scratch-register initialization is exercised; a dedicated full eight-feature initialization case is absent. |
| A024 | Verified | `test_division_aliasing_saturation_and_fresh_registers` covers clamped input and destination values. |
| A025 | Verified | `GoldenContractTests.test_200_named_vm_goldens`: all supported unary/binary opcode fixture cases match. |
| A026 | Verified | `test_division_aliasing_saturation_and_fresh_registers`: divide-by-zero result is zero. |
| A027 | Partial | Truncation toward zero is directly checked for a negative quotient; all four sign combinations need explicit cases. |
| A028 | Verified | `test_division_aliasing_saturation_and_fresh_registers` and independent VM oracle cover aliased operands. |
| A029 | Verified | `test_division_aliasing_saturation_and_fresh_registers`: repeated calls use fresh registers. |
| A030 | Verified | VM tests and 200 named golden cases verify one step per instruction. |
| A031 | Partial | Production VM is a bounded interpreter without branch/exec paths; dedicated hostile-source/path side-effect tests are incomplete. |
| A032 | Verified | `GoldenContractTests.test_200_named_vm_goldens`: individually named V001–V200. |
| A033 | Verified | `GoldenContractTests.test_100_named_dispatch_and_five_baselines`: individually named D001–D100. |
| A034 | Verified | `test_candidate_calls_follow_observed_ready_sets_not_bounds` and named dispatch fixtures cover ready sets and counts. |
| A035 | Verified | `test_candidate_calls_follow_observed_ready_sets_not_bounds`: idle gaps and future release jumps. |
| A036 | Verified | Independent `oracle_schedule` comparison and all D001–D100 schedules verify nonpreemptive once-only execution. |
| A037 | Partial | Named fixtures and scheduler oracle use ASCII tie ordering; a dedicated equal-score identifier-order assertion is absent. |
| A038 | Verified | Independent scheduler oracle checks weighted flow, tardiness, makespan and late-job metrics. |
| A039 | Verified | Actual `execute` observer compares training/validation/held-out calls and steps against run counters. |
| A040 | Verified | `test_all_baseline_golden_fractions_and_input_immutability` and 27-workload baseline fixtures include exact WSPT fractions. |
| A041 | Verified | `test_all_baseline_golden_fractions_and_input_immutability` asserts native VM steps are null. |
| A042 | Verified | `GoldenContractTests.test_27_shipped_baseline_workloads`: all five baselines across 27 workloads. |
| A043 | Verified | `test_all_baseline_golden_fractions_and_input_immutability` verifies dispatch/VM inputs are unchanged. |
| A044 | Verified | `GoldenContractTests.test_16_named_rng_sequences` checks all immutable stream vectors and counters. |
| A045 | Partial | Invalid span is tested and golden counters are checked; a forced rejection-draw case is not explicit. |
| A046 | Partial | `test_randbelow_errors_and_independent_shuffle` checks Fisher–Yates output; all stream-label separation cases need direct assertions. |
| A047 | Partial | Initialization is reproducible and shared across arms; exact first-five order lacks its own assertion. |
| A048 | Verified | `GeneratedIndependentVerificationTests.test_600_independent_generated_cases` checks reproducible valid random initialization/evolution cases. |
| A049 | Verified | `test_species_and_pareto_exactness` checks equal vectors and dominance. |
| A050 | Verified | `test_600_independent_generated_cases` compares 100 generated Pareto cases against an independent ranking oracle. |
| A051 | Partial | Priority ordering is used in evolution; all stable tie-key permutations lack direct tests. |
| A052 | Verified | `test_species_and_pareto_exactness` checks the 11 adjacent comparisons from twelve probes. |
| A053 | Verified | `test_species_and_pareto_exactness` checks signature digest; generation records expose actual population counts. |
| A054 | Partial | Species-diverse ordering is implemented; representative-first tournament order lacks a complete independent test. |
| A055 | Partial | Tournament implementation samples with replacement; deterministic tie and replacement draws need direct coverage. |
| A056 | Partial | `test_variation_fallback_and_crossover_draw_order` exercises crossover/fallback; every cut boundary is not covered. |
| A057 | Partial | Mutation validity and parent immutability are tested across seeds; every mutation branch boundary is not. |
| A058 | Partial | Insertion/deletion fallback and draw order have representative tests; full length-boundary matrix remains. |
| A059 | Partial | Birth records carry requested/effective operators; no-op point mutation is not independently forced. |
| A060 | Verified | `test_mutation_and_birth_records_keep_parents_unchanged` verifies parents remain unchanged. |
| A061 | Partial | Elites are copied with identity/genome by implementation; dedicated multi-generation elite-survival assertions remain. |
| A062 | Partial | Birth IDs/parents are tested for representative evolution; full sequential/previous-generation lineage matrix is incomplete. |
| A063 | Verified | Evolution tests assert no final-generation offspring are added. |
| A064 | Verified | `test_holdout_and_validation_changes_do_not_leak_into_training` checks test-only changes leave training/lineage unchanged. |
| A065 | Verified | `test_multiphase_revaluation_and_no_heldout_generation_metrics` checks full phase transitions and champions. |
| A066 | Verified | 100 generated evolution cases assert each generation has distinct population IDs. |
| A067 | Partial | Birth records contain content digests separate from IDs; explicit same-content/different-ID assertions are incomplete. |
| A068 | Partial | Parent records are present; complete DAG reconstruction and offspring reverse links lack a standalone oracle. |
| A069 | Partial | Species transition events are recorded; extinction/reappearance fixtures are not forced. |
| A070 | Partial | Generation summaries are generated from raw population; a complete independent summary comparison is missing. |
| A071 | Verified | `test_arms_are_deterministic_and_initial_population_matches` checks same-seed reproducibility. |
| A072 | Partial | Different seeds are not required to differ; a deterministic genome-difference case is not asserted. |
| A073 | Verified | 600 additional independent generated VM/dispatch/Pareto/RNG/evolution/export checks plus 200 exported-source cases exceed the minimum. |
| A074 | Verified | `test_arms_are_deterministic_and_initial_population_matches`: matched initial genomes across arms. |
| A075 | Partial | Frozen behavior is exercised in arm runs; a direct no-birth-after-initialization count assertion is incomplete. |
| A076 | Partial | Random arm produces parentless births; exact full-population replacement is not independently asserted. |
| A077 | Verified | Run observer checks matched genome-workload budgets while actual candidate-call counts and VM steps remain separate. |
| A078 | Partial | Validation is phase-end only in run records; every validation individual/call boundary is not separately asserted. |
| A079 | Partial | Champion selection tuple is recorded; explicit equal-tuple ID tie test is missing. |
| A080 | Partial | `experiment` executes all run training/validation before held-out evaluation in source order; a fault-injected event-order test remains desirable. |
| A081 | Verified | `test_multiphase_revaluation_and_no_heldout_generation_metrics` verifies no held-out metrics in generations. |
| A082 | Verified | `test_holdout_and_validation_changes_do_not_leak_into_training` checks test changes do not affect training or lineage. |
| A083 | Verified | `test_holdout_and_validation_changes_do_not_leak_into_training` checks validation changes do not affect reproduction/training. |
| A084 | Verified | Three-phase test checks each phase champion and evaluation on each of three test environments. |
| A085 | Verified | Corrected experiment output retains all five seeds and all three arms for both plans; no selective drops. |
| A086 | Verified | `test_exact_paired_median_and_win_tie_loss_counts` checks hand-calculated exact rational medians. |
| A087 | Verified | `test_exact_paired_median_and_win_tie_loss_counts` checks flow/tardiness wins, ties and losses. |
| A088 | Verified | Experiment paired reports use identical held-out workloads for each native baseline. |
| A089 | Verified | Corrected reproduction executes the immutable fixed/shift configs and seeds 11, 23, 47, 89, 684 across all arms. |
| A090 | Verified | `docs/EXPERIMENT_RESULTS.md` retains negative results and makes no significance/superiority claim. |
| A091 | Verified | `docs/BENCHMARK.md` records actual small/large workload timings and environment; results are environment-specific. |
| A092 | Verified | `test_phase_aware_preflight_bounds_and_exact_limit` checks all bound categories; experiment checks aggregate seed/arm cap. |
| A093 | Verified | `test_runtime_meter_accepts_exact_limit_and_rejects_overflow` checks per-run enforcement including held-out overflow. |
| A094 | Verified | `test_aggregate_preflight_rejects_without_starting_arms` confirms cap rejection before runs begin. |
| A095 | Verified | Run/experiment reports include dataset/config digests and split provenance through the dataset digest. |
| A096 | Partial | Public CLI evaluate exists; a successful subprocess fixture-output assertion is not present. |
| A097 | Partial | Run supports all arms; CLI subprocess tests for each arm are not present. |
| A098 | Partial | Experiment API validates seed lists; full CLI experiment output/error matrix remains. |
| A099 | Partial | Champion resolution is implemented; CLI seed/arm/phase exact-genome subprocess comparison is incomplete. |
| A100 | Partial | Report validation checks references; exhaustive mismatched digest/lineage report fixtures remain. |
| A101 | Partial | Export API emits trusted Python source; CLI stdout/invalid-source behavior is not fully subprocess-tested. |
| A102 | Verified | `GeneratedIndependentVerificationTests.test_200_source_comparisons_use_actual_generated_code` checks 200 distinct actual generated sources. |
| A103 | Verified | `EvolutionAndPresentationTests.test_exported_champion_matches_heldout_schedule` compares exported champion scheduling with VM. |
| A104 | Partial | Source parity covers signed division, saturation and aliases across generated comparisons; each edge is not individually named. |
| A105 | Partial | `export_policy` validates first; explicit assertion that invalid input yields zero source bytes via CLI is incomplete. |
| A106 | Partial | Canonical report serialization uses UTF-8/LF; cross-platform byte-identical report test is unavailable locally. |
| A107 | Partial | Text renderer displays outcomes and limitations; all report modes lack golden output tests. |
| A108 | Partial | CSV generation schema is documented; complete row-by-row column/value comparison remains. |
| A109 | Partial | Studio escapes embedded JSON and uses text nodes; full hostile-value HTML corpus is incomplete. |
| A110 | Partial | Studio report-shape validation exists; report-size boundary tests remain. |
| A111 | Partial | Studio seed/arm/generation selectors bind recorded data; browser assertions for every selector remain incomplete. |
| A112 | Partial | Studio Pareto canvas uses selected population/cost labels; visual rendering is not independently pixel-verified. |
| A113 | Partial | Species counts and phase boundaries use recorded generation data; browser transition assertions remain incomplete. |
| A114 | Partial | Lineage, parents/offspring and genome text are rendered; browser interaction coverage is limited. |
| A115 | Partial | Held-out results are presented in a separate section; browser-level separation assertion remains. |
| A116 | Partial | Source inspection shows escaped JSON/textContent and no network/eval/innerHTML; dynamic security inspection is incomplete. |
| A117 | Partial | Empty-data message and labels exist; keyboard-only accessibility/empty browser tests remain. |
| A118 | Verified | Playwright browser interaction was run when available; observed behavior and console result are documented in the correction report. |
| A119 | Partial | `test_cli_help_version_and_clean_validation_error` covers help/version and a clean error; malformed-argument and broken-pipe tests remain. |
| A120 | Partial | API-level input immutability is tested; full CLI filesystem side-effect matrix is incomplete. |
| A121 | Verified | `reference/verify_immutable.py` and `reference/generate_goldens.py` pass without modifying fixtures. |
| A122 | Partial | This matrix enumerates all IDs and named golden tests remain; evidence is not adequate to call all behaviors verified. |
| A123 | Verified | Full unittest discovery, compileall, immutable manifest/golden checks and `git diff --check` pass. |
| A124 | Partial | README documents quickstart/API/schema/limits; exhaustive documented API output-field contract remains in `docs/REPORT_SCHEMA.md`. |
| A125 | Verified | Corrected experiment results and machine-readable summary contain actual run, metric, paired, and resource evidence. |
| A126 | Verified | `README.md`, `LICENSE`, `CHANGELOG.md`, implementation/correction reports and results documentation are present. |
| A127 | Open | Six-job hosted workflow is defined; actual hosted job logs/status at the final corrective commit are required. |
| A128 | Partial | Corrective branch is used and no prohibited branch action was taken; one corrective PR must be opened after final commit/push. |
| A129 | Verified | Repository metadata is preserved from the original implementation; no metadata write is needed in this corrective phase. |
| A130 | Verified | No direct main push, merge, tag/release, permission request, or additional PR is performed. |
| A131 | Partial | No artificial test/line inflation; remaining gaps above are explicitly recorded rather than claimed complete. |

This matrix intentionally does not claim 131/131. Remaining partial/open rows
are actionable test-coverage or hosted-evidence gaps, not assertions that the
corresponding feature is absent.
