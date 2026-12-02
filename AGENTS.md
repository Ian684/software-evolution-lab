# AGENTS.md — Software Evolution Lab v0.1.0
## Mission
Deliver the complete offline artificial-life scheduling policy laboratory. Read docs/SPEC.md (normative), docs/ACCEPTANCE.md, docs/EXPERIMENT_PLAN.md. Target 12k–18k lines is only an estimate, NOT a requirement; minimize complexity and token use. No extra frameworks or paid services. Complete 131 acceptance criteria, 300 named golden VM/dispatch cases, 16 RNG fixture sequences, >=500 independently generated cases and >=100 actual exported-source comparisons. No claims that evolution must win. Preserve reference and fixtures. Scope only the single-machine dispatch domain; do not extend to arbitrary code or hardware.
## Repository governance
Repository `software-evolution-lab`, version 0.1.0. Description: `An offline artificial-life lab for evolving executable scheduling policies, tracking lineages, and testing environmental adaptation.` Topics: `artificial-life`, `genetic-programming`, `evolutionary-computation`, `program-synthesis`, `scheduling`, `multi-objective-optimization`, `virtual-machine`, `python`, `reproducible-research`, `zero-dependencies`. MIT license copyright 2026 Ian684. Set description/topics with existing authorized metadata access and verify read-back. Enable auto deletion of merged head branches when permitted. Report exact 403 or unavailable setting; never escalate permission. Exactly ONE working branch and ONE PR (reuse existing). No self merge, no direct push main, no issue, no tag/release, no other repo/local PC/credentials/secrets. Never delete active/protected/default/unmerged branches. Owner merges. No extra PR for post-merge CI documentation. No artificial line counts, redundant tests or wasted tokens.
## Staged implementation and exit gates
1. Extract safely (no absolute/traversal/symlink entries); verify hashes and reference regeneration. If only this file exists, restore embedded files below. Do not overwrite unrelated files. No starter data changes to satisfy production.
2. Validate JSON, schemas, digests, bounded VM and RNG. Gate: 200 VM fixtures, all 16 RNG vectors, arithmetic boundary tests. Use independent reference only in tests, not production.
3. Dispatch and baselines. Gate: 100 dispatch fixtures, 27 workload baseline goldens, actual metrics, strict input rules. Add generated cases with an independent oracle.
4. Implement Pareto fronts, behavioral species, variation, deterministic RNG, reproduction, lineage. Gate: fixed seed repeat, parent/elite invariants, exact fronts and draw-order tests, no mutation of input. Use compact data structures, not premature optimizations.
5. Implement phases, arms, validation selection, sealed held-out evaluation, preflight/counters, paired analysis. Gate: matched initial populations, no leakage tests, exact costs and bounds, independently tested median and deltas. Run predeclared experiments and report all results, including losses. Do not optimize against test data.
6. Implement trusted source exporter; verify generated source with >=100 independent cases plus actual champion dispatch. Gate: no arbitrary code execution paths, export parity and safe literals.
7. CLI/report/Studio: all commands, actual data, lineage, scatter, species, controls, phase/held-out separation. Gate: stable output, no external assets, safe escaping, test browser only when available. Document limits honestly.
8. Test and benchmark: `python -m unittest discover -v`, `python -m compileall -q software_evolution_lab tests reference`, `python reference/verify_immutable.py`, `python reference/generate_goldens.py`, `git diff --check`. Fix defects in same PR. Record actual counts/timing/commit, no skipped mandatory tests or fabricated pass. Use dynamic named fixture tests rather than duplicated code. No expectation that every manual acceptance ID is a separate unittest. Document mapping and status.
9. Add README, MIT LICENSE, CHANGELOG, docs/IMPLEMENTATION_REPORT.md, docs/EXPERIMENT_RESULTS.md, compact results JSON, docs/BENCHMARK.md, .gitignore/.gitattributes (LF on immutable files). CI Ubuntu/Windows/macOS × Python 3.10/3.13, fail-fast false, checkout/setup-python, contents read, no secrets, run tests and manifest/reference checks. Smoke workload only in CI; full frozen experiment results separately. Report actual hosted CI links and per-job status at actual commit; approval-required/no logs != pass. Do not create another commit/PR merely to chase moving CI report status.
10. Closeout: remove starter ZIP/START_HERE; keep AGENTS, instructions, spec, reference, all fixtures, manifest. No temporary artifacts or large raw outputs. Final PR body: functions, actual evidence, limitations, CI and metadata results, outstanding owner steps. Do not merge. Do not stop after planning.
## Embedded files (single-file recovery)
For plain fenced sections save exact UTF-8 LF contents, including final LF. For compressed entries, concatenate the base64 lines, decode with base64.b64decode, then zlib.decompress and write bytes to the stated path. Standard library only. Verify `python reference/verify_immutable.py` before development. Large fixture data is compressed here for compactness; ZIP has ordinary uncompressed JSON contents. Never regenerate to match production.


## Embedded file: `.github/copilot-instructions.md`

````text
Read AGENTS.md in full and follow docs/SPEC.md, docs/ACCEPTANCE.md and docs/EXPERIMENT_PLAN.md. Work only in this repository. Preserve immutable inputs, implement actual features and independent verification, run tests, document observed results. One branch and PR; never self-merge, push main, create releases/tags, request extra permissions, or fabricate evidence.
````


## Embedded file: `README.md`

````text
# Software Evolution Lab — development starter
This archive is the engineering contract, not a finished product. Build a safe bounded virtual machine and evolve actual dispatch policies in changing synthetic environments, with lineage, species, matched-evaluation controls, held-out tests, standalone policy export and interactive offline Studio. Read AGENTS.md and docs/SPEC.md. Preserve the immutable reference and fixtures. Replace this starter README with working instructions and actual evidence in the single PR. No external runtime dependencies. MIT for new code.
````


## Embedded file: `START_HERE.md`

````text
# Start here
Safely extract this ZIP into the selected repository only. Read AGENTS.md, docs/SPEC.md, docs/ACCEPTANCE.md and docs/EXPERIMENT_PLAN.md. Run `python reference/verify_immutable.py` and `python reference/generate_goldens.py` to check original inputs. Implement, test, fix, document and open/update one PR. Never merge it yourself. Do not change immutable fixtures to pass tests. No additional permissions, other repos, releases, tags or local computer access. Remove redundant ZIP and this starter note after extraction. If only AGENTS.md is supplied, restore embedded files exactly; large fixture files may be reconstructed with the supplied reference only if their SHA256 matches the manifest. See AGENTS.md for details.
````


## Embedded file: `docs/ACCEPTANCE.md`

````text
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
````


## Embedded file: `docs/EXPERIMENT_PLAN.md`

````text
# Frozen experiment plan
Predeclare seeds 11, 23, 47, 89, 684. Run both examples/fixed.json and examples/shift.json using the same immutable dataset. Three arms each: evolve, random, frozen. Do not tune after looking at holdout. Run in seed order, same seeds in both regimes. Report each seed and arm, final-phase champion evaluated on all three test environments, paired deltas relative to random/frozen and native policies, median and wins/ties/losses. Show per-phase validation champions on all held-out environments, but no retroactive model selection. Report train/validation/probe/test VM steps and total. Compare candidate-genome evaluation counts; do not call it equal-compute. Include failed runs and limitations. If cap prevents this plan, report blocker rather than silently reducing seeds. Record actual results in docs/EXPERIMENT_RESULTS.md with compact machine-readable summary; avoid huge report commits. Run a smaller deterministic smoke experiment in CI; full 5-seed experiments can be run once and summarized, not necessary to repeat each CI job. Browser verification optional if installed; no downloads or fake screenshots. No claims of general scientific discovery or superiority.
````


## Embedded file: `docs/IMMUTABLE_SHA256.txt`

````text
3028146b958db5ec9bc6877902b00cf6def80416436ef49d463b2ec4565865ec  docs/ACCEPTANCE.md
8d77ed35560d000e795544e49e5e88866164c1ae87f40e4c6e05dcd3bad08564  docs/EXPERIMENT_PLAN.md
07242925e7e03890dfef6d938986400164efb89b93d835166c06a5a6a6500eb5  docs/SPEC.md
3422d59bb5eb829e425d11013b1b24a4a4ccafb9e52367ba5effebcfaa6acb81  examples/baseline-goldens.json
8d5b17c60f4546e14406e05346c4d0409746dca2221b9694d34feee2edbe9c2b  examples/dataset.json
03f922a8da258cb01dd89ce2ce781127139dafad885cf0b97f90c69d93acac9c  examples/fixed.json
698236870f1a31610d9c15f950eba0a6049073a088b014123da3150e39cb7bdc  examples/golden-dispatch.json
78bbd300e54fb74af0b29bbdabea95b8e22ca0168fdc298db30af1204d92cb1e  examples/golden-rng.json
c2c827574f5dd229b25e84cb2aa347b3088f9bf066067666ac24bdafd299afed  examples/golden-vm.json
5caafe13079c4632ac7dcdab560371bffd281d7c5d349e7a3a4e2db22c2db021  examples/probes.json
952e1e949c02489f9818bfb8bcc4389bc2494278bb31a373ca4dbe7ad05033db  examples/sample-genome.json
d91f5d669adc6d610c27a799361cbf0a1cd7e1df94ad9516312e96bf71b024aa  examples/sample-workload.json
091f3013b9725d46917ee7cfeccae981b2a7ccc65eb570111dcffc3bd8f5bf58  examples/shift.json
8adb019b23d1b56b9e7379af9495a5bcb1fb1e7d2339a0a2bc21196d69f53024  reference/generate_goldens.py
ba92914c22fc99d068ecb41631fb8296e97af79be1355e2deb42515d3dcabf92  reference/verify_immutable.py
````


## Embedded file: `docs/SPEC.md`

````text
# Software Evolution Lab v0.1.0 — normative specification

## 1. Mission and boundaries
Build a deterministic artificial-life laboratory whose organisms are executable scheduling algorithms, not vectors of arbitrary fitness values. Evolve bounded register-machine programs under changing workload distributions and resource costs. Provide a runnable policy exporter, lineage and species tracking, matched-budget controls, held-out evaluation, an offline interactive Studio and reproducible experiment evidence. The main application is nonpreemptive online single-machine dispatch; this is a real combinatorial decision problem, not a claim of general program discovery, biological realism, universally superior scheduling or human-level intelligence. No LLM, network, external packages, native compilation, arbitrary user code, shell evaluation, GPU or hardware. Python 3.10+ stdlib; vanilla HTML/CSS/JS. No line-count target. New domains, distributed agents, persistent services, reinforcement learning, arbitrary Python evolution, checkpoint/resume and native compilation are explicitly out of scope. Use actual measured results, even when evolution loses to simple baselines.

## 2. Input and reproducibility
All supplied JSON is strict UTF-8 (optional BOM), regular files, <=2 MiB each; reject duplicate keys, floats, NaN, infinity, integers outside signed 53-bit range, unpaired surrogates, unexpected/missing fields, booleans as integers, depth >32, >100000 value nodes. Reject unknown identifiers, malformed arrays, negative budgets. IDs ASCII `[A-Za-z][A-Za-z0-9_-]{0,31}`. Canonical serialization: json.dumps(sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False), SHA256 of ASCII bytes (no trailing LF). JSON reports sorted keys, UTF-8, final LF, no volatile timestamps/paths except separately labeled measured benchmark report. Use immutable or defensive copies, silent imports. Stable sorting, no hash iteration order dependence. Data validation errors clean, no traceback. Resource exhaustion is explicit error, never an apparently successful partial run.

Random stream: a separate stream for each purpose, label ASCII from implementation-defined fixed labels documented in README. For a stream seed in 0..2^63-1, label, counter starting zero, digest SHA256 ASCII `sel-v1|<seed>|<label>|<counter>`, increment counter after each draw. For randbelow(n), 1<=n<=2^63, reject digest integer >= 2^256 - (2^256 mod n); return digest mod n. Fisher-Yates shuffle from n-1 down to 1. All draws (including rejected) count. Use independently labeled streams for initialization, evolution, random control; no global random state. Reference fixtures specify raw draws for fixed labels; evolution implementation uses documented labels `init`, `evolve`, `random`. No reliance on platform-specific randomness. Seeds recorded. No wall clock as a selection or stopping criterion.

## 3. Executable genome / virtual machine
Genome is JSON list of 1..24 instructions. 12 registers r0..r11, integer values saturated to [-1000000,1000000] after each instruction. Exactly eight input features in order: wait (now-release), duration, slack (due-now-duration), weight, ready_count, now, release, due. Clamp initial values to same limits. r8..r11 initially 0. Return r0 after last instruction. Bigger score means higher priority; ties by ASCII job id ascending. Inputs are integers, no booleans; no mutable globals; fresh register file per invocation. Each instruction costs exactly one VM step; no branching or loops. Supported instructions and exact arities:
- ["const",d,k] writes k, k in [-1000,1000].
- ["mov",d,a], ["neg",d,a], ["abs",d,a] write source, negative, absolute value.
- ["add",d,a,b], ["sub",d,a,b], ["mul",d,a,b], ["min",d,a,b], ["max",d,a,b], ["div",d,a,b], ["lt",d,a,b]. Binary inputs read BEFORE write, even when destination aliases source. div uses truncation toward zero via integer sign and abs quotient; denominator zero => 0. lt => integer 1 if a<b else 0. Register indices 0..11 exact integers. No other opcodes or fields. No eval/exec/import of user supplied code, arbitrary file references, system calls, jumps, memory addresses or dynamic instructions. Return score and steps. Canonical genome digest is content identity; organism id is separate birth identity.

## 4. Dispatch model and metrics
Workload JSON exact keys `id`, `jobs`. 1..32 jobs, unique IDs, fields `id`, `release` 0..1000, `duration` 1..100, `due` 0..5000, `weight` 1..20. Release/due are absolute integer ticks; due may be before release. No knowledge of future jobs in the policy. Start now=0, unfinished set. If no ready jobs, jump to minimum release of unfinished. Evaluate each ready job once at current time, ready_count includes all ready jobs. Select maximal score, tie smallest id; execute nonpreemptively until now+duration. No intentional idling. Remove job, repeat. Return a dictionary with `schedule` containing ordered records `{id,start,end,score}` for VM (score null for native baseline), total `flow=sum(weight*(end-release))`, `tardiness=sum(weight*max(0,end-due))`, `makespan=max(end)`, `late_jobs=count(end>due)`, `vm_steps=sum(genome length per candidate evaluation)`, `decisions=job count`, `evaluations=number of candidate evaluations`. Include `genome_size` separately in aggregate, native baseline VM steps null (not zero-equivalent). Integer metrics, no overflow on validated inputs. No future information, no hidden job list, no score from held-out data during evolution.

Native baseline names are `fifo`, `spt`, `edf`, `wspt`, `least-slack`. Native baselines: FIFO smallest (release,id); SPT smallest (duration,id); EDF smallest (due,id); WSPT greatest weight/duration exact rational comparison (cross multiplication), tie id; least-slack smallest (due-now-duration,id). Baselines use identical ready set, no preemption; no claim any baseline optimal on released weighted jobs. Fixed genomes seedable: FIFO proxy [mov 0 6, neg 0 0], SPT [neg 0 1], EDF [neg 0 7], least-slack [neg 0 2], weight [mov 0 3]; FIFO proxy ties same as FIFO; no WSPT exact VM guarantee. Baseline metrics on every split and environment. Baseline CPU time not comparable to VM steps.

## 5. Environments and sealed evaluation
Dataset exact keys `schema_version`=1, `id`, `environments` (2..4). Each environment exact keys `id`, `train`, `validation`, `test`, each list 1..12 workloads, IDs globally unique. Content disjoint across splits: reject repeated canonical job-set digest (sort jobs by id; ignore workload id, also reject identical job attributes after removing job IDs, by sorted tuples release,duration,due,weight). All environments have same number of train workloads and jobs per train workload within one dataset for interpretable paired budgets; validation/test may vary. Shipped synthetic environments: steady, burst, urgent, each has distinct disjoint splits. No empirical real-world dataset claim. Support user workload import in exact dataset schema; optionally document how to convert scheduling traces manually. Do not fetch external data. Freeze dataset before experiments; train only controls reproduction; validation selects one champion per completed phase and final model, not parent ranking. Test evaluated only for predetermined champions and baselines after ALL runs in experiment complete; not used to select or mutate, choose hyperparameters, change seeds or discard failed runs. Label test results as held-out synthetic, not blind prospective if fixture authors know results. Reports contain all runs. No false novelty claims.

Experiment config exact fields `schema_version`=1, `seed` (0..9007199254740991), `population` 8..64, `generations` 2..60, `elite` 1..population-2, `max_vm_steps` 1..100000000, `phases` list of 1..4 entries `{environment, generations, priority}`. Generations positive, sum equals config.generations. Environment known. Priority one of `flow`, `tardiness`, `cost`. Allow repeated phase environment. Config `generations` is number of evaluated generations indexed 0..G-1, population fully evaluated every generation even duplicate genomes; cost accounting includes all invocations. Fixed 12 species probes (defined below). Elites are copied unchanged with same birth id (survivors, not births). Population order by birth id. Each new birth id integer sequential starting 0; genome digest may repeat. No immigration other than initialization and random control.

Workload cap: compute conservative total VM bound BEFORE run: for each generation n * sum(train workload j*(j+1)/2) *24 + n*12*24 for species probes, plus one validation pass over all n individuals for each phase end and all n final generation if not already phase end, plus held-out evaluation of selected champions on each environment, controls, baselines separately native. Use exact documented conservative formulas, include all actual VM executions (species probes, validation, test, controls), prevent double-counting phase end/final. Each generation per individual 12 probe calls regardless of duplicates. During run track actual VM steps and reject overflow; preflight may conservatively reject feasible runs, explain. Experiment multi-seed aggregate cap <=100000000 steps across arms/seeds, config cap per run; use lower default demo. No unbounded caching, no hidden extra search. Bound total birth records <= population*generations per arm; reports <=16 MiB canonical UTF-8, input size <=2MiB. Reject output over cap, no truncation. Document wall-clock measurements separately.

## 6. Population, variation and selection (normative)
Initialization: first 5 organisms use the five seed genomes in §4 in listed order. Others use random genome length 1+randbelow(8). Random instruction: choose opcode uniformly from ordered list const,mov,neg,abs,add,sub,mul,min,max,div,lt; choose d, sources uniformly 0..11 as required; const k=randbelow(41)-20. Use init stream. Parent tournament: independently sample two current individuals uniformly with replacement, winner is lower rank under generation total order. For each birth, pick first parent using tournament, draw randbelow(100); if <35 pick second parent by tournament and crossover, else copy first genome. Crossover: independently choose prefix length 0..len(A) and suffix start 0..len(B); concatenate A[:cutA]+B[cutB:], truncate to 24; if empty use A[0]. Always perform exactly one mutation operation after crossover/copy. Draw randbelow(4): 0 replace, 1 insert, 2 delete, 3 point. Replace choose instruction index uniformly, replace with random instruction. Insert choose slot 0..len, insert random instruction; at length24 fall back to replace (draw no unused slot). Delete choose index; at length1 fall back to replace. Point choose instruction index then operand position 1..arity-1 inclusive (opcode excluded); choose new register or constant from original generation distribution; may be identical. Birth records parent IDs in selection order (duplicates allowed), operator requested/effective and crossover bool. RNG order is normative; no resampling to force change. Births only after evaluating generation and before next; no birth after last. All IDs unique per arm. First generation births have no parents and operator `init`. Parent ages and survival intervals derived from occurrence records, not guessed. Record full genome for each birth and each generation's population IDs, fitness and species. Never mutate parent object.

Each genome evaluated on all active environment train workloads; objective vector (sum flow, sum tardiness, sum vm_steps, genome length), all minimized. Pareto fronts: A dominates B iff all objectives <= and at least one <. Equal objective vectors share rank. Front 0 nondominated; remove front, repeat. Exact O(P^2) acceptable. Species via fixed behavior signature: score all 12 probe vectors in examples/probes.json, concatenate comparisons of adjacent scores (11 symbols `-`, `0`, `+` for score[i] vs score[i+1]); species ID SHA256 ASCII signature (full digest), store signature too. This is a behavioral niche, not true biological species. Stable probes independent of workload/holdout. Environmental priority: flow => order by (front,flow,tardiness,steps,size,id); tardiness => (front,tardiness,flow,steps,size,id); cost => (front,steps,flow,tardiness,size,id). Keep first elite. For remaining births, diversify tournament ranking by moving first encountered representative of each species to front of total order, preserving relative order of representatives and then remaining; tournament compares that order. This is simple niche preservation, not formal speciation. Elites use original total order. After phase shift, evaluate all population on new phase train before breeding. Children created after last generation in a phase based on that phase, then evaluated in new environment. No recombination between control arms. Record species population sizes and birth/extinction/reappearance by generation, extinction means absent from current population only. Report lineage DAG (two parents possible), surviving ancestor links, no evolutionary causation from lineage alone.

## 7. Controls, champions and experiments
`evolve`: above algorithm. `random`: same initial genomes, same population and generations, each subsequent generation replace ALL with freshly generated random genomes (same 1..8 distribution, random stream `random`, parentless). `frozen`: same initial genomes forever; no new births. Identical seeds, initial population, workloads and number of train candidate-genome evaluations per arm; NOT same VM steps, report compute difference. All arms get same per-phase validation and held-out procedure; validation only at phase end (last gen included), choose champion by validation tuple matching priority (Pareto rank not used for validation; minimize lex priority tuple without front, then id), retain all validation results and selected digest. Evaluate each phase champion on test workloads of ALL environments only after training/validation completes for all arms in experiment; final champion is final phase champion, no picking best test. `experiment` accepts 1..10 distinct seeds in 0..9007199254740991, run all three arms in seed order, paired same seed results. Report raw per-seed metrics, paired evolved-minus-random/frozen and vs native baselines, median paired deltas (exact rational numerator/denominator), wins/ties/losses on test flow and tardiness, compute tradeoff; no p-values or significance claims. `fixed` demo is single-phase; `shift` is two/three phase with changes, show before/after adaptation, compare frozen. Report per-generation best/median training metrics (median rational), species count, distinct genomes, Pareto-front size, cumulative cost, no cherry-picked runs. Demonstrate at least 5 predeclared seeds and both regimes with all outcomes, include losing results. Ship results of actual runs, not hypothetical improvements. Benchmark small and larger valid cases, count workload and actual times/environment, no performance claims without measurements.

## 8. API, output and CLI
Public API documented: load_dataset, validate_dataset, load_config, validate_config, validate_genome, execute(genome,features)->(score,steps), dispatch(workload,genome), baseline(workload,name), pareto_fronts, species_signature, evolve(dataset,config,arm), experiment(dataset,config,seeds), export_policy(genome), render_studio(report), render(report,format). Use precise typed objects or dictionaries and document exact output field names. JSON report mandatory sections: schema_version, mode, dataset_digest, config_digest, config, seeds/seed, arms/arm, environments, birth records, generations, phase champions, held-out reports, baseline reports, total_vm_steps, limits; individual run reports can nest. Every generation contains index, phase, environment, evaluated individuals (id, genome digest, objective vector, Pareto rank, signature), species counts, front size, summaries, VM step totals; births include id, parents, genome, digest, born_generation, operator, crossover. No held-out metrics per-generation. JSON stable, CSV one row per generation per arm with documented columns plus optional second CSV for final comparison (do not multiplex schemas). Text concise meaningful. HTML standalone escaped report, studio interactive. DOT optional not required. Exit 0 success (even if evolved loses), 2 invalid input/resource/IO, stderr only on errors, no traceback. `--help`, `--version` 0. UTF8 LF outputs consistent on Windows; broken pipe clean. Commands:
- `python -m software_evolution_lab evaluate WORKLOAD GENOME [--format text|json]`
- `python -m software_evolution_lab run DATASET CONFIG [--arm evolve|random|frozen] [--format text|json|csv|html]`
- `python -m software_evolution_lab experiment DATASET CONFIG --seeds 1,2,3 [--format ...]`
- `python -m software_evolution_lab export GENOME` (Python source stdout)
- `python -m software_evolution_lab studio REPORT` (HTML stdout, validate report shape/size, no file references)
- `python -m software_evolution_lab champion REPORT --arm evolve --seed N [--phase INDEX]` (JSON genome stdout; run report defaults own seed/arm; phase default final)
Report paths only explicit user arguments, stdout for generated files, never overwrite inputs. Validate externally supplied reports before extracting/rendering, reject malformed refs/unknown IDs/digest mismatch. Format schema docs + examples required.

Export: standalone Python source `score(features)` with fixed trusted interpreter or straight-line code generated only from validated opcode/register/integer literals; identical saturation, truncation, tie rule documented for consumer. No arbitrary source snippets, eval/exec in production. Tests may import generated trusted source from temp directory or run isolated Python subprocess; compare >=100 diverse valid genomes/features, negative divisors, saturation, aliases; actual exported champion used on held-out workload with dispatch wrapper, match VM metrics. Source includes explanatory features, no external imports necessary. Do not claim native execution speed. Exported source not self-modifying.

## 9. Studio and quality
One standalone offline HTML with embedded JSON safely escaped (`<`, `>`, `&`, U+2028/U+2029); use textContent, no user data in HTML/JS markup, no remote scripts/fonts, no innerHTML/eval. View selection of arm/seed/generation, actual population metrics, Pareto scatter (flow vs tardiness, cost in tooltip/table), species stacked counts/time series, lineage selected individual's parents and offspring, genome disassembly, phase boundary indicators, final held-out comparisons and baseline tradeoffs. Native keyboard controls, meaningful labels, responsive layout, show absent data honestly. Use SVG/Canvas from local JS if appropriate. No animation or live server required, step/slider playback of recorded generations sufficient. Bound DOM work to selected generation, aggregate chart points. Browser testing when available; if unavailable, structural/script syntax testing and explicitly report unverified browser behavior. No screenshots unless actually captured.

## 10. Tests and integrity
Immutable reference interpreter and fixture generators are NOT production. Do not import reference in production. Compare 200 VM and 100 dispatch golden cases; generate >=500 independent additional cases covering VM arithmetic, dispatch reference, Pareto dominance, RNG, evolution invariants and export. Use independent interpreter and scheduler/naive Pareto oracle; don't call production code for expected results. Test no leakage (mutate holdout only; births/train/validation unchanged for same seed; validation-only mutation leaves reproduction unchanged), matched seeds/init, actual step counts, correct parentage, reproduction boundaries, diversity ordering, all phases, exact median, controls, determinism cross-platform, resource caps, malformed files, no runtime dependencies, export parity, safe HTML. Named tests for all acceptance IDs plus 300 named golden cases; do not inflate count with duplicate assertions; grouped subtests acceptable with exact mapping and counts. No mandatory skips. Golden regeneration must match immutable bytes, never edit to match implementation. Report generated cases and named unittest count separately. CI six OS/Python environments, no network at runtime. Use real CLI smoke runs, actual measurements and actual hosted logs. See docs/ACCEPTANCE.md.
````


## Embedded compressed file: `examples/baseline-goldens.json`

````base64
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
````


## Embedded compressed file: `examples/dataset.json`

````base64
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
ZbG9vN7FMt9cXg+fF//cDevN0xjPvs/+A8gleuc=
````


## Embedded file: `examples/fixed.json`

````text
{
  "elite": 3,
  "generations": 12,
  "max_vm_steps": 5000000,
  "phases": [
    {
      "environment": "steady",
      "generations": 12,
      "priority": "flow"
    }
  ],
  "population": 16,
  "schema_version": 1,
  "seed": 684
}
````


## Embedded compressed file: `examples/golden-dispatch.json`

````base64
eNrtvduOJUeOJfpeX1HQcwkwGu3m83z+4TwMBoMsSd2j6ZTUKF2ygIP595PqUSncI0h3LjO6+96R9tBAdqoi3cMudJJrca3//pe/
/vX/+/x/f/3rV3//8PN3H7//8bufv/pvf/zV57/87tt/W/2/n//i2++++f7n73/68ff/Ff3t5e+/++3Dx18//CL8l3/7+NOnz38V
w+rvPn745bv/+b9/+vvv/9v13//w4T+++/k/P/z4+z8RV3//8zf/67tvf/343ee//+9//u1fV+/1f9/hx29f/eB//fX3v//tV/87
hK9e/Yefv/npH7//kz/++vHj6//0y4d//PL5P7XVX/+fP//8P1av9vl/+O3vq/b6V/nth//58y/f/efPf/z7f/yH//Ov/8VX//b9
v/00l/aUpf343Yeff/n6548fvvmPucKnrPDP//nLXNlTVvbTXFrnpf3LaoG/+u6f//ndN7989+36GycusLa8bxdXXlp5YeVlXS+q
uKTKgv65nGH7t29W8l/r+Ocqymu4XkHaLNu/f/fjTz+sX/rl5b/68O23q7davffqSC7/eoG/rF7jj9/q/wmB/vgHvvr00z/+4+NP
Hzbb83//V//vy//q89/9sdrKEn776++vSu1v27/8x3/t5uf/kixr+4/vfv+M/P4Pbf+dT999/+//6/flzW+X9y//+v/+a92686qo
3vL49pbngt3y2H3Ls+Mtr+tb/rejR0ctwFDHoynflNPNbX3SbTXlk3N3n3R3dxOuuatPuquf5ra+o22Fcvio5PDxdQ7/srHHOXzs
yOEzksMnFpP4l21cbaLwsCgXDKQ8LIkPozxSMiRzyfDDT7+t3mu1//X1U9c/9OGfqx9are2yKjnCfqERTYVGxAqNVzu3KjQaVmhU
udBIh0fgj/dI2ntUy9l4eQ9K8ovwaRUPq/E4vY3HKYPxODxCPP7zaNoCMtXTAvLxxyAoz449z643lVvzTM0zdVKtN4/WPFrOheY8
UvNIeVe580zNM3VOic1KiZ1el9gvp8pQYoeTS2wZJlsdof0SmypSYvNhhb1fzwfxYVF+WJQfVocQwNgJAa5wvyKV5n87aggUATgU
fujnX/+++qFVrb1a+rLfD2BTP4CxfgAHrQ7PWD+AwmEdvtsQoEV7kQg2BOIhBLrfmSDtRdhyylcvkuUXodM6E03vFAuUi1K1XnGR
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
rp/exNzVx9nVT3Nb39G2nqMi8rKxxyoiEad6UkQqeMWe0dotcPCdpCEJEbuCyLaObqIKx66Mx0elmJXc9uSitJqK0grqYaC+YHpZ
OijmWLBikB6HWwUF5qgFZpIDM/XqO5Gnbj/WISfXASrQiCLeU/vMfX2gffUvfub2PtD2+qXJc1sfaFs/zX19T/t6Tv0T5fqHpPqH
cBVFJeuFahLrlBYlh1rL6k9AcVBDcYurRdhxXLU5bzab9I+K/uIaownm55NiKG7WRFz/FBlVFV8huGT7qa2EpIykHpifN1Pp2MAB
suAFaA6an3PFBpXU0vEYvXOuHElnlb39prWLOnrRc4qa2k3A1Vzas8GjucJnAThzZU8DUebSngxkkMbpfJ3It1NxjBgccus2gi1k
c2a9w7Frycx0azJXzpxYrtPRtcp4zwsQ2XLyD5/3XGQnLvv57GLKZxcsn9URCDSfbVfnkUmNaultVCtaWItKWOvtjRTPGS6sNcKO
AbX4dGW65mDZZw6Wh/1dD78jpbql7vM0z9P8TKfZVC3NQz0P9TMd6t0qah7meZif6TB/mqd5nuZnP81QGyYpbZj0ug1T5D5MFPsw
OJ5axuFUq8ImMdLykcdqyxh0q8zwZrm9xGMjvJAmKlkHXV9O4gYnjuZu1hYmrSLkms09oTXIuJihVQlSFjtJMVg6STE4TXqCypqn
DXqCuGgco/Ymfb4Sm/McFNYkdV8aOOZZDhUtnRt8RYctIiKNpSQp3B6B/uSkK98jck7Y5Mm2wzuapkQf+ZE0DBb1u1OMy48cP7s5
ZqVMJyoJ7Xc3savMYZlX+dSrvJzGojy+ytkzjCw+CntdVzn7XOV0vsLeCbqV8+M8P87z4/wkH+fdTiB4kythUwbzJj/RTWbPbmDz
+TZ3aUrz83ybU3Jr6qMf5XmV51W+8qOcbrzKl3yUizOiUTRi6RtIg1886I4xjZdFunRGzOyHViGxULn3bxbkgMzXaNCjLCCSq/LD
ohUb4jpOB2brnnFDHMqUh1XrXF+T2cfFDNhsBuuC+McCCHWuYZ62B9l8+/1v8lwb2yCfLVDEgh6qDPmQCfIhkDzcnDAfHjRTQ/Vc
CHTtMg/lJSdxz0FJzZgwdzlGdWXMKqMY+JTQ9zAvCGFoXAYFf+5guTdJgp+x6R2OvRm9p/sQZgAUo2dWDT7b0x4mYhk9e4rObe1h
LhxRhc4zNRQI6j3PnoBI8sFiem7S4nOar4BiPB3SwdO8XvKzie4zSs8o/YhRupMcLAXpJVx0nG8M0p402eVpLpJ6mGn4Il04/g6m
HA1sis+UAznNrnxzp5QjDruWHp5mDhdx3dvrxvAqhzY0hiPcGF7Gm4xW8yNakB60TEBfrG1hrAed5L6w9WmMNaEVXydz+3SRuqds
p7tvu5irlUpGYehtGzPbNMHeNF1Xp+lrqq1DR61Z1RdiNDVQIyhE3bA+XTjJDIgzaAZE4IuY+3RgwzCCUwQ8PEUANlDb41gSsWCY
ULBcp3uuz1W280afdNAwwYIHD+tyz3197H0d1OWe2/vY29up3zy39bG39dPc1/e0ry663PzGl6jYdbk75sg9tLLPsUxexnyJXnZs
vV929o7qs7vYVK23Px9F+k/erwfZVA8yVg+qM8OLywy1eXY5eJWD+XHKH4kADQIXaxbJjVqn2JRK9ORex3ATbWDu67Pu6wm2RHN7
H2d7He1r5rY+zrZ+mvv6nvb1JFuiAMiZ0z1y5lZxqwjNtyiTGWFEOx2wJdribyzWL9EKh20seVbQ2J4G+k+/yRLm2ay8XsX6q5ox
w2gzYNpa2CoOShTM/0KT/4WDYjGZisUEgocLpnQVUGUnK2inj4GA0xevcO0LysWdgVmWiJsaHZnlT1nKvZ284Di1CnbyXA3Gw33a
MDH4sIPSBdownuKjjBFWU3ZkZDFDmUsOVyhMkcTyY2yw4Blvsjp1Hy64yZ75MDh2Hz3VHCL27OSqMNV8bnJP9EygikWoFypMSd/m
Uua3eX6b/b/NyZOx7PVt7uKIp/O+zb2qNNKneQN/z0+z+0Umz88j+mlmz2GW5pNk0/mqNLcm2XyFvtS8yfMmz5t8/032kZeit1NE
gLzUyxrZqU5hXD7ISnVSRGEUXEGZ7Amn4Ap5UMuqQfJSivWI9WkpQENLLD+tWZ+WkYGsV4MkQlV7wFALoiVIjJ0cNRb/uA88bIxm
lSGrfdwhm3CHDOIOFWv3q7jDIOyQvEhqZVB9KmOzQhG10LUOLenTZBRB2ac8tiQRFAbTdZ9ocG8itje535XmQc1PtO5XcJ5aT+cr
ufJ9GgzZU0SWfbrZ8QJcytWPr/l00rswMcyZLqabnE/mPT73HruiUuxTtObzUSmunneJfe5xT/xiTBCJl7ttT6pyndO8zs/9Wfbt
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
````


## Embedded file: `examples/golden-rng.json`

````text
[
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 1
      },
      {
        "counter": 3,
        "n": 3,
        "value": 1
      },
      {
        "counter": 4,
        "n": 11,
        "value": 7
      },
      {
        "counter": 5,
        "n": 41,
        "value": 20
      },
      {
        "counter": 6,
        "n": 100,
        "value": 22
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 5486590524630300860
      }
    ],
    "label": "init",
    "seed": 0
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 1
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 9
      },
      {
        "counter": 5,
        "n": 41,
        "value": 1
      },
      {
        "counter": 6,
        "n": 100,
        "value": 53
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 6412824555201127190
      }
    ],
    "label": "evolve",
    "seed": 0
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 1
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 3
      },
      {
        "counter": 5,
        "n": 41,
        "value": 36
      },
      {
        "counter": 6,
        "n": 100,
        "value": 70
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 6942238936344808653
      }
    ],
    "label": "random",
    "seed": 0
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 1
      },
      {
        "counter": 3,
        "n": 3,
        "value": 1
      },
      {
        "counter": 4,
        "n": 11,
        "value": 1
      },
      {
        "counter": 5,
        "n": 41,
        "value": 16
      },
      {
        "counter": 6,
        "n": 100,
        "value": 66
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 3721326633169032338
      }
    ],
    "label": "fixture",
    "seed": 0
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 1
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 5
      },
      {
        "counter": 5,
        "n": 41,
        "value": 39
      },
      {
        "counter": 6,
        "n": 100,
        "value": 79
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 8613759022365961129
      }
    ],
    "label": "init",
    "seed": 1
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 3
      },
      {
        "counter": 5,
        "n": 41,
        "value": 12
      },
      {
        "counter": 6,
        "n": 100,
        "value": 26
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 1907960384944887047
      }
    ],
    "label": "evolve",
    "seed": 1
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 2
      },
      {
        "counter": 5,
        "n": 41,
        "value": 20
      },
      {
        "counter": 6,
        "n": 100,
        "value": 81
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 7141181606663356786
      }
    ],
    "label": "random",
    "seed": 1
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 3
      },
      {
        "counter": 5,
        "n": 41,
        "value": 13
      },
      {
        "counter": 6,
        "n": 100,
        "value": 36
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 2769416672563368480
      }
    ],
    "label": "fixture",
    "seed": 1
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 1
      },
      {
        "counter": 4,
        "n": 11,
        "value": 0
      },
      {
        "counter": 5,
        "n": 41,
        "value": 31
      },
      {
        "counter": 6,
        "n": 100,
        "value": 27
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 2082774840947865348
      }
    ],
    "label": "init",
    "seed": 684
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 1
      },
      {
        "counter": 3,
        "n": 3,
        "value": 1
      },
      {
        "counter": 4,
        "n": 11,
        "value": 7
      },
      {
        "counter": 5,
        "n": 41,
        "value": 30
      },
      {
        "counter": 6,
        "n": 100,
        "value": 23
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 8377918148092935902
      }
    ],
    "label": "evolve",
    "seed": 684
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 0
      },
      {
        "counter": 4,
        "n": 11,
        "value": 3
      },
      {
        "counter": 5,
        "n": 41,
        "value": 19
      },
      {
        "counter": 6,
        "n": 100,
        "value": 88
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 399583922394056179
      }
    ],
    "label": "random",
    "seed": 684
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 9
      },
      {
        "counter": 5,
        "n": 41,
        "value": 28
      },
      {
        "counter": 6,
        "n": 100,
        "value": 83
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 5897424417690823835
      }
    ],
    "label": "fixture",
    "seed": 684
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 1
      },
      {
        "counter": 3,
        "n": 3,
        "value": 1
      },
      {
        "counter": 4,
        "n": 11,
        "value": 2
      },
      {
        "counter": 5,
        "n": 41,
        "value": 4
      },
      {
        "counter": 6,
        "n": 100,
        "value": 88
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 3879658587472463307
      }
    ],
    "label": "init",
    "seed": 9007199254740991
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 9
      },
      {
        "counter": 5,
        "n": 41,
        "value": 24
      },
      {
        "counter": 6,
        "n": 100,
        "value": 40
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 30477782795436449
      }
    ],
    "label": "evolve",
    "seed": 9007199254740991
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 0
      },
      {
        "counter": 4,
        "n": 11,
        "value": 0
      },
      {
        "counter": 5,
        "n": 41,
        "value": 17
      },
      {
        "counter": 6,
        "n": 100,
        "value": 70
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 4552171001695240056
      }
    ],
    "label": "random",
    "seed": 9007199254740991
  },
  {
    "draws": [
      {
        "counter": 1,
        "n": 1,
        "value": 0
      },
      {
        "counter": 2,
        "n": 2,
        "value": 0
      },
      {
        "counter": 3,
        "n": 3,
        "value": 2
      },
      {
        "counter": 4,
        "n": 11,
        "value": 4
      },
      {
        "counter": 5,
        "n": 41,
        "value": 36
      },
      {
        "counter": 6,
        "n": 100,
        "value": 1
      },
      {
        "counter": 7,
        "n": 9223372036854775808,
        "value": 886678103017726647
      }
    ],
    "label": "fixture",
    "seed": 9007199254740991
  }
]
````


## Embedded compressed file: `examples/golden-vm.json`

````base64
eNq1fduOJclx5Pt8xWCeJ4HwuMd+yL4IepBErkBgyFmII2GBxf779lDsE56V4ZnmFkkBhKp76nTVORkXd3O7/NMPP/74f7/978cf
f/pff/yX3/7zP/7415/+x4//9Le/+fHHQ8Lf/u/nv//5v/8o3/84xjD+y+cVx+1/+NvX//zff/XTv//xL7/++Y/qp3///9/+2y+/
/fTz509jflnnl/3vX/3zz9eX//lf/o96fZtfisyv880/cPr5+vVB/fXN6//lX//60/qnprtX/eEP6lV5fhl3f6qEu0/rP3/RL1t+
2nev/8sf/339a2f4verPVX1Z4Ddb/oG/6h/+9F/qRWn5+oIupr78pMfNy//t17/8Vf8L6vNJ6fNmT1vrT3/4tq1++p/f9uHfX/fT
X//t1//4fa99e8X3v/ntj//7970vv7/1//fzw7kwPkvwiFHt6c97ONL82/b5uvT5t/GznEQKfBKc10lYfvh3e+qv//mv69fD2+O8
0Cr20P7863+tH3pglnSGz7q+/E3vt/+f/rL+hAr6D5x+g9MRCb6F0wG03iGROu4D+LROH8FYfhodXmRiLDL4HYzlm+mOM0KfbAH/
6CXsHW51+XJ8nwh49p+P8QburtNJktYbRYhzPKL75PReV5XE+hCPXw/xr0d4FOgInyd0/Tydo3z+Vupn3cXPV0dXp/2Y1dx44QQP
2O7+srnC8oPHKwX02D//2LzcnfjFYxxKAv8DyX3zmadiYN5ANt6AwDtufbPgv0F1fwLnYyIsjon1hktfN1yOl6oJ2HJq51y/klNj
tGiXuMbpvNYjttLM59TAB31easG/1s+/9mqBrp9U/vqk5MtzAorbUVTl2ubXadarLatD8PPtTRW/6t8YkXxaaHP65c4EL1qzSOtY
iXG6/cSocSr6DyT3eWou0g6vlvK0Wurzamlqi6bPspA4N/bpxlQLJ85eaHyW1tHaNiiCghJfaj1Z73PmPK7YTX5+hHG5hjNRayYQ
FTpV+esCsDFVZ8eLD6rmCQ+bbb3a62W1hyT9y4ofzyt+dXmdQb7j8ufLLaegw+/fza375ofVzviNWNcT3uLmZSVTqK0nTIvsh0HM
1+NtSHtqQyrUhXw2W1Uros8mZK6d2W4o3HmiSD3BK+i880/rhqpw/EeXWZd1HCOV+zuPOzADg8vs1t/4J53WJQN8yvvbHvNJJbgk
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
qCp7
````


## Embedded file: `examples/probes.json`

````text
[
  [
    0,
    1,
    20,
    1,
    1,
    0,
    0,
    21
  ],
  [
    0,
    12,
    -5,
    8,
    8,
    0,
    0,
    7
  ],
  [
    7,
    2,
    3,
    4,
    3,
    7,
    0,
    12
  ],
  [
    30,
    1,
    -20,
    2,
    8,
    32,
    2,
    13
  ],
  [
    0,
    5,
    4,
    20,
    1,
    10,
    10,
    19
  ],
  [
    10,
    9,
    -1,
    1,
    6,
    10,
    0,
    18
  ],
  [
    4,
    4,
    0,
    5,
    4,
    8,
    4,
    12
  ],
  [
    2,
    10,
    10,
    3,
    2,
    7,
    5,
    27
  ],
  [
    50,
    2,
    -25,
    10,
    10,
    60,
    10,
    37
  ],
  [
    1,
    1,
    1,
    1,
    1,
    2,
    1,
    4
  ],
  [
    0,
    100,
    300,
    20,
    16,
    100,
    100,
    500
  ],
  [
    100,
    3,
    -100,
    7,
    12,
    120,
    20,
    23
  ]
]
````


## Embedded file: `examples/sample-genome.json`

````text
[
  [
    "neg",
    0,
    2
  ],
  [
    "mul",
    0,
    0,
    3
  ]
]
````


## Embedded file: `examples/sample-workload.json`

````text
{
  "id": "steady-train-1",
  "jobs": [
    {
      "due": 25,
      "duration": 10,
      "id": "j00",
      "release": 0,
      "weight": 5
    },
    {
      "due": 40,
      "duration": 3,
      "id": "j01",
      "release": 5,
      "weight": 4
    },
    {
      "due": 37,
      "duration": 1,
      "id": "j02",
      "release": 6,
      "weight": 5
    },
    {
      "due": 47,
      "duration": 1,
      "id": "j03",
      "release": 11,
      "weight": 6
    },
    {
      "due": 47,
      "duration": 3,
      "id": "j04",
      "release": 12,
      "weight": 2
    },
    {
      "due": 50,
      "duration": 11,
      "id": "j05",
      "release": 15,
      "weight": 6
    },
    {
      "due": 61,
      "duration": 11,
      "id": "j06",
      "release": 20,
      "weight": 6
    },
    {
      "due": 62,
      "duration": 4,
      "id": "j07",
      "release": 22,
      "weight": 8
    }
  ]
}
````


## Embedded file: `examples/shift.json`

````text
{
  "elite": 3,
  "generations": 12,
  "max_vm_steps": 5000000,
  "phases": [
    {
      "environment": "steady",
      "generations": 4,
      "priority": "flow"
    },
    {
      "environment": "burst",
      "generations": 4,
      "priority": "cost"
    },
    {
      "environment": "urgent",
      "generations": 4,
      "priority": "tardiness"
    }
  ],
  "population": 16,
  "schema_version": 1,
  "seed": 684
}
````


## Embedded file: `reference/generate_goldens.py`

````text
"""Immutable reference for VM/dispatch/seed stream. Not a production implementation."""
import hashlib
import json
import random
from pathlib import Path
from fractions import Fraction
ROOT = Path(__file__).resolve().parents[1]
OPS = ('const','mov','neg','abs','add','sub','mul','min','max','div','lt')

def vm(genome, features):
    clamp = lambda x: min(1000000,max(-1000000,x))
    r = [clamp(x) for x in features]+[0]*4
    for op,d,*args in genome:
        if op == 'const': value = args[0]
        else:
            a = r[args[0]]
            if op in ('mov','neg','abs'):
                value = {'mov':lambda:a,'neg':lambda:-a,'abs':lambda:abs(a)}[op]()
            else:
                b = r[args[1]]
                if op == 'div': value = int(Fraction(a,b)) if b else 0
                else: value = {'add':lambda:a+b,'sub':lambda:a-b,'mul':lambda:a*b,'min':lambda:min(a,b),'max':lambda:max(a,b),'lt':lambda:int(a<b)}[op]()
        r[d] = clamp(value)
    return r[0],len(genome)

def schedule(workload, genome=None, baseline=None):
    jobs = {j['id']:j for j in workload['jobs']}
    done = []; now = 0; flow = tardy = late = evaluations = 0
    while jobs:
        available = [j for j in jobs.values() if j['release'] <= now]
        if not available:
            now = min(j['release'] for j in jobs.values()); continue
        evaluations += len(available)
        if genome is not None:
            scores = {j['id']:vm(genome,[now-j['release'],j['duration'],j['due']-now-j['duration'],j['weight'],len(available),now,j['release'],j['due']])[0] for j in available}
            j = min(available,key=lambda j:(-scores[j['id']],j['id'])); score = scores[j['id']]
        else:
            keys={'fifo':lambda j:j['release'],'spt':lambda j:j['duration'],'edf':lambda j:j['due'],'wspt':lambda j:-Fraction(j['weight'],j['duration']),'least-slack':lambda j:j['due']-now-j['duration']}
            j=min(available,key=lambda j:(keys[baseline](j),j['id']));score=None
        end=now+j['duration']; done.append({'id':j['id'],'start':now,'end':end,'score':score})
        flow+=j['weight']*(end-j['release']);tardy+=j['weight']*max(0,end-j['due']);late+=int(end>j['due']);now=end;del jobs[j['id']]
    return {'schedule':done,'flow':flow,'tardiness':tardy,'makespan':now,'late_jobs':late,'vm_steps':None if genome is None else evaluations*len(genome),'decisions':len(done),'evaluations':evaluations}

def instruction(r):
    op=r.choice(OPS);d=r.randrange(12)
    if op=='const':return [op,d,r.randint(-1000,1000)]
    return [op,d]+[r.randrange(12) for _ in range(1 if op in ('mov','neg','abs') else 2)]

def cases():
    r=random.Random(684);v=[];s=[]
    edge=[-1000001,-1000000,-1000,-1,0,1,2,999,1000000,1000001]
    for i in range(200):
        g=[instruction(r) for _ in range(1+r.randrange(23))]
        g.append([OPS[i%len(OPS)],0,*([r.randint(-1000,1000)] if OPS[i%len(OPS)]=='const' else [r.randrange(12) for _ in range(1 if OPS[i%len(OPS)] in ('mov','neg','abs') else 2)])])
        f=[r.choice(edge) if i%3==0 else r.randint(-200,200) for _ in range(8)]
        score,steps=vm(g,f);v.append({'id':f'V{i+1:03}','genome':g,'features':f,'score':score,'steps':steps})
    for i in range(100):
        w={'id':f'W{i+1:03}','jobs':[{'id':f'j{j:02}','release':r.randrange(20),'duration':r.randint(1,12),'due':r.randrange(50),'weight':r.randint(1,5)} for j in range(1+r.randrange(8))]}
        g=[instruction(r) for _ in range(1+r.randrange(8))]
        s.append({'id':f'D{i+1:03}','workload':w,'genome':g,'expected':schedule(w,g),'baselines':{b:schedule(w,baseline=b) for b in ('fifo','spt','edf','wspt','least-slack')}})
    return v,s

def rng_vectors():
    out=[]
    for seed in (0,1,684,9007199254740991):
        for label in ('init','evolve','random','fixture'):
            draws=[];counter=0
            for n in (1,2,3,11,41,100,2**63):
                while True:
                    x=int(hashlib.sha256(f'sel-v1|{seed}|{label}|{counter}'.encode('ascii')).hexdigest(),16);counter+=1
                    if x < 2**256-2**256%n:break
                draws.append({'n':n,'value':x%n,'counter':counter})
            out.append({'seed':seed,'label':label,'draws':draws})
    return out

def encode(v): return json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False)+'\n'

def main():
    v,s=cases()
    for name,value in [('golden-vm.json',v),('golden-dispatch.json',s),('golden-rng.json',rng_vectors())]:
        path=ROOT/'examples'/name
        if path.read_bytes()!=encode(value).encode('utf-8'):raise SystemExit(f'Fixture mismatch: {name}')
        print(name, 'OK',len(value))
if __name__=='__main__':main()
````


## Embedded file: `reference/verify_immutable.py`

````text
from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
for line in (root/'docs/IMMUTABLE_SHA256.txt').read_text(encoding='utf-8').splitlines():
    digest,name=line.split('  ',1)
    actual=hashlib.sha256((root/name).read_bytes()).hexdigest()
    if actual!=digest: raise SystemExit(f'MISMATCH {name}')
    print(f'{name}: OK')
````
