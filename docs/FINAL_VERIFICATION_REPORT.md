# Final acceptance verification

## Outcome and scope

The Phase 3 baseline on the Phase 2 merge commit (`663957d`) passed 31
unittest methods. At Phase 3 close, the matrix covered every ID A001–A131
with **130 Verified, 0 Partial, 1 Open**. After the Windows CLI hotfix
regression was found, the current evidence status is **129 Verified,
1 Partial, 1 Open**: A119 awaits hosted Windows confirmation and A127 awaits
hosted CI. The Phase 3 corrective PR was #3; no pending or approval-gated
workflow is counted as a pass.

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

At PR commit `332a543ba7d8ec223bcdab66bdaa01a191e7bf0e`, GitHub created push
run `46911150162` and pull-request run `46911190465`. Both completed with
`action_required` and zero jobs; `gh pr checks 3` reported no checks, and
`gh run view 46911190465 --log` returned `log not found`. The documentation
follow-up push at `3ae9a49bec7e4d9419798901c9f391179cd8af66` created run
`46911360373`, which also completed with `action_required`, zero jobs, and no
logs. The Actions permissions endpoint returned HTTP 403 (`Resource not
accessible by integration`), so the specific approval gate could not be
inspected with this session. No additional permission was requested. These
are not six-job results.

The existing repository description, topics, and automatic merged-branch
deletion setting were read back and preserved.

## Remaining closure checklist

- **A127 — Open:** the six hosted Ubuntu/Python 3.10 and 3.13, Windows/Python
  3.10 and 3.13, and macOS/Python 3.10 and 3.13 jobs have no result or logs.
  The two workflow records are `action_required` with zero jobs, and the
  Actions-permissions inspection is blocked by HTTP 403. An authorized owner
  must resolve the workflow gate and inspect the resulting logs.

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

## Windows broken-pipe compatibility hotfix

The subsequent main CI run `46911982253` at
`3c99c96110b099e2bcb7e34076a8626f40379d5f` passed all four Ubuntu/macOS jobs
and failed Windows Python 3.10 and 3.13 in
`test_cli_broken_pipe_is_clean` (`returncode` was 2, expected 0). That test
captured the child stderr but did not include it in the assertion. A later
main run, `46914130324` at
`f8a18f4c122af817f93af97ab82c5d727185e473`, again failed both Windows jobs;
the supplied failure output confirms `OSError: [Errno 22] Invalid argument`
with no `winerror` attribute. The diagnostic assertion includes captured
stderr on failure.

The CLI previously treated only `BrokenPipeError` as a clean pipe closure;
other `OSError` values from stdout `reconfigure`, `write`, or `flush` returned
2. The hotfix recognizes standard `errno.EPIPE` and Windows pipe errors
`ERROR_BROKEN_PIPE` (109) and `ERROR_NO_DATA` (232). The latest correction
handles the confirmed CRT `EINVAL` only inside stdout `_write`; on Windows it
checks `GetFileType` and accepts the error only if stdout is a pipe. The test
covers `EINVAL` without `winerror`, rejects the same error when stdout is not
a pipe, and preserves failures for unrelated I/O errors and input operations.
After a confirmed pipe error, stdout's descriptor is redirected to
`os.devnull` to prevent interpreter-shutdown re-flush.

The latest correction has not been verified by hosted CI. Its push workflow
run `46915256489` at `c5afdf1bd38ee794a498d5edbcd7040e435c7704` completed
`action_required` with zero jobs; `gh pr checks 5` reports no checks. The
Actions integration permissions inspection previously returned HTTP 403, and
no additional permissions were requested. Run `46914130324` failed Windows
3.10/3.13 before this correction; all four Ubuntu/macOS jobs passed. Locally,
`python -m unittest discover -v` passed all 61 tests; `compileall`, immutable
SHA-256 verification, golden regeneration (200 VM, 100 dispatch, 16 RNG),
and `git diff --check` also passed. The six hosted environments remain
unverified.

Local final verification after the hotfix: `python -m unittest discover -v`
ran 61 tests successfully; `compileall`, immutable SHA-256 verification,
golden regeneration (200 VM, 100 dispatch, 16 RNG), and `git diff --check`
passed. No immutable fixtures or experiment evidence changed.

Hotfix branch CI runs `46913369976` (push) and `46913390199`
(pull_request) at `ee338a1e1668b6a561ab3916c72b854bc7f6a98f` were also
`action_required`, with zero jobs and no logs. The current final hotfix is on
PR #5 (`copilot/windows-broken-pipe-einval`); it remains open for owner review.
A119 is Partial and A127 Open; the matrix remains 129 Verified, one Partial,
and one Open.
