# Dispatch benchmark

Re-measured after the accounting corrections on Python 3.12.3, Linux
6.12.115 x86_64/glibc 2.39 using `time.perf_counter_ns`. Each cell is the
median of nine batches, normalized per dispatch. The small workload is
`examples/sample-workload.json` (8 jobs); the 32-job workload is deterministic:
release `(i*7)%29`, duration `1+(i*13)%17`, due `20+(i*19)%110`, and weight
`1+(i*5)%20` for `i=0..31`. VM timing uses the shipped two-instruction sample
genome. Each sample ran 150 small or 25 large dispatches. Native baselines do
not execute the VM; these are not equivalent-compute timings.

| Workload | VM policy | FIFO | SPT | EDF | WSPT | Least-slack |
|---|---:|---:|---:|---:|---:|---:|
| 8 jobs | 0.121819 ms | 0.019580 ms | 0.019835 ms | 0.019770 ms | 0.033072 ms | 0.020520 ms |
| 32 jobs | 2.681962 ms | 0.119167 ms | 0.120703 ms | 0.131677 ms | 0.607200 ms | 0.157517 ms |

These are measurements from one environment, not portable performance
guarantees. They supersede the historical local measurements in the original
implementation report. Corrected experiment execution separately measured
821,628 VM steps (fixed) and 1,121,829 (shift) across 30 arm/seed runs; the
per-run phase breakdown is in `EXPERIMENT_RESULTS.md` and the machine-readable
`experiment-results.json`.
