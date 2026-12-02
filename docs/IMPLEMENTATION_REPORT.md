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

The Phase 2 local verification recorded 31 unittest methods; Phase 3 adds
focused acceptance coverage for a final total of 60 methods. Evidence includes
200 named VM cases; 100 named dispatch cases; 16 RNG vectors; all 27 workload
baseline records; 600 additional generated independent cases; and 200 actual
generated-source comparisons. Method count is separate from fixture subtests
and generated cases. Immutable SHA-256 checks and reference golden
regeneration pass. The corrected frozen experiment plans completed all 30
runs; Phase 3 reproduced both plans and found no deterministic differences.
New benchmark observations are recorded separately from deterministic results.

The corrected observed experiment results and accounting differences are in
`docs/EXPERIMENT_RESULTS.md` and `docs/experiment-results.json`. Historical
measurements remain available in Git history, but are not presented as
corrected reproduction results. `docs/ACCEPTANCE_MATRIX.md` records each of A001–A131 individually. The final
audit records 130 `Verified` criteria and one `Open` hosted-CI criterion; it
does not claim 131/131.

## Remaining limitations and external checks

This is a deterministic offline synthetic scheduling laboratory, not
empirical real-world validation or evidence that evolution is generally
superior. The final matrix has one Open hosted-CI criterion pending actual
six-job results at the final commit. Phase 3 ran an actual local Playwright
session; its observations and limitations are in
`docs/FINAL_VERIFICATION_REPORT.md`. The repository's existing description,
topics, and merged-branch cleanup setting were read back and preserved.

## Phase 3 final acceptance verification

The final audit independently revisited all 131 matrix entries. It corrected
A094 to use direct report-size checks, added strict JSON/schema, VM/scheduler,
scripted RNG and lineage, CLI/export, canonical output, report/Studio, and
variation-boundary regressions, and hardened malformed report lineage
validation to reject unhashable IDs cleanly. The baseline matrix was 67
Verified, 63 Partial, and one Open. At Phase 3 close, the matrix was 130
Verified and one Open; no pending workflow was counted as a pass. The later
Windows compatibility hotfix downgraded A119 to Partial until the Windows
runner confirms the fix; the current matrix is 129 Verified, one Partial,
and one Open. Hotfix evidence and hosted-run limitations are in
`docs/FINAL_VERIFICATION_REPORT.md`.
