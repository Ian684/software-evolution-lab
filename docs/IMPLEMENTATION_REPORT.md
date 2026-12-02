# Implementation and acceptance report

## Delivered

The package implements strict bounded JSON/data validation, the 12-register
straight-line VM, online single-machine dispatch, five exact native baselines,
deterministic SHA-256 random streams, four-objective Pareto ranking, behavioral
signatures, evolution/random/frozen arms, mutation and crossover, parent/birth
records, phase-end validation selection, delayed held-out evaluation, paired
comparisons, trusted standalone source generation, CLI reporting, and a
standalone offline Studio. All supplied immutable files are preserved and
verified. The shipped acceptance evidence is 300 named VM/dispatch golden
cases, 16 RNG vectors, 27 baseline workload records, 600 independent generated
checks, and 200 actual exported-source comparisons. These counts describe the
named fixture/check sets, not unittest method count.

## Acceptance ID mapping

This mapping does not imply a criterion is complete merely because its code
path exists. `Verified` means there is a direct test or integrity check;
`partial` means implementation exists but one or more specified edge cases or
independence checks remain; `open` means external verification is unavailable.

| IDs | Evidence / status |
|---|---|
| A001–A008 | `loads_json`, `load_json`, and `_walk_json`; negative tests cover malformed UTF-8/JSON, nested duplicate keys, float/NaN, signed 53-bit overflow, bool typing, depth/node count, file size, directory and symlink inputs. The exact-schema missing/extra-field matrix remains **partial**. |
| A009–A018 | `validate_workload`, `validate_dataset`, `validate_config`, `canonical_digest`; tests cover job bounds/IDs, duplicate workload IDs and content, environment/train-size constraints, config ranges/phases/seeds, defensive copies, and canonical digest ordering. Invalid workload/split count boundary permutations remain **partial**. |
| A019 | CLI translates validation/I/O failures to exit 2 and stderr; subprocess tests verify clean missing-input failure, help, and version. Malformed-input/output-pipe matrix remains **partial**. |
| A020–A031 | `validate_genome`, `execute`; arithmetic, aliasing, saturation, fresh registers and bounded instruction interpretation are exercised. Immutable cases cover each opcode; separate adversarial arity/register/opcode and side-effect assertions remain **partial**. |
| A032 | All 200 named immutable VM records are individually checked in `test_200_named_vm_goldens`. **Verified**. |
| A033 | All 100 named immutable dispatch records are individually checked in `test_100_named_dispatch_and_five_baselines`. **Verified**. |
| A034–A043 | Scheduler and baseline fixtures, metrics, released-job decisions, input immutability and null native VM cost. Golden behavior is **verified**; explicit separate assertions for every ready/idle/tie boundary remain **partial**. |
| A044–A048 | All 16 RNG vectors, 100 independent RNG draws, Fisher–Yates oracle, deterministic initialization/arm population, and invalid span. **Verified** for these cases. |
| A049–A053 | Pareto fronts, dominance, 100 generated naive-oracle ranks, 12-probe species signatures/digest. **Verified** for these fixtures/generated checks. |
| A054–A063 | Diversity ordering, tournament, variation, elite/identity, sequential lineage births and no final-generation offspring are implemented; mutation fallback and crossover draw order have direct tests. Dedicated tests for every operator and elite survival edge remain **partial**. |
| A064–A073 | Holdout-only and validation-only modifications leave training/lineage unchanged; reports exclude holdout from generations; three-phase reevaluation and 100 generated evolution invariants pass. Full extinction/reappearance and DAG-reconstruction tests remain **partial**. |
| A074–A079 | Initial genomes match across arms, frozen/random/evolve behavior, equal candidate counts, and phase champions are recorded. Direct champion tie-break and validation timing assertions remain **partial**. |
| A080–A088 | Experiment training/validation precedes held-out work; all phase champions and native baselines are evaluated on every split/environment; paired outcomes and exact rational medians are produced. Split-leakage and hand-calculated median tests pass; explicit held-out sequencing remains **partial**. |
| A089–A095 | The predeclared five-seed fixed/shift plans were executed and actual outcomes are recorded in `EXPERIMENT_RESULTS.md`; conservative preflight and provenance hashes are present. No significance claims. |
| A096–A100 | CLI evaluate/run/experiment/champion paths are implemented, including digest/lineage checks. Full command subprocess and malformed-report matrix remains **partial**. |
| A101–A105 | `export_policy` validates before producing source and emits straight-line trusted code; 200 generated-source parity comparisons pass. Held-out champion schedule parity and complete source edge matrix remain **partial**. |
| A106–A109 | Stable JSON, text, CSV, and escaped standalone HTML renderers are implemented; deterministic LF/schema and adversarial HTML tests remain **partial**. |
| A110–A118 | Studio validates report shape/size and embeds JSON with HTML-sensitive code points escaped; DOM uses text nodes and local Canvas. No network/eval/innerHTML paths. Local Chrome selected recorded generations/phases, updated metrics and species/phase-boundary canvas, and reported zero console errors. Cross-browser and keyboard-only testing remain **partial**. |
| A119–A120 | Help/version and stdout-only output are implemented; broken-pipe/malformed-argument and filesystem-side-effect subprocess checks remain **partial**. |
| A121 | `reference/verify_immutable.py` and `reference/generate_goldens.py` both pass against supplied bytes. **Verified**. |
| A122–A123 | 300 named goldens, 16 RNG vectors, 600 generated cases and 200 exported-source comparisons are mapped in `tests/test_lab.py`; 25 unittest methods, compileall and immutable checks pass. The tests are meaningful but do not individually close every behavior in A001–A120. |
| A124–A126 | README, API/report schema, MIT license, changelog, experiment results and benchmark report supplied; limitations are explicitly disclosed. |
| A127 | The workflow defines six OS/Python jobs. Hosted job statuses at the final PR commit are **not claimed** here; report actual results only after GitHub supplies them. |
| A128 | One working branch and one PR are used; starter ZIP and `START_HERE.md` are removed in the implementation commit. All immutable specs, fixtures and reference files remain. |
| A129 | Repository description was already the requested text. Attempting to write topics/metadata returned `HTTP 403: Resource not accessible by integration`; branch deletion-on-merge was already enabled (`true`). |
| A130–A131 | No main push, merge, tag/release, permission request, extra PR, or artificial line/test padding. Remaining verification gaps above are reported rather than presented as completed. |

## Verification run

The authoritative command results and actual experiment/benchmark measurements
are recorded in `EXPERIMENT_RESULTS.md` and `BENCHMARK.md`. The reference
implementation is used only as a fixture generator/checker; production does
not import it. GitHub-hosted CI is not considered passed until actual job
statuses are visible.

## Limitations

The implementation is a compact v0.1.0 laboratory, not a fully exhaustive
131-criterion certification. In particular, extended malformed-input,
operator draw-order, split-leakage, CLI subprocess and browser-interaction test
matrices remain incomplete. The tool integration could not update repository
topics because its installation token received HTTP 403. No scientific
superiority is inferred from the experiments.
