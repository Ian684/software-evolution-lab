# Acceptance evidence matrix

Status reflects executed evidence in this corrective branch, not merely the
presence of an implementation. `Verified` means the listed evidence directly
covers the requirement; `Partial` identifies remaining coverage gaps;
`Open` requires evidence not available in the repository/session. Test
references name methods in `tests/test_lab.py` or
`tests/test_acceptance_closure.py`; fixture cases are checked in named
subtests. The original normative criteria remain unchanged.

| ID | Status | Evidence and remaining gap |
|---|---|---|
| A001 | Verified | `StrictInputBoundaryTests.test_json_rejects_all_non_integer_numbers_and_accepts_bom` and `test_cli_malformed_utf8_json_and_no_input_mutation`: malformed UTF-8/JSON rejected directly and through CLI with exit 2 and no traceback. |
| A002 | Verified | `test_strict_json_and_validation`: duplicate keys at root and nested objects rejected. |
| A003 | Verified | `StrictInputBoundaryTests.test_json_rejects_all_non_integer_numbers_and_accepts_bom`: floats, exponent notation, NaN, and both infinities rejected. |
| A004 | Verified | `test_strict_json_and_validation`, `test_workload_dataset_and_config_rejection_matrix`: integer range and boolean-as-integer rejection. |
| A005 | Verified | `StrictInputBoundaryTests.test_exact_fields_for_each_supported_input_object`: missing and unexpected fields checked across workload, job, dataset, environment, config, phase, and genome instruction shapes. |
| A006 | Verified | `test_identifier_alphabet_and_length_boundaries` checks ASCII/length rules; `test_workload_dataset_and_config_rejection_matrix` checks unknown phase environment and priority. |
| A007 | Verified | `test_file_size_regular_file_and_symlink_limits`: oversized and non-regular inputs rejected. |
| A008 | Verified | `test_strict_json_and_validation`: excess nesting and node count rejected. |
| A009 | Verified | `StrictInputBoundaryTests.test_workload_count_and_every_numeric_boundary` checks 0/1/32/33 jobs; the existing rejection matrix checks duplicate job IDs. |
| A010 | Verified | `test_workload_count_and_every_numeric_boundary` checks both accepted endpoints, both out-of-range neighbors, and bool rejection for release, duration, due, and weight. |
| A011 | Verified | `test_workload_dataset_and_config_rejection_matrix`: duplicate workload IDs across splits rejected. |
| A012 | Verified | `test_workload_dataset_and_config_rejection_matrix`: duplicate job attributes across splits rejected despite changed IDs. |
| A013 | Verified | `test_dataset_environment_split_and_duplicate_boundaries` checks environment counts 2/4 and invalid counts, split counts 0/13; existing rejection cases cover unequal training workload dimensions. |
| A014 | Verified | `test_config_numeric_and_seed_list_boundaries` exercises population, generation, elite and VM-budget endpoints, invalid neighbors, phase-count and phase-total constraints. |
| A015 | Verified | `test_workload_dataset_and_config_rejection_matrix`: unknown phase environment and priority rejected. |
| A016 | Verified | `StrictInputBoundaryTests.test_config_numeric_and_seed_list_boundaries` rejects empty, duplicate, negative, oversized, and out-of-range seed lists and accepts 0 and the maximum seed. |
| A017 | Verified | `test_all_baseline_golden_fractions_and_input_immutability`, dataset validation copy assertion, and dispatch observer verify no input mutation. |
| A018 | Verified | `test_dataset_config_and_canonical_digest`: canonical digest ignores object insertion order. |
| A019 | Verified | `StrictInputBoundaryTests.test_cli_malformed_utf8_json_and_no_input_mutation` and `EvolutionAndPresentationTests.test_cli_help_version_and_clean_validation_error` assert exit 2, empty stdout, clean stderr, and no traceback. |
| A020 | Verified | `VirtualMachineAndSchedulerBoundaryTests.test_genome_length_opcode_arity_register_and_constant_edges` checks genome lengths 1/24 and invalid 0/25, plus short/long arities for every opcode. |
| A021 | Verified | `test_genome_length_opcode_arity_register_and_constant_edges` checks registers 0/11 and invalid -1/12/bool, plus constant -1000/1000 and outside values. |
| A022 | Verified | `test_strict_json_and_validation` rejects boolean operands and unknown opcodes. |
| A023 | Verified | `VirtualMachineAndSchedulerBoundaryTests.test_features_scratch_registers_saturation_aliases_and_fresh_calls` independently reads each of eight inputs and all four zero-initialized scratch registers. |
| A024 | Verified | `test_division_aliasing_saturation_and_fresh_registers` covers clamped input and destination values. |
| A025 | Verified | `GoldenContractTests.test_200_named_vm_goldens`: all supported unary/binary opcode fixture cases match. |
| A026 | Verified | `test_division_aliasing_saturation_and_fresh_registers`: divide-by-zero result is zero. |
| A027 | Verified | `VirtualMachineAndSchedulerBoundaryTests.test_all_signed_division_combinations_and_zero` checks all four numerator/divisor sign combinations and zero denominator. |
| A028 | Verified | `test_division_aliasing_saturation_and_fresh_registers` and independent VM oracle cover aliased operands. |
| A029 | Verified | `test_division_aliasing_saturation_and_fresh_registers`: repeated calls use fresh registers. |
| A030 | Verified | VM tests and 200 named golden cases verify one step per instruction. |
| A031 | Verified | `VirtualMachineAndSchedulerBoundaryTests.test_hostile_genome_and_ascii_tie_behavior` rejects an executable-looking opcode and verifies the marker file is not created. |
| A032 | Verified | `GoldenContractTests.test_200_named_vm_goldens`: individually named V001–V200. |
| A033 | Verified | `GoldenContractTests.test_100_named_dispatch_and_five_baselines`: individually named D001–D100. |
| A034 | Verified | `test_candidate_calls_follow_observed_ready_sets_not_bounds` and named dispatch fixtures cover ready sets and counts. |
| A035 | Verified | `test_candidate_calls_follow_observed_ready_sets_not_bounds`: idle gaps and future release jumps. |
| A036 | Verified | Independent `oracle_schedule` comparison and all D001–D100 schedules verify nonpreemptive once-only execution. |
| A037 | Verified | `VirtualMachineAndSchedulerBoundaryTests.test_hostile_genome_and_ascii_tie_behavior` dispatches equal-score jobs and asserts ASCII identifier order. |
| A038 | Verified | Independent scheduler oracle checks weighted flow, tardiness, makespan and late-job metrics. |
| A039 | Verified | Actual `execute` observer compares training/validation/held-out calls and steps against run counters. |
| A040 | Verified | `test_all_baseline_golden_fractions_and_input_immutability` and 27-workload baseline fixtures include exact WSPT fractions. |
| A041 | Verified | `test_all_baseline_golden_fractions_and_input_immutability` asserts native VM steps are null. |
| A042 | Verified | `GoldenContractTests.test_27_shipped_baseline_workloads`: all five baselines across 27 workloads. |
| A043 | Verified | `test_all_baseline_golden_fractions_and_input_immutability` verifies dispatch/VM inputs are unchanged. |
| A044 | Verified | `GoldenContractTests.test_16_named_rng_sequences` checks all immutable stream vectors and counters. |
| A045 | Verified | `DeterministicEvolutionLifecycleTests.test_forced_rejection_sampling_and_stream_separation` forces a rejected SHA draw, verifies two counter advances, and checks distinct stream labels; existing test rejects span zero. |
| A046 | Verified | `test_forced_rejection_sampling_and_stream_separation` checks label separation; `EvolutionAndPresentationTests.test_randbelow_errors_and_independent_shuffle` compares Fisher–Yates against an independent implementation. |
| A047 | Verified | `DeterministicEvolutionLifecycleTests.test_initial_seed_genomes_and_seeded_random_suffix` checks all five known genomes in exact order. |
| A048 | Verified | `GeneratedIndependentVerificationTests.test_600_independent_generated_cases` checks reproducible valid random initialization/evolution cases. |
| A049 | Verified | `test_species_and_pareto_exactness` checks equal vectors and dominance. |
| A050 | Verified | `test_600_independent_generated_cases` compares 100 generated Pareto cases against an independent ranking oracle. |
| A051 | Verified | `DeterministicEvolutionLifecycleTests.test_priority_and_species_diversity_order_and_replacement_sampling` asserts all three priority orders and stable identity tie-breaking. |
| A052 | Verified | `test_species_and_pareto_exactness` checks the 11 adjacent comparisons from twelve probes. |
| A053 | Verified | `test_species_and_pareto_exactness` checks signature digest; generation records expose actual population counts. |
| A054 | Verified | `test_priority_and_species_diversity_order_and_replacement_sampling` independently checks first representatives precede remaining same-species individuals. |
| A055 | Verified | `test_priority_and_species_diversity_order_and_replacement_sampling` forces repeated tournament samples and checks deterministic tie order. |
| A056 | Verified | `DeterministicEvolutionLifecycleTests.test_crossover_prefix_suffix_boundary_matrix` checks all prefix/suffix boundaries for the controlled parent genomes, including empty fallback; existing tests cover 24-instruction truncation. |
| A057 | Verified | `DeterministicEvolutionLifecycleTests.test_each_mutation_branch_has_valid_output_and_expected_draws` forces replace, insert, delete, and point with exact draw spans and validity checks; fallback boundaries and parent immutability are covered separately. |
| A058 | Verified | `EvolutionAndPresentationTests.test_variation_fallback_and_crossover_draw_order` checks insert/delete fallbacks and exact draw spans; `DeterministicEvolutionLifecycleTests.test_crossover_empty_fallback_and_noop_point_mutation_draw_order` checks no-op point draw order. |
| A059 | Verified | `test_crossover_empty_fallback_and_noop_point_mutation_draw_order` forces a no-op point mutation and asserts requested/effective operator records. |
| A060 | Verified | `test_mutation_and_birth_records_keep_parents_unchanged` verifies parents remain unchanged. |
| A061 | Verified | `DeterministicEvolutionLifecycleTests.test_run_birth_identity_elites_parentage_and_reverse_lineage` checks an elite retains its birth ID, genome, and digest across generations. |
| A062 | Verified | `test_run_birth_identity_elites_parentage_and_reverse_lineage` checks sequential IDs, parentless initialization, and parents from the previous generation only. |
| A063 | Verified | Evolution tests assert no final-generation offspring are added. |
| A064 | Verified | `test_holdout_and_validation_changes_do_not_leak_into_training` checks test-only changes leave training/lineage unchanged. |
| A065 | Verified | `test_multiphase_revaluation_and_no_heldout_generation_metrics` checks full phase transitions and champions. |
| A066 | Verified | 100 generated evolution cases assert each generation has distinct population IDs. |
| A067 | Verified | `DeterministicEvolutionLifecycleTests.test_duplicate_genotype_identity_and_control_replacement_invariants` forces identical genomes with distinct birth IDs and equal content digests. |
| A068 | Verified | `test_run_birth_identity_elites_parentage_and_reverse_lineage` reconstructs each parent's offspring links from the birth records and checks generation ancestry. |
| A069 | Verified | `test_species_extinction_and_reappearance_from_controlled_events` forces and verifies species birth, extinction, then reappearance. |
| A070 | Verified | `test_population_summaries_independently_recomputed_and_validation_tie` independently recomputes best and median flow, tardiness, and step summaries from raw individuals. |
| A071 | Verified | `test_arms_are_deterministic_and_initial_population_matches` checks same-seed reproducibility. |
| A072 | Verified | `DeterministicEvolutionLifecycleTests.test_initial_seed_genomes_and_seeded_random_suffix` confirms the fixed five genomes stay ordered while seeded random suffix genomes differ for seeds 11 and 23. |
| A073 | Verified | 600 additional independent generated VM/dispatch/Pareto/RNG/evolution/export checks plus 200 exported-source cases exceed the minimum. |
| A074 | Verified | `test_arms_are_deterministic_and_initial_population_matches`: matched initial genomes across arms. |
| A075 | Verified | `DeterministicEvolutionLifecycleTests.test_duplicate_genotype_identity_and_control_replacement_invariants` verifies frozen populations preserve all individuals and create no post-initialization births. |
| A076 | Verified | `test_duplicate_genotype_identity_and_control_replacement_invariants` verifies random replaces every individual with sequential parentless births after generation 0. |
| A077 | Verified | Run observer checks matched genome-workload budgets while actual candidate-call counts and VM steps remain separate. |
| A078 | Verified | `EvolutionAndPresentationTests.test_instrumented_vm_accounting_across_arms_phases_and_duplicate_genomes` checks one full-population validation pass per phase; `ReportAndCommandLineClosureTests.test_independent_execution_sequence_observes_all_training_before_heldout` observes the phase calls. |
| A079 | Verified | `DeterministicEvolutionLifecycleTests.test_population_summaries_independently_recomputed_and_validation_tie` forces equal validation metrics and verifies identity tie-breaking. |
| A080 | Verified | `ReportAndCommandLineClosureTests.test_independent_execution_sequence_observes_all_training_before_heldout` wraps actual VM invocations and confirms all arms' training/validation precede any held-out evaluation. |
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
| A094 | Verified | `ReportAndCommandLineClosureTests.test_report_size_boundary_rejects_instead_of_truncating` checks exactly 16 MiB succeeds and 16 MiB + 1 byte is rejected; the Studio renderer is also tested over limit. Aggregate preflight is A092/A093 evidence, not A094 evidence. |
| A095 | Verified | Run/experiment reports include dataset/config digests and split provenance through the dataset digest. |
| A096 | Verified | `ReportAndCommandLineClosureTests.test_cli_evaluate_export_run_all_arms_and_formats` compares CLI JSON with the independent scheduler result and checks text output. |
| A097 | Verified | `test_cli_evaluate_export_run_all_arms_and_formats` runs all three arms through the CLI and verifies each report's arm identity. |
| A098 | Verified | `ReportAndCommandLineClosureTests.test_cli_experiment_champion_studio_and_invalid_report_references` checks all three arms, valid seed output, duplicate-seed rejection, and report formats through subprocesses. |
| A099 | Verified | `test_cli_experiment_champion_studio_and_invalid_report_references` extracts the exact recorded evolve/seed/phase champion genome through the CLI. |
| A100 | Verified | `test_cli_experiment_champion_studio_and_invalid_report_references` rejects a champion digest mismatch and a malformed unhashable birth ID with exit 2 and no traceback. |
| A101 | Verified | `test_cli_evaluate_export_run_all_arms_and_formats` compiles actual CLI-exported source and verifies invalid genome emits no source and exits 2. |
| A102 | Verified | `GeneratedIndependentVerificationTests.test_200_source_comparisons_use_actual_generated_code` checks 200 distinct actual generated sources. |
| A103 | Verified | `EvolutionAndPresentationTests.test_exported_champion_matches_heldout_schedule` compares exported champion scheduling with VM. |
| A104 | Verified | Existing 200 actual source comparisons plus `VirtualMachineAndSchedulerBoundaryTests.test_all_signed_division_combinations_and_zero` cover signed division, zero division, saturation, and aliased operands. |
| A105 | Verified | `ReportAndCommandLineClosureTests.test_cli_evaluate_export_run_all_arms_and_formats` checks invalid export exits 2 with empty stdout. |
| A106 | Verified | `test_csv_rows_text_limitations_html_escaping_and_studio_rejection` checks UTF-8/LF deterministic serialization against a fixed SHA-256 digest. |
| A107 | Verified | `test_csv_rows_text_limitations_html_escaping_and_studio_rejection` checks outcomes, phase champions, synthetic held-out limitation, and no significance claims in text output. |
| A108 | Verified | `test_csv_rows_text_limitations_html_escaping_and_studio_rejection` compares every CSV column and every generated field value to its generation record. |
| A109 | Verified | `test_csv_rows_text_limitations_html_escaping_and_studio_rejection` injects hostile script/HTML values and verifies static HTML and Studio escape them. |
| A110 | Verified | `test_report_size_boundary_rejects_instead_of_truncating` checks the JSON report-size boundary; `test_cli_experiment_champion_studio_and_invalid_report_references` and Studio checks reject malformed reports and oversized embedded data. |
| A111 | Verified | Playwright browser check changed arm and generation selectors and confirmed the selected generation's recorded metrics changed. |
| A112 | Verified | Playwright browser check loaded the actual report population into the Pareto canvas; its rendered canvas data URL was nonblank and cost labels were present in source. |
| A113 | Verified | Playwright browser check loaded three recorded phases (steady/burst/urgent); species-history canvas rendered nonblank with phase boundaries from generation records. |
| A114 | Verified | Playwright browser selected evolve/seed 684/generation 1/birth 9 and rendered recorded parent 4, offspring 16 and 18, behavior signature, and genome disassembly. |
| A115 | Verified | Playwright browser check confirmed held-out results render in the distinct Held-out comparison section, separate from selected-generation training metrics. |
| A116 | Verified | Playwright resource inspection found no external script/resource requests; source contains no `eval`/`innerHTML`, and hostile HTML values were escaped. |
| A117 | Verified | Playwright showed the no-generation empty state, native labeled selectors, and keyboard Tab/ArrowUp selection of a different generation; the held-out empty message was present. |
| A118 | Verified | Phase 3 Playwright loaded the standalone report, changed controls and lineage selection, verified charts and the empty state, and checked console/resource behavior; limitations are in `FINAL_VERIFICATION_REPORT.md`. |
| A119 | Partial | The strict subprocess regression still requires exit 0. Run `46914130324` reports Windows 3.10/3.13 returning 2; the supplied child stderr confirms `OSError(errno=22/EINVAL)` without `winerror`. The new regression simulates that exact error and verifies it is treated as clean only during stdout output when the Windows stdout handle is a pipe; non-pipe EINVAL and unrelated I/O errors remain exit 2. PR #5 run `46915256489` is `action_required` with zero jobs and `gh pr checks 5` reports no checks, so hosted confirmation is unavailable. |
| A120 | Verified | `StrictInputBoundaryTests.test_cli_malformed_utf8_json_and_no_input_mutation` and `test_cli_evaluate_export_run_all_arms_and_formats` hash/compare inputs and verify CLI creates no unintended files. |
| A121 | Verified | `reference/verify_immutable.py` and `reference/generate_goldens.py` pass without modifying fixtures. |
| A122 | Verified | This matrix maps every A001–A131 ID individually; `GoldenContractTests` runs all named V001–V200 and D001–D100 fixtures, and RNG tests run all 16 named vectors. |
| A123 | Verified | Full unittest discovery, compileall, immutable manifest/golden checks and `git diff --check` pass. |
| A124 | Verified | `README.md` documents the runnable quickstart and public API; `docs/REPORT_SCHEMA.md` specifies report fields, counters, formats, and limitations. |
| A125 | Verified | Corrected experiment results and machine-readable summary contain actual run, metric, paired, and resource evidence. |
| A126 | Verified | `README.md`, `LICENSE`, `CHANGELOG.md`, implementation/correction reports and results documentation are present. |
| A127 | Open | Run `46914130324` at `f8a18f4c122af817f93af97ab82c5d727185e473` completed with all four Ubuntu/macOS jobs passing and both Windows jobs failing on the broken-pipe regression. PR #5 run `46915256489` at `c5afdf1bd38ee794a498d5edbcd7040e435c7704` completed `action_required` with zero jobs, and `gh pr checks 5` reports no checks. The Actions integration's earlier permissions inspection returned HTTP 403. No six-job pass is claimed. |
| A128 | Verified | Exactly one corrective branch and PR #3 (`copilot/phase-3-final-acceptance` → `main`) were created; no other PR or prohibited branch action was performed. |
| A129 | Verified | Repository metadata is preserved from the original implementation; no metadata write is needed in this corrective phase. |
| A130 | Verified | No direct main push, merge, tag/release, permission request, or additional PR is performed. |
| A131 | Verified | Test method, fixture, generated-case, and export-comparison counts are reported separately; the remaining partial/open criteria and limitations are explicit. |

This matrix intentionally does not claim 131/131. Remaining partial/open rows
are actionable test-coverage or hosted-evidence gaps, not assertions that the
corresponding feature is absent.
