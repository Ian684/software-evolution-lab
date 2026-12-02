# Report and CSV schema

Reports are schema version `1`, canonical JSON (sorted keys, UTF-8, one final
LF), and limited to 16 MiB. `dataset_digest` and `config_digest` are SHA-256
over sorted-key compact JSON encoded as ASCII. There are no volatile timestamps
or paths in experiment reports.

## Run report

Top-level keys: `schema_version`, `mode="run"`, `dataset_digest`,
`config_digest`, `config`, `seed`, `arm`, `environments`, `births`,
`generations`, `validation`, `phase_champions`, `held_out`, `baselines`,
`train_candidate_evaluations`, `train_vm_steps`, `probe_vm_steps`,
`validation_vm_steps`, `held_out_vm_steps`, `total_vm_steps`, and `limits`.

Birth records hold `id`, `parents`, full `genome`, content `digest`,
`born_generation`, requested/effective `operator`, and `crossover`.
Generation records contain index/phase/environment, each evaluated individual
(birth ID, genome/digest, objective vector, Pareto rank, behavior signature and
species digest), species counts/events, front size, summaries, separate
training/probe VM steps, and cumulative VM steps. They contain no test data.
Validation records are generated only at phase ends; `phase_champions` records
the selection tuple, identity, genome, and digest. Held-out records are per
champion/environment/workload and include the actual schedule and metrics.
`baselines` includes all five native policies for every environment and
train/validation/test workload; all native records use `vm_steps: null`.

## Experiment report

Top-level fields include the run-report provenance fields, `seeds`, `arms`,
`runs`, `paired`, `paired_summary`, `total_vm_steps`, and `limits`. Each seed
has all three arms. Paired metrics sum all final-phase held-out workloads per
environment; negative evolved-minus-reference deltas are wins. Each comparison
includes flow and tardiness deltas and win/tie/loss outcomes. The summary gives
exact rational median deltas and the three outcome counts for each
seed-independent environment/comparator group. Baselines use the same test
workloads and remain native (`vm_steps: null`).

## Generation CSV

The single CSV schema is:

`seed,arm,generation,phase,environment,best_flow,median_flow_numerator,median_flow_denominator,best_tardiness,median_tardiness_numerator,median_tardiness_denominator,best_steps,median_steps_numerator,median_steps_denominator,species_count,distinct_genomes,front_size,vm_steps,cumulative_vm_steps`

Median values are exact numerator/denominator pairs. CSV contains generation
records only; held-out comparisons remain in JSON/text/HTML reports.
