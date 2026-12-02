# Corrected predeclared experiment reproduction

The immutable `fixed.json`, `shift.json`, dataset, and seed list
**11, 23, 47, 89, 684** were run unchanged after correcting execution and
accounting. All **30/30** plan/seed/arm runs completed. Held-out scoring began
only after all 30 runs completed training and phase validation. The compact
`experiment-results.json` records every run, phase champion, per-phase and
per-environment held-out outcome, all five native baselines, paired deltas,
exact median fractions, VM execution categories, observed evaluations, and
preflight bounds. The historical experiment is preserved in Git history at
`01c6180d883ed0f12cc645d7492a76a02ba8881f`; its counts are not presented as
newly reproduced evidence.

## Aggregate corrected evidence

| Plan | Runs | Elapsed seconds | Actual VM steps | Conservative bound | Training workload evaluations | Training decisions | Actual training score calls / bound |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed | 15 | 3.088 | 821,628 | 11,314,080 | 11,520 | 92,160 | 203,809 / 414,720 |
| shift | 15 | 3.782 | 1,121,829 | 12,376,800 | 11,520 | 92,160 | 270,784 / 414,720 |

Budgets are matched by genome-workload evaluations: 768 per run (16 organisms
× 12 generations × four active-environment training workloads). The measured
score-call totals are not matched and depend on release times and dispatch
order. There are 6,144 training decisions per run. These figures are distinct
from VM instructions and conservative score-call bounds.

| Plan | Training VM steps | Probe calls / steps | Validation workload evaluations / actual score calls / bound | Held-out workload evaluations / actual score calls / bound |
|---|---:|---:|---:|---:|
| fixed | 675,285 | 34,560 / 113,988 | 480 / 8,194 / 17,280 | 135 / 3,180 / 4,860 |
| shift | 887,528 | 34,560 / 113,820 | 1,440 / 31,578 / 51,840 | 405 / 9,625 / 14,580 |

Each individual run has a training score-call bound of 27,648. This is the
maximum 36 calls per eight-job workload, across 16 organisms, 12 generations
and four workloads; it is **not** an observed count. Native baselines execute
no VM and are excluded from VM totals. Per-run resource detail and all
generation/phase records are in the machine-readable results.

The corrected eight-job candidate bound is 36, not 32; for 32 jobs it is 528.
The corrected preflight is phase-aware and sums active training, twelve probes
per organism-generation, one full-population validation at each phase end,
and each phase champion's test set across every environment. The previous
reported bounds (31,898,880 fixed; 34,318,080 shift) were historical estimates
that did not use this accounting. Correct bounds are lower overall because
training is charged only to the active phase environment instead of all
environments in every generation; validation and held-out are now bounded
using their actual workload sizes. The previous report's 27,648
"candidate-genome decisions" was a theoretical training bound mislabeled as
an observed count. This reproduction separates that bound from measured
score calls, genome-workload evaluations, and scheduling decisions.

The source audit also found a duplicate behavioral-probe execution path.
Corrected runs execute twelve scored probes per organism-generation and meter
those instructions once. Earlier totals were not independently observed at
the VM-call boundary. Historical reports counted the explicit probe pass but
missed a second identical pass inside `species_signature()`: static
reconstruction from the deterministic genomes gives 113,988 additional
instructions for fixed and 113,820 for shift. Thus their reported
821,628/1,121,829 totals understated actual prior execution as
935,616/1,235,649. The corrected implementation removes that pass; the
corrected 821,628/1,121,829 totals above are now observed at the VM execution
boundary and independently checked by test instrumentation.

## Per-run observed counters

`Workloads` is actual genome-workload evaluations; `calls/bound` is actual
ready-job candidate-score calls and the conservative bound. Each run has the
same workload count and decision count within its plan; run-specific score
calls are allowed to differ.

| Plan | Seed | Arm | Workloads | Training calls / bound | Train steps | Probe steps | Validation steps | Held-out steps | Total steps |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| fixed | 11 | evolve | 768 | 13,557 / 27,648 | 23,887 | 4,044 | 674 | 208 | 28,813 |
| fixed | 11 | random | 768 | 13,650 / 27,648 | 60,570 | 10,212 | 2,566 | 888 | 74,236 |
| fixed | 11 | frozen | 768 | 13,608 / 27,648 | 52,104 | 8,784 | 2,120 | 208 | 63,216 |
| fixed | 23 | evolve | 768 | 13,418 / 27,648 | 27,066 | 4,632 | 756 | 208 | 32,662 |
| fixed | 23 | random | 768 | 13,688 / 27,648 | 59,760 | 10,032 | 2,233 | 1,065 | 73,090 |
| fixed | 23 | frozen | 768 | 13,572 / 27,648 | 49,356 | 8,352 | 2,018 | 208 | 59,934 |
| fixed | 47 | evolve | 768 | 13,564 / 27,648 | 21,911 | 3,720 | 674 | 208 | 26,513 |
| fixed | 47 | random | 768 | 13,664 / 27,648 | 58,729 | 9,888 | 2,485 | 220 | 71,322 |
| fixed | 47 | frozen | 768 | 13,572 / 27,648 | 45,096 | 7,632 | 1,843 | 208 | 54,779 |
| fixed | 89 | evolve | 768 | 13,502 / 27,648 | 25,620 | 4,368 | 922 | 208 | 31,118 |
| fixed | 89 | random | 768 | 13,687 / 27,648 | 62,052 | 10,428 | 2,590 | 220 | 75,290 |
| fixed | 89 | frozen | 768 | 13,572 / 27,648 | 45,948 | 7,776 | 1,878 | 208 | 55,810 |
| fixed | 684 | evolve | 768 | 13,455 / 27,648 | 26,427 | 4,488 | 731 | 209 | 31,855 |
| fixed | 684 | random | 768 | 13,704 / 27,648 | 61,247 | 10,272 | 2,800 | 1,344 | 75,663 |
| fixed | 684 | frozen | 768 | 13,596 / 27,648 | 55,512 | 9,360 | 2,247 | 208 | 67,327 |
| shift | 11 | evolve | 768 | 17,996 / 27,648 | 30,540 | 4,188 | 2,889 | 638 | 38,255 |
| shift | 11 | random | 768 | 18,104 / 27,648 | 80,665 | 10,212 | 9,635 | 2,613 | 103,125 |
| shift | 11 | frozen | 768 | 18,068 / 27,648 | 68,980 | 8,784 | 8,075 | 631 | 86,470 |
| shift | 23 | evolve | 768 | 17,941 / 27,648 | 33,190 | 4,368 | 3,414 | 624 | 41,596 |
| shift | 23 | random | 768 | 18,119 / 27,648 | 79,679 | 10,032 | 9,132 | 2,161 | 101,004 |
| shift | 23 | frozen | 768 | 18,064 / 27,648 | 65,608 | 8,352 | 7,652 | 631 | 82,243 |
| shift | 47 | evolve | 768 | 17,985 / 27,648 | 26,884 | 3,588 | 2,508 | 631 | 33,611 |
| shift | 47 | random | 768 | 18,115 / 27,648 | 77,088 | 9,888 | 9,129 | 3,116 | 99,221 |
| shift | 47 | frozen | 768 | 18,064 / 27,648 | 59,948 | 7,632 | 6,992 | 631 | 75,203 |
| shift | 89 | evolve | 768 | 17,985 / 27,648 | 33,082 | 4,344 | 3,746 | 867 | 42,039 |
| shift | 89 | random | 768 | 18,128 / 27,648 | 82,420 | 10,428 | 10,180 | 1,560 | 104,588 |
| shift | 89 | frozen | 768 | 18,064 / 27,648 | 61,080 | 7,776 | 7,124 | 631 | 76,611 |
| shift | 684 | evolve | 768 | 17,945 / 27,648 | 34,163 | 4,596 | 3,225 | 627 | 42,611 |
| shift | 684 | random | 768 | 18,122 / 27,648 | 80,509 | 10,272 | 10,628 | 1,560 | 102,969 |
| shift | 684 | frozen | 768 | 18,084 / 27,648 | 73,692 | 9,360 | 8,600 | 631 | 92,283 |

## Paired held-out outcomes

The JSON contains comparisons against random, frozen, and all five native
baselines, separately for each seed and each of the three held-out
environments. Negative evolved-minus-comparator deltas are wins. The table
below summarizes the controls and WSPT; each cell is median delta
(`wins/ties/losses`) across the five seeds in that environment.

| Plan | Environment | Comparator | Flow Δ (W/T/L) | Tardiness Δ (W/T/L) |
|---|---|---|---:|---:|
| fixed | steady | random | -14 (4/0/1) | 265 (2/0/3) |
| fixed | steady | frozen | 0 (1/4/0) | 0 (1/4/0) |
| fixed | steady | WSPT | 466 (0/0/5) | 304 (0/0/5) |
| fixed | burst | random | -560 (5/0/0) | -399 (5/0/0) |
| fixed | burst | frozen | 0 (1/4/0) | 0 (1/4/0) |
| fixed | burst | WSPT | 250 (0/0/5) | 161 (0/0/5) |
| fixed | urgent | random | -380 (5/0/0) | -371 (5/0/0) |
| fixed | urgent | frozen | 0 (1/4/0) | 0 (1/4/0) |
| fixed | urgent | WSPT | 172 (0/0/5) | 178 (0/0/5) |
| shift | steady | random | -14 (3/1/1) | 265 (0/1/4) |
| shift | steady | frozen | 0 (1/3/1) | 0 (1/3/1) |
| shift | steady | WSPT | 466 (0/0/5) | 304 (0/0/5) |
| shift | burst | random | -682 (4/1/0) | -524 (4/1/0) |
| shift | burst | frozen | 0 (1/3/1) | 0 (1/3/1) |
| shift | burst | WSPT | 250 (0/0/5) | 161 (0/0/5) |
| shift | urgent | random | -651 (4/1/0) | -617 (4/1/0) |
| shift | urgent | frozen | 0 (1/3/1) | 0 (1/3/1) |
| shift | urgent | WSPT | 172 (0/0/5) | 178 (0/0/5) |

Evolution often matched frozen populations and beat random in burst/urgent,
but did not outperform WSPT in any of the 30 environment/seed observations
for either metric. Fixed-plan comparison to random in steady tardiness was
mixed and losses to other native baselines remain in the full per-seed JSON.
These are deterministic synthetic held-out fixtures, not independent
real-world validation, a confirmatory trial, or evidence of general
superiority. No significance tests or tuning based on these held-out results
were performed.
