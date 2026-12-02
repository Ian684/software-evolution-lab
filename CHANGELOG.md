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
