# Software Evolution Lab 0.1.0

An offline artificial-life laboratory for evolving bounded executable scheduling
policies, tracking lineages and behavioral species, and comparing evolution with
random-search and frozen-population controls. Python 3.10+ standard library
only; the browser Studio is standalone HTML/CSS/JavaScript with no network calls.
The experimental domain is nonpreemptive online single-machine scheduling.

## Quick start

From the repository root, no install or dependency download is needed:

```sh
python -m software_evolution_lab evaluate examples/sample-workload.json examples/sample-genome.json
python -m software_evolution_lab run examples/dataset.json examples/fixed.json --arm evolve --format text
python -m software_evolution_lab experiment examples/dataset.json examples/fixed.json --seeds 11,23,47,89,684 --format text
python -m software_evolution_lab export examples/sample-genome.json
```

Commands write results to stdout and never overwrite their inputs. Use `--help`
for command details. Validation/resource errors produce a short stderr message
and exit status 2; a scientifically unhelpful outcome is still a successful
experiment, not a command error.

## Model and public API

A genome has 1–24 straight-line instructions over 12 saturated integer
registers. It has eight scheduling features (wait, duration, slack, weight,
ready count, current time, release, due), no branches, loops, imports, or
arbitrary execution. Each released job is scored once per decision; higher
scores win and equal scores break by ASCII job ID. Jobs execute nonpreemptively.
Metrics are weighted flow, weighted tardiness, makespan, late-job count,
decisions, evaluations, and VM steps (`null` for native baseline VM steps).

The five native baselines are FIFO, SPT, EDF, exact-rational WSPT, and
least-slack. The evolutionary objectives minimize flow, tardiness, VM steps,
and genome size. Deterministic SHA-256 streams labeled `init`, `evolve`, and
`random` isolate initialization, selection/variation, and the random control.
Validation selects phase champions; held-out synthetic test workloads are only
evaluated after training and validation are complete. No held-out metric is
used to breed, select, or tune a policy.

The supported Python API is exported by `software_evolution_lab`:

* `load_dataset(path)` / `validate_dataset(data)` and
  `load_config(path, environment_ids=None)` / `validate_config(data, ids=None)`
  return normalized defensive copies.
* `validate_genome(genome)` validates and copies a program.
* `execute(genome, features)` returns `(score, instruction_count)`.
* `dispatch(workload, genome)` and `baseline(workload, name)` return a schedule
  and integer metrics.
* `pareto_fronts(vectors)` returns lists of input indices by nondominated front;
  `species_signature(genome)` returns `(11-comparison signature, SHA-256 ID)`.
* `evolve(dataset, config, arm="evolve")` returns one run report;
  `experiment(dataset, config, seeds)` evaluates all three arms for every seed.
* `export_policy(genome)` returns standalone trusted Python source with
  `score(features)`. It cannot execute user-supplied source.
* `render(report, format)` supports `json`, `text`, `csv`, and static `html`;
  `render_studio(report)` makes the offline interactive report viewer.

Report JSON is stable sorted-key UTF-8 with a final LF. Run reports contain
dataset/config digests, births, generation records, phase-end validation,
phase champions, held-out schedules, native baselines, resource counts, and
limits. The reports distinguish actual genome-workload evaluations,
completed scheduling decisions, ready-job candidate-score calls, and
conservative candidate-call bounds. Candidate calls vary with arrivals and
dispatch order; matched training budgets are genome-workload evaluations, not
candidate calls or VM steps. Experiment reports preserve every seed/arm and
paired held-out flow/tardiness deltas, exact-rational medians, and
win/tie/loss counts.
Generation CSV has one row per arm/seed/generation; it does not mix held-out
rows into the generation schema. See `docs/REPORT_SCHEMA.md`.

## Reproducibility and boundaries

The supplied dataset and all reports are synthetic, frozen fixtures. Results
are evidence only for these tasks/configurations and do not establish
real-world scheduling performance, biological realism, general program
discovery, or universal superiority. No p-values or significance claims are
made. Native baseline execution time is not comparable to VM steps. Full
predeclared outcomes and measured performance are in
`docs/EXPERIMENT_RESULTS.md` and `docs/BENCHMARK.md`.
Phase 2 accounting corrections and per-ID evidence status are documented in
`docs/CORRECTION_REPORT.md` and `docs/ACCEPTANCE_MATRIX.md`.
The final verification pass, corrections to untrusted report-shape handling,
experiment reproduction comparison, and remaining acceptance limitations are
recorded in `docs/FINAL_VERIFICATION_REPORT.md`.

Inputs are strict UTF-8 JSON (optional BOM), at most 2 MiB, with duplicate
keys, floats, oversized integers, invalid identifiers, unexpected keys,
excessive nesting, and invalid schemas rejected. Each organism's twelve
behavioral probe scores are reused to derive its species signature and cost.
Phase-aware preflight bounds training, probes, phase-end validation, and all
phase-champion test evaluations; runtime meters enforce per-run and aggregate
caps. Reports are capped at 16 MiB. There are no external runtime
dependencies, network services, native compilation, arbitrary Python
evolution, multi-machine scheduling, persistent services, checkpoints, or
empirical trace claims.

## Verification

```sh
python -m unittest discover -v
python -m compileall -q software_evolution_lab tests reference
python reference/verify_immutable.py
python reference/generate_goldens.py
```

The tests exercise the 200 named VM cases, 100 named dispatch cases, all 16 RNG
vectors, the 27 shipped baseline workload records, 600 independent generated
checks, and 200 actual generated-source comparisons. Reference fixture code is
test-only and is never imported by the production package.
The Phase 3 audit marked 130 criteria Verified and one Open. The subsequent
Windows CLI hotfix matrix is 129 Verified, one Partial (A119 pending hosted
Windows confirmation), and one Open (A127 hosted CI); see the acceptance
matrix for current evidence.

## License

MIT; see `LICENSE`. The immutable specification, fixture, and reference files
retain their supplied contents and hashes.
