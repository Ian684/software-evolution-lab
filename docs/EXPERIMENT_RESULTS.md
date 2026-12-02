# Predeclared experiment results

Executed both immutable plans (`fixed` and `shift`) on the unchanged dataset,
in seed order **11, 23, 47, 89, 684**, with `evolve`, `random`, and `frozen`
arms. All **30/30** runs completed; no seeds/runs were dropped. Held-out
comparisons started after every arm's training and phase validation. The
machine-readable `experiment-results.json` contains dataset/config digests,
every per-seed arm's train/probe/validation/held-out VM steps and evaluation
counts, phase champions and their held-out metrics on every environment,
final-phase per-seed/environment comparisons with all native baselines, and
exact median deltas plus wins/ties/losses.

The fixed experiment used 821,628 aggregate actual VM steps against a
31,898,880 conservative preflight bound; shift used 1,121,829 against
34,318,080. Each run evaluated 27,648 training candidate-genome decisions,
identical across the three arms for a matched seed/config; VM steps varied.
Combined experiment execution and result summarization took 6.668 seconds in
the recorded environment. No outcomes were filtered. Test workloads are
synthetic fixtures; these runs do not establish external validity or
statistical significance.

## Final-phase held-out outcomes

Flow and tardiness are sums across all three environments' test workloads for
each run's **final-phase validation-selected champion**. The full breakdown
for every environment and each phase champion is in the JSON file.

| Plan | Seed | Arm | Candidate evaluations | Train steps | Probe steps | Validation steps | Held-out steps | Total steps | Held-out flow | Held-out tardiness |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 11 | evolve | 27,648 | 23,887 | 4,044 | 674 | 208 | 28,813 | 6,370 | 2,209 |
| fixed | 11 | random | 27,648 | 60,570 | 10,212 | 2,566 | 888 | 74,236 | 7,567 | 3,057 |
| fixed | 11 | frozen | 27,648 | 52,104 | 8,784 | 2,120 | 208 | 63,216 | 6,370 | 2,209 |
| fixed | 23 | evolve | 27,648 | 27,066 | 4,632 | 756 | 208 | 32,662 | 6,370 | 2,209 |
| fixed | 23 | random | 27,648 | 59,760 | 10,032 | 2,233 | 1,065 | 73,090 | 6,815 | 2,403 |
| fixed | 23 | frozen | 27,648 | 49,356 | 8,352 | 2,018 | 208 | 59,934 | 6,370 | 2,209 |
| fixed | 47 | evolve | 27,648 | 21,911 | 3,720 | 674 | 208 | 26,513 | 6,370 | 2,209 |
| fixed | 47 | random | 27,648 | 58,729 | 9,888 | 2,485 | 220 | 71,322 | 7,349 | 2,714 |
| fixed | 47 | frozen | 27,648 | 45,096 | 7,632 | 1,843 | 208 | 54,779 | 6,370 | 2,209 |
| fixed | 89 | evolve | 27,648 | 25,620 | 4,368 | 922 | 208 | 31,118 | 6,370 | 2,209 |
| fixed | 89 | random | 27,648 | 62,052 | 10,428 | 2,590 | 220 | 75,290 | 7,349 | 2,714 |
| fixed | 89 | frozen | 27,648 | 45,948 | 7,776 | 1,878 | 208 | 55,810 | 6,370 | 2,209 |
| fixed | 684 | evolve | 27,648 | 26,427 | 4,488 | 731 | 209 | 31,855 | 5,647 | 1,752 |
| fixed | 684 | random | 27,648 | 61,247 | 10,272 | 2,800 | 1,344 | 75,663 | 7,434 | 2,931 |
| fixed | 684 | frozen | 27,648 | 55,512 | 9,360 | 2,247 | 208 | 67,327 | 6,370 | 2,209 |
| shift | 11 | evolve | 27,648 | 30,540 | 4,188 | 2,889 | 638 | 38,255 | 7,567 | 3,057 |
| shift | 11 | random | 27,648 | 80,665 | 10,212 | 9,635 | 2,613 | 103,125 | 7,567 | 3,057 |
| shift | 11 | frozen | 27,648 | 68,980 | 8,784 | 8,075 | 631 | 86,470 | 6,370 | 2,209 |
| shift | 23 | evolve | 27,648 | 33,190 | 4,368 | 3,414 | 624 | 41,596 | 6,370 | 2,209 |
| shift | 23 | random | 27,648 | 79,679 | 10,032 | 9,132 | 2,161 | 101,004 | 6,815 | 2,403 |
| shift | 23 | frozen | 27,648 | 65,608 | 8,352 | 7,652 | 631 | 82,243 | 6,370 | 2,209 |
| shift | 47 | evolve | 27,648 | 26,884 | 3,588 | 2,508 | 631 | 33,611 | 6,370 | 2,209 |
| shift | 47 | random | 27,648 | 77,088 | 9,888 | 9,129 | 3,116 | 99,221 | 7,717 | 3,085 |
| shift | 47 | frozen | 27,648 | 59,948 | 7,632 | 6,992 | 631 | 75,203 | 6,370 | 2,209 |
| shift | 89 | evolve | 27,648 | 33,082 | 4,344 | 3,746 | 867 | 42,039 | 6,370 | 2,209 |
| shift | 89 | random | 27,648 | 82,420 | 10,428 | 10,180 | 1,560 | 104,588 | 7,717 | 3,085 |
| shift | 89 | frozen | 27,648 | 61,080 | 7,776 | 7,124 | 631 | 76,611 | 6,370 | 2,209 |
| shift | 684 | evolve | 27,648 | 34,163 | 4,596 | 3,225 | 627 | 42,611 | 5,647 | 1,752 |
| shift | 684 | random | 27,648 | 80,509 | 10,272 | 10,628 | 1,560 | 102,969 | 7,717 | 3,085 |
| shift | 684 | frozen | 27,648 | 73,692 | 9,360 | 8,600 | 631 | 92,283 | 6,370 | 2,209 |

## Paired held-out outcomes

Each comparison aggregates one seed's held-out workloads per environment;
there are 15 paired observations (five seeds × three environments) per row.
Delta is evolved minus the named comparator, so negative is an evolved win.
Medians are exact (the denominator is one here). These are descriptive
fixture outcomes, not significance tests.

| Plan | Comparator | Flow median Δ | Flow W/T/L | Tardiness median Δ | Tardiness W/T/L |
|---|---|---:|---:|---:|---:|
| fixed | random | -380 | 14/0/1 | -350 | 12/0/3 |
| fixed | frozen | 0 | 3/12/0 | 0 | 3/12/0 |
| fixed | fifo | -405 | 15/0/0 | -371 | 10/0/5 |
| fixed | spt | 0 | 3/12/0 | 0 | 3/12/0 |
| fixed | edf | -101 | 11/0/4 | -65 | 10/0/5 |
| fixed | wspt | 250 | 0/0/15 | 178 | 0/0/15 |
| fixed | least-slack | -427 | 15/0/0 | -292 | 10/0/5 |
| shift | random | -311 | 11/3/1 | -217 | 8/3/4 |
| shift | frozen | 0 | 3/9/3 | 0 | 3/9/3 |
| shift | fifo | -405 | 13/0/2 | -371 | 8/0/7 |
| shift | spt | 0 | 3/9/3 | 0 | 3/9/3 |
| shift | edf | -101 | 9/0/6 | -65 | 8/0/7 |
| shift | wspt | 250 | 0/0/15 | 178 | 0/0/15 |
| shift | least-slack | -427 | 14/0/1 | -292 | 9/0/6 |

The evolved champion equaled frozen on most fixed-plan comparisons and lost to
WSPT on all 15 flow and tardiness comparisons in both plans. It also lost
individual comparisons to random, EDF, FIFO, least-slack, and/or SPT in the
shifting plan. Outcomes are retained as observed; no universal or causal claim
is made. The selected policies are deterministic and several seeds converge
to the same validation champion, so results should not be read as evidence of
robust adaptation.
