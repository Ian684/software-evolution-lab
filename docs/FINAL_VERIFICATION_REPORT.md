# Final acceptance verification

## Outcome and scope

The Phase 3 baseline on the Phase 2 merge commit (`663957d`) passed 31
unittest methods. The final acceptance matrix covers every ID A001–A131:
**130 Verified, 0 Partial, 1 Open**. A127 remains Open until all six hosted
CI jobs have completed successfully at the corrective commit; existing CI at
the baseline is not evidence for this branch. A128 records the single
corrective branch and PR once created. No pending workflow is counted as a
pass.

The verification revisited previously Verified items, added targeted strict
input, VM/scheduler, evolution lifecycle, experimental-separation, CLI,
export, report, and Studio checks, and corrected A094's evidence to test the
report-size limit directly. Two new deterministic tests close A056 and A057:
all prefix/suffix cut positions for controlled parents are checked, and each
mutation operator is forced with exact draw-span assertions. The matrix gives
per-ID evidence in `ACCEPTANCE_MATRIX.md`.

## Defects and regression evidence

The only new production defect found in this phase was malformed report
lineage data leaking Python `TypeError` for unhashable birth IDs or malformed
nested shapes. `software_evolution_lab/reporting.py` now rejects those inputs
with the repository's `LabError` validation path before rendering or champion
extraction. No immutable file or experiment input changed.

The Phase 2 accounting fixes remain in place: probe scores are reused for
signature and cost; actual workload evaluations, decisions, candidate score
calls, conservative bounds, and VM steps remain distinct; preflight includes
training, probes, phase-end validation, and held-out work; runtime metering
includes held-out execution. The existing independent observer and
fault-injection checks still detect duplicate probe execution, omitted cost
accounting, theoretical counts reported as actual, underestimated bounds,
incorrect phase-end accounting, and work-cap overflow.

New targeted evidence includes schema-specific missing/extra-field rejection,
numeric and identifier boundaries, malformed CLI input, regular-file and size
checks, VM arity/register/constants and signed arithmetic, feature and scratch
register behavior, aliases and fresh invocations, exact scheduler score calls,
scripted random draws, lineage and species lifecycle, held-out sequencing,
CLI subprocesses for public commands/formats, report-size rejection, and
Studio input safety. Export checks compile and execute generated Python;
champion dispatch parity remains covered by the existing independent tests.
No tests or fixture expectations were weakened.

## Reproducibility and independent evidence

The unchanged fixed and shift experiment plans were rerun with the original
dataset, configurations, seeds `11, 23, 47, 89, 684`, and evolve/random/frozen
arms. All **30/30** runs completed. Deterministic counters, champions,
held-out metrics, paired comparisons, and medians matched the committed
corrected evidence with **zero mismatches**. The latest measured elapsed times
were 3.094 seconds for fixed and 3.865 seconds for shift; elapsed time is
machine-dependent and is not part of deterministic comparison. The stored
corrected result artifact retains its original measured elapsed values.
Aggregate corrected VM steps remain 821,628 fixed and 1,121,829 shift,
against conservative bounds 11,314,080 and 12,376,800. Both plans had 15 runs,
11,520 genome-workload evaluations, and 92,160 decisions. Actual candidate
score calls were 203,809 fixed and 270,784 shift; these are observed and are
not matched across arms. Full outcomes, per-run breakdowns, paired results,
and retained losses are in `EXPERIMENT_RESULTS.md` and
`experiment-results.json`. This is a reproduction on synthetic held-out
fixtures, not independent real-world validation or a confirmatory trial.

The final suite has **60 unittest methods**. Separately, it retains 200 named
VM fixtures, 100 named dispatch fixtures, 16 RNG vectors, 27 baseline
workload records, 600 generated independent checks, and 200 actual
generated-source comparisons; these counts are not added to the unittest
method count.

An actual local Playwright session exercised Studio selectors, individual
metrics, Pareto and species charts, lineage/genome display, held-out
separation, keyboard navigation, and the empty state. The report page made a
single missing-favicon request (404); the empty page had no console errors.
No external resources were requested. This verifies one local browser
session, not cross-browser behavior or a comprehensive accessibility audit.

## Commands and observed results

```text
python -m unittest discover -v
Ran 60 tests in 6.020s
OK

python -m compileall -q software_evolution_lab tests reference
exit status 0

python reference/verify_immutable.py
All 15 files listed by docs/IMMUTABLE_SHA256.txt: OK

python reference/generate_goldens.py
golden-vm.json OK 200
golden-dispatch.json OK 100
golden-rng.json OK 16

git diff --check
exit status 0
```

The full six-environment hosted matrix is not yet available at the final
corrective commit. Verify the actual workflow and job logs before changing
A127 from Open. The existing repository description, topics, and automatic
merged-branch deletion setting were read back and preserved.

## Remaining closure checklist

- **A127 — Open:** obtain successful hosted Ubuntu/Python 3.10 and 3.13,
  Windows/Python 3.10 and 3.13, and macOS/Python 3.10 and 3.13 job results and
  logs at the corrective commit. If workflow approval or unavailable logs
  block this, retain Open and report the exact blocker.

## Changed files

- `software_evolution_lab/reporting.py`: clean validation errors for malformed
  report lineage structures.
- `tests/test_acceptance_closure.py`: independent boundary and workflow
  regressions, including scripted crossover and mutation branches.
- `docs/ACCEPTANCE_MATRIX.md`: evidence for all 131 criteria and corrected
  A094 mapping.
- `README.md`, `CHANGELOG.md`, `docs/IMPLEMENTATION_REPORT.md`,
  `docs/BENCHMARK.md`: final verification status and observations.
- `docs/FINAL_VERIFICATION_REPORT.md`: this evidence summary.
