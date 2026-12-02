# Implementation and acceptance report

## Phase 2 corrective implementation

Base implementation commit: `01c6180d883ed0f12cc645d7492a76a02ba8881f`.
This corrective change preserves the production architecture and all
immutable specs, reference sources, datasets, experiment configs, golden
fixtures, and SHA-256 manifest.

The defects corrected in `software_evolution_lab/core.py` were:

- The twelve probe scores are computed once per organism-generation and the
  same list is used for the behavioral signature and probe cost. The previous
  independent signature call was removed from the scored-generation path.
- Training counters now use dispatch outputs: genome-workload evaluations,
  completed scheduling decisions, and actual ready-job score calls are
  distinct. A conservative candidate-call bound is separate and is never
  labeled observed work.
- Conservative resource bounds use the active training environment and
  configured phase lengths. They include twelve probes per organism and
  generation, one full-population validation at each phase end, and every
  phase champion's test workloads in every environment. A phase-end
  validation is counted once, including the final generation.
- VM invocations and instructions are metered at `execute()` for training,
  probes, validation, and held-out evaluation. Per-run and aggregate caps
  are checked before each instruction sequence; native baselines execute no
  VM and remain excluded.
- Experiment reports now contain aggregate actual counters in addition to
  per-run values, and `docs/REPORT_SCHEMA.md` describes the distinction.

## Independent regression evidence

`tests/test_lab.py` wraps actual `execute()` invocations and independently
records calls and instruction lengths by phase. It compares observations
against per-run, generation, validation, held-out, and experiment counters
across all three arms, multiple generations, duplicate genomes, maximum-size
programs, and phase changes. Fault-injection cases add an unmetered duplicate
probe pass, omit training cost accounting, and replace observed score counts
with a theoretical bound; the independent observer detects each mismatch.
Scheduler tests distinguish staggered-release calls, simultaneous arrivals,
idle intervals, and score-dependent dispatch orders. Bound tests include one
and 32 jobs, multi-phase validation/held-out work, exact-limit acceptance,
one-step-below rejection, aggregate rejection before arm execution, and a
runtime overflow during held-out evaluation.

## Verification actually run

The final local verification commands are listed in `CORRECTION_REPORT.md`.
Evidence includes 31 unittest methods; 200 named VM cases; 100 named dispatch
cases; 16 RNG vectors; all 27 workload baseline records; 600 additional
generated independent cases; and 200 actual generated-source comparisons.
The test method count is separate from fixture subtests and generated cases.
Immutable SHA-256 checks and reference golden regeneration pass. The
corrected frozen experiment plans completed all 30 runs, and the benchmark
was rerun after the fixes.

The corrected observed experiment results and accounting differences are in
`docs/EXPERIMENT_RESULTS.md` and `docs/experiment-results.json`. Historical
measurements remain available in Git history, but are not presented as
corrected reproduction results. `docs/ACCEPTANCE_MATRIX.md` records each of
A001–A131 individually. Many criteria remain `Partial` because their entire
edge-case matrix is not independently covered; this report does not claim
131/131.

## Remaining limitations and external checks

This is a deterministic offline synthetic scheduling laboratory, not
empirical real-world validation or evidence that evolution is generally
superior. The detailed matrix identifies uncovered strict-schema, mutation
draw-order, lineage reconstruction, CLI, serialization, and Studio edge
cases. Browser interaction and hosted CI status must be reported only with
actual results; no cross-platform CI pass is inferred from local tests.
The repository's existing metadata and branch-cleanup settings were
preserved rather than changed in this corrective phase.
