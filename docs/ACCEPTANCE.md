# Mandatory acceptance criteria

Each ID requires a meaningful test or objective inspection with evidence; map IDs in IMPLEMENTATION_REPORT.md. Delivery/manual checks need not be synthetic unit tests. In addition, run the 300 individually named immutable VM and dispatch cases (V001–V200, D001–D100), 16 RNG sequences, and 500+ independent generated cases. Report actual unittest count separately. No padding.

## Input validation

- A001: Reject malformed UTF-8 and malformed JSON.
- A002: Reject duplicate object keys, including nested keys.
- A003: Reject floats, NaN and infinity.
- A004: Reject integer overflow and booleans where integers are required.
- A005: Reject unexpected or absent fields.
- A006: Reject unknown identifiers and non-ASCII identifiers.
- A007: Reject input files above 2 MiB or nonregular inputs.
- A008: Reject excess depth and node count without traceback.
- A009: Reject invalid workload job counts and duplicate job IDs.
- A010: Reject invalid release/duration/due/weight bounds.
- A011: Reject duplicate workload IDs across all environments.
- A012: Reject duplicate job attributes across any split even if IDs differ.
- A013: Reject invalid environment/split counts and unequal train workload sizes.
- A014: Reject invalid population, elite, generations and phase totals.
- A015: Reject unknown phase environment or priority.
- A016: Reject invalid seed lists and duplicate seeds.
- A017: Validate normalized data defensively; no input mutation.
- A018: Canonical digest invariant to JSON object insertion order.
- A019: CLI clean stderr and exit 2 on validation failure.

## VM and dispatch

- A020: Validate genome length and all opcode arities.
- A021: Reject invalid register numbers and constants.
- A022: Reject bool operands and unknown opcodes.
- A023: Initialize eight features and zero scratch registers.
- A024: Clamp initial features and every destination write.
- A025: Implement every unary opcode and all binary opcodes.
- A026: Division by zero yields zero.
- A027: Division truncates toward zero for all sign combinations.
- A028: Read operands before writing aliased destination.
- A029: No state leaks across invocations.
- A030: Exactly one VM step per instruction.
- A031: No arbitrary code execution in VM.
- A032: Match 200 immutable VM cases V001–V200 individually.
- A033: Match 100 immutable dispatch cases D001–D100 individually.
- A034: Dispatch only released jobs; ready_count correct.
- A035: Jump over idle intervals without intentional waiting.
- A036: Run jobs nonpreemptively, exactly once.
- A037: Score ties resolved by ASCII identifier.
- A038: Weighted flow, tardiness, makespan and late count exact.
- A039: VM step count and evaluation count exact.
- A040: All five native baselines match reference, including exact WSPT fractions.
- A041: Native VM cost null, not zero.
- A042: Verify all 27 shipped workloads against baseline-goldens.
- A043: Test input immutability on dispatch and VM.

## Evolution and lineage

- A044: SHA256 stream matches all immutable RNG vectors.
- A045: Reject invalid randbelow span; account for rejection draws.
- A046: Deterministic Fisher-Yates and independent stream labels.
- A047: Initial five known genomes in fixed order.
- A048: Other genomes valid, initialization reproducible.
- A049: Exact Pareto dominance including equal vectors.
- A050: Exact multi-front ranking against naive independent oracle.
- A051: Stable total order for each priority.
- A052: Species signature exactly 11 adjacent probe comparisons.
- A053: Species digest and actual count valid.
- A054: Diversity tournament ordering prioritizes one representative per species.
- A055: Tournament sampling with replacement and deterministic tie handling.
- A056: Crossover boundaries, truncate to 24, nonempty fallback.
- A057: Replace/insert/delete/point mutations preserve validity.
- A058: Insertion/deletion length fallback obeys normative draw order.
- A059: Record requested and effective mutation types, including no-op point.
- A060: Parent genome never mutated.
- A061: Elite survival retains birth ID and genome.
- A062: Unique sequential birth IDs; all parents from previous generation.
- A063: No births after final generation.
- A064: No hidden selection based on test or validation.
- A065: Phase changes reevaluate full population before breeding.
- A066: Every generation has exactly population distinct birth IDs.
- A067: Genotype digest distinguishes content from identity.
- A068: Lineage DAG and parent/offspring records reconstructable.
- A069: Species extinction and reappearance are observed population events.
- A070: Population summaries match raw individuals.
- A071: Replay same seed produces identical canonical report.
- A072: Different seeds can change random genomes; no guarantee of distinct output.
- A073: At least 500 independent generated cases across VM/dispatch/Pareto/RNG/evolution/export.

## Experimental method

- A074: All arms have identical initial genomes for same seed.
- A075: Frozen arm retains population with no births after initialization.
- A076: Random arm replaces all individuals after first generation with parentless genomes.
- A077: Identical train candidate-genome evaluation counts across arms; actual steps separate.
- A078: Validation only phase-end; all individuals evaluated once.
- A079: Champion choice uses specified validation lexicographic order.
- A080: Held-out evaluation starts after all training and validation for experiment.
- A081: No held-out metrics in generation records.
- A082: Changing test data alone leaves training/lineage/validation unchanged.
- A083: Changing validation data alone leaves evolution/lineage/train unchanged.
- A084: Each phase champion tested on every environment; final champion is last phase.
- A085: All seeds retained; no selective dropping of losing runs.
- A086: Paired deltas and exact rational median match hand-calculated cases.
- A087: Wins/ties/losses correct for both flow and tardiness.
- A088: Native baseline comparisons use same held-out workloads.
- A089: Actual predeclared fixed and shift experiments with >=5 seeds each.
- A090: Report losses and ties honestly, no statistical significance claims.
- A091: Benchmark small and larger valid workloads; actual measured times separate.
- A092: Preflight conservative bound covers probes, validation, held-out, all arms and seeds.
- A093: Reject work cap before starting; actual steps tracked and bounded.
- A094: Report cap rejects instead of silently truncating.
- A095: Train/validation/test provenance and config hashes included.

## CLI, export and Studio

- A096: CLI evaluate returns correct result for fixture.
- A097: CLI run accepts all three arms.
- A098: CLI experiment validates seeds and emits all arms.
- A099: CLI champion resolves seed/arm/phase to exact recorded genome.
- A100: Champion extraction rejects invalid or mismatched report references.
- A101: CLI export outputs standalone trusted Python score function.
- A102: Export parity for >=100 diverse genomes/features using actual generated source.
- A103: Exported champion reproduces VM held-out dispatch schedule.
- A104: Export saturation, negative division, zero division and aliases tested.
- A105: Export rejects invalid genome before any source output.
- A106: Report JSON deterministic, exact LF and UTF-8 across OS.
- A107: Text report conveys actual outcomes and limitations.
- A108: CSV rows and column schema match per-generation records.
- A109: HTML escapes untrusted values and is standalone.
- A110: Studio validates report shape and size before embedding.
- A111: Studio seed/arm/generation selectors and actual recorded metrics.
- A112: Studio Pareto chart displays selected population and cost.
- A113: Studio species chart and phase boundaries use actual generation data.
- A114: Studio lineage, parents/offspring and genome disassembly accessible.
- A115: Studio held-out comparison clearly separated from train results.
- A116: No network or untrusted script execution; no innerHTML/eval.
- A117: Studio empty state and no-data handling, keyboard controls.
- A118: Run actual browser test if available; otherwise state limitation.
- A119: CLI help/version, malformed args, broken pipe handled cleanly.
- A120: No unintended writes or mutation of input files.

## Delivery

- A121: Immutable SHA256 verification and reference fixture regeneration pass.
- A122: All named acceptance IDs mapped to tests; all 300 fixture cases individually named.
- A123: All tests pass without mandatory skips; compileall and git diff --check pass.
- A124: README runnable quickstart, documented public API, output schema, exact limitations.
- A125: Report includes actual experiment and benchmark evidence and losses.
- A126: MIT license, changelog and implementation report complete.
- A127: Six CI jobs with actual results and SHA; no fabricated checks.
- A128: One PR/branch, remove starter ZIP, preserve spec/fixtures/reference.
- A129: Description/topics verified where authorized; auto branch cleanup or report 403.
- A130: No direct main push, self merge, tags/releases, new permissions or extra PR.
- A131: No artificial code or test inflation; document any incomplete work.
