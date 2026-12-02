# Dispatch benchmark

Measured on Python 3.12.3, Linux 6.12.115 x86_64/glibc 2.39 using
`time.perf_counter_ns`. Each cell is the median of nine batch timings,
normalized per dispatch. The small workload is the shipped 8-job example; the
large workload is a deterministic synthetic 32-job valid workload. VM timing
uses the shipped two-instruction sample genome. Native baselines do not run the
VM; these timings are not an equivalent-compute comparison.

| Workload | VM policy | FIFO | SPT | EDF | WSPT | Least-slack |
|---|---:|---:|---:|---:|---:|---:|
| 8 jobs | 0.108860 ms | 0.020697 ms | 0.020428 ms | 0.020458 ms | 0.034286 ms | 0.021162 ms |
| 32 jobs | 1.634262 ms | 0.117560 ms | 0.111418 ms | 0.121581 ms | 0.402110 ms | 0.133304 ms |

Each timing used 150 repeated 8-job dispatches or 25 repeated 32-job
dispatches per sample. No JIT, cache, parallelism, or external dependencies
were used. These are measurements of this environment only, not portable
performance guarantees. The predeclared experiments separately measured
1,943,457 aggregate VM steps over 30 arm/seed runs; details and per-run costs
are in `EXPERIMENT_RESULTS.md` and `experiment-results.json`.
