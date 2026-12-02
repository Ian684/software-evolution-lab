# Changelog

## 0.1.0

- Implement strict JSON and workload/config/genome validation.
- Add the bounded register VM, online scheduler, and five native baselines.
- Add deterministic SHA-256 random streams, Pareto ranking, behavioral species,
  mutation, crossover, lineage, and evolve/random/frozen experiment arms.
- Add phase validation champions, delayed held-out evaluation, paired reports,
  standalone Python policy export, and offline Evolution Studio.
- Preserve and verify the supplied immutable specifications and fixtures.

## Phase 2 corrective work

- Reuse each organism's twelve actual probe scores for species signatures and
  probe-cost accounting.
- Separate observed genome-workload evaluations, scheduling decisions,
  candidate score calls, conservative score-call bounds, and VM instruction
  steps in run and experiment reports.
- Bound training by active phase workloads and include full phase-end
  validation and every phase champion's held-out workloads in preflight.
- Enforce per-run and aggregate VM limits at the actual VM execution boundary.

## Phase 3 final acceptance verification

- Add focused boundary, lifecycle, CLI, report, and experiment-order regressions
  while retaining all Phase 2 accounting tests.
- Script every mutation operator and exercise the crossover prefix/suffix
  boundary matrix with deterministic draw observers.
- Reject malformed report lineage IDs with a clean `LabError` instead of a
  Python `TypeError`; validate the report fields Studio consumes.
- Correct A094 evidence to test the 16 MiB report-size limit rather than
  aggregate experiment preflight.
- Reproduce both frozen experiment plans unchanged and compare all stored
  deterministic run counters, champions, held-out results, and paired outcomes.
- Record actual Studio browser checks, final benchmark observations, and
  remaining acceptance/hosted-CI limitations.

## Windows CLI compatibility

- Handle `EPIPE` and Windows closed-pipe errors 109/232 as clean output
  termination while preserving failure for unrelated stdout I/O errors.
- Keep the broken-pipe subprocess regression strict and expose captured child
  stderr when it fails.
