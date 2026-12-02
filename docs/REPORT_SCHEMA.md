# Report and CSV schema

Reports are schema version `1`, canonical JSON (sorted keys, UTF-8, one final
LF), and limited to 16 MiB. `dataset_digest` and `config_digest` are SHA-256
over sorted-key compact JSON encoded as ASCII. There are no volatile timestamps
or paths in experiment reports.

## Run report

Top-level keys: `schema_version`, `mode="run"`, `dataset_digest`,
`config_digest`, `config`, `seed`, `arm`, `environments`, `births`,
`generations`, `validation`, `phase_champions`, `held_out`, `baselines`,
`train_genome_workload_evaluations`, `train_decisions`,
`train_candidate_evaluations`, `train_candidate_evaluation_bound`,
`validation_genome_workload_evaluations`, `validation_decisions`,
`validation_candidate_evaluations`, `validation_candidate_evaluation_bound`,
`held_out_genome_workload_evaluations`, `held_out_decisions`,
`held_out_candidate_evaluations`, `held_out_candidate_evaluation_bound`,
`train_vm_steps`, `probe_vm_calls`, `probe_vm_steps`,
`validation_vm_steps`, `held_out_vm_steps`, `vm_calls_by_phase`,
`vm_steps_by_phase`, `total_vm_steps`, and `limits`.

The counters are intentionally distinct. `*_genome_workload_evaluations`
counts each genome evaluated once on one workload; `*_decisions` counts
completed scheduling decisions; `*_candidate_evaluations` is the observed
number of ready-job score-function calls; and
`*_candidate_evaluation_bound` is the conservative sum of `j*(j+1)/2` for
workloads containing `j` jobs. The bound is never presented as observed work.
Probe calls are separate and exactly twelve per organism per generation.
VM-step totals count executed instructions and are categorized by training,
probes, validation, and held-out evaluation. Native baselines execute no VM
instructions and remain outside these counters.

Preflight limits use the active training environment and its configured
generation count in each phase, one full-population validation pass at each
phase end, and each phase champion's test evaluation across every environment.
For each genome workload, the bound is at most 24 instructions per candidate
score; each of the twelve probes is at most 24 instructions. The final
generation is validated once as the end of its phase, not counted again.

Birth records hold `id`, `parents`, full `genome`, content `digest`,
`born_generation`, requested/effective `operator`, and `crossover`.
Generation records contain index/phase/environment, each evaluated individual
(birth ID, genome/digest, objective vector, Pareto rank, behavior signature and
species digest), species counts/events, front size, summaries, separate
training/probe VM steps, actual training workload/decision/score-call counts,
the conservative training score-call bound, twelve-per-organism probe-call
count, and cumulative VM steps. They contain no test data.
Validation records are generated only at phase ends; `phase_champions` records
the selection tuple, identity, genome, and digest. Held-out records are per
champion/environment/workload and include the actual schedule and metrics.
`baselines` includes all five native policies for every environment and
train/validation/test workload; all native records use `vm_steps: null`.

## Experiment report

Top-level fields include provenance, `seeds`, `arms`, `runs`, `paired`,
`paired_summary`, `total_vm_steps`, and aggregate
`vm_calls_by_phase` / `vm_steps_by_phase`. Aggregate training, validation and
held-out `*_genome_workload_evaluations`, `*_decisions`,
`*_candidate_evaluations`, and `*_candidate_evaluation_bound` are sums over
the individual arm/seed run reports. Aggregate `train_vm_steps`,
`probe_vm_calls`, `probe_vm_steps`, `validation_vm_steps`, and
`held_out_vm_steps` are also explicit; native baselines are outside all VM
counters. `limits.aggregate_preflight_bound` is the conservative sum for all
three arms and every seed. Each seed has all three arms. Paired metrics sum
all final-phase held-out workloads per environment; negative
evolved-minus-reference deltas are wins. Each comparison includes flow and
tardiness deltas and win/tie/loss outcomes. The summary gives exact rational
median deltas and the three outcome counts for each
seed-independent environment/comparator group. Baselines use the same test
workloads and remain native (`vm_steps: null`).

## Generation CSV

The single CSV schema is:

`seed,arm,generation,phase,environment,best_flow,median_flow_numerator,median_flow_denominator,best_tardiness,median_tardiness_numerator,median_tardiness_denominator,best_steps,median_steps_numerator,median_steps_denominator,species_count,distinct_genomes,front_size,vm_steps,cumulative_vm_steps`

Median values are exact numerator/denominator pairs. CSV contains generation
records only; held-out comparisons remain in JSON/text/HTML reports.
