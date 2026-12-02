# Phase 2 accounting correction report

## Confirmed defects and root causes

1. **Duplicate behavioral probes.** The previous `_run_arm()` evaluated the
   twelve fixed probes to meter their cost, then `species_signature()` ran the
   same twelve VM programs again. The signature call was outside the counted
   probe path. The fix collects probe scores once and passes them to
   `_signature_from_scores()`; no result cache was added.
2. **Theoretical counts reported as observed.** The previous training counter
   added `j*(j+1)/2` for every training workload, even though the scheduler
   evaluates only currently ready candidates. The value also omitted the
   distinction between genome-workload evaluations, scheduling decisions,
   score-function calls, and their upper bound. The fix accumulates each
   observed dispatch result and reports a separately named conservative
   candidate-call bound.
3. **Incomplete preflight and runtime coverage.** The previous
   `_work_bound()` charged training workloads across all environments rather
   than the active phase, used a fixed 32-call allowance for validation/test
   workloads, and did not enforce runtime work through held-out evaluation.
   The corrected preflight uses actual phase lengths and workload job counts,
   applies `j*(j+1)/2` and 24 steps/call, and counts each phase validation
   once plus every phase champion's tests in all environments. The meter
   intercepts every production `execute()` invocation and enforces per-run
   and aggregate limits across training, probes, validation, and held-out.

## Changed files

- `software_evolution_lab/core.py`: one-pass probes; execution meter; actual
  run/experiment counters; phase-aware candidate and VM bounds; runtime
  enforcement; explicit aggregate experiment counters.
- `tests/test_lab.py`: independent execution observers, injected accounting
  faults, job-arrival/dispatch score-call cases, workload-bound and cap
  tests, aggregate-counter assertions, and 200 actual source comparisons.
- `docs/REPORT_SCHEMA.md`, `README.md`, `CHANGELOG.md`: corrected counter
  meanings and resource accounting.
- `docs/EXPERIMENT_RESULTS.md`, `docs/experiment-results.json`: fresh
  corrected reproduction, complete run/counter/phase/held-out evidence, and
  historical-versus-corrected clarification.
- `docs/BENCHMARK.md`: new local benchmark measurements.
- `docs/IMPLEMENTATION_REPORT.md`, `docs/ACCEPTANCE_MATRIX.md`: delivery
  summary and individual A001–A131 evidence/status mapping.

Immutable requirements, reference algorithms, experiment inputs, golden
expectations, and manifest were not changed.

## Independent regression tests

The test observer wraps the actual VM execution function and counts invocations
and `len(genome)` instruction steps independently of production report
counters. It checks all three arms, multiple generations, duplicate genomes,
24-instruction genomes, and phase transitions; observed training, probes,
validation, held-out, and total counters are compared with run results.
Experiment-level aggregate counters are checked as sums of run counters.

Mutation sensitivity is exercised by injecting (a) a second unmetered probe
pass, (b) omitted training meter updates, and (c) a theoretical bound in place
of actual score calls. The independent observer identifies the excess calls
or step/call mismatch in every case. Scheduler regressions cover one job,
32 simultaneous arrivals (528 actual score calls), 32 staggered arrivals (32
actual calls), idle intervals, and score-dependent dispatch orders.
Preflight tests cover one- and 32-job workloads, multiple phases, exact-limit
acceptance, one-step-below rejection, and aggregate rejection before any arm
starts. A runtime test bypasses only preflight to prove that actual held-out
execution still fails on exceeding the per-run limit.

## Before/after accounting

| Quantity | Historical report/code | Corrected observed result |
|---|---|---|
| Behavioral probe executions | Two passes per organism-generation; one explicit pass accounted | Exactly 12 per organism-generation; fixed and shift each observed 34,560 probe calls across 15 runs |
| Hidden probe instructions | Not metered; static reconstruction adds 113,988 fixed / 113,820 shift steps | Probe steps are metered once: 113,988 fixed / 113,820 shift |
| Aggregate VM steps | Reported 821,628 fixed / 1,121,829 shift while omitting the duplicate pass; inferred executed totals were 935,616 / 1,235,649 | 821,628 fixed / 1,121,829 shift, observed at the execution boundary |
| Training score calls | 27,648 per run was labeled an observed candidate-genome count; it was the theoretical upper bound | 768 genome-workload evaluations and 6,144 decisions per run; actual calls vary by run. Aggregate actual calls: 203,809 fixed and 270,784 shift, against 414,720 bound per plan |
| Eight-job candidate-call bound | 32 calls used for validation/test although the maximum is 36 | `j*(j+1)/2` gives 36 for eight jobs and 528 for 32 |
| Aggregate preflight | 31,898,880 fixed / 34,318,080 shift (historical formula) | 11,314,080 fixed / 12,376,800 shift; active-phase training, exact phase validation and all champion test work included |

The historical totals/bounds above are preserved for comparison, not
re-presented as newly observed evidence. The inferred duplicate instruction
count follows from the historical call path's repeated deterministic genome
and probe inputs.

## Corrected frozen experiment results

All 30 plan/seed/arm runs completed with unchanged fixed/shift configs and
seeds 11, 23, 47, 89, 684. Fixed took 3.088 seconds and shift 3.782 seconds
in the recorded environment. Actual steps were 821,628 and 1,121,829,
respectively; the bounds were 11,314,080 and 12,376,800. Both plans had
11,520 genome-workload evaluations and 92,160 decisions across the 15 runs.
Actual candidate-score calls were 203,809 fixed and 270,784 shift; those are
not matched across arms. Per-run outcomes, phase champions, all phase and
environment test metrics, all native baselines, paired results, exact median
fractions, and win/tie/loss counts are in
`docs/experiment-results.json`; the readable summary is
`docs/EXPERIMENT_RESULTS.md`.

The run outcomes remain mixed and synthetic. Evolution never beat WSPT in the
30 paired environment/seed results for either flow or tardiness. It often
matched frozen and beat random in burst/urgent, with losses and ties retained.
This corrected reproduction repairs the measurements; it is not an
independent confirmatory study or real-world validation.

## Browser and benchmark evidence

An actual Playwright browser opened a temporary standalone Studio report. The
arm selector changed to random, the generation selector displayed phase 1
(burst), the individual selector updated lineage/genome text, both Pareto and
species canvases painted pixels, and held-out results were present. No
JavaScript errors were observed. Two Canvas2D performance warnings were
caused by the verification script's `getImageData()` pixel readbacks; the
initial page load had no console messages. This verifies one local browser
session, not cross-browser behavior or keyboard-only accessibility.

The benchmark was rerun on Python 3.12.3/Linux 6.12.115 x86_64/glibc 2.39.
Nine-batch medians were 0.121819 ms (8-job VM), 0.019580 ms (FIFO),
0.019835 ms (SPT), 0.019770 ms (EDF), 0.033072 ms (WSPT), 0.020520 ms
(least-slack); and 2.681962 ms (32-job VM), 0.119167 ms (FIFO), 0.120703 ms
(SPT), 0.131677 ms (EDF), 0.607200 ms (WSPT), 0.157517 ms (least-slack).
Native/VM timings are not equivalent-compute comparisons.

## Exact local verification

Commands executed:

```text
python -m unittest discover -v
Ran 31 tests ... OK

python -m compileall -q software_evolution_lab tests reference
exit status 0

python reference/verify_immutable.py
All 15 listed immutable files: OK

python reference/generate_goldens.py
golden-vm.json OK 200
golden-dispatch.json OK 100
golden-rng.json OK 16

git diff --check
exit status 0
```

The six hosted CI jobs must be reported from actual GitHub job logs at the
corrective PR commit. Until those complete, no hosted cross-platform pass is
claimed. The individual acceptance matrix records remaining partial/open
criteria; this report does not claim 131/131.
