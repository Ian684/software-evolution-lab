"""Command-line entry point for the offline laboratory."""

from __future__ import annotations

import argparse
import errno
import json
import os
import sys
from typing import Any

from . import __version__
from .core import (
    LabError,
    canonical_digest,
    dispatch,
    evolve,
    experiment,
    export_policy,
    load_dataset,
    load_json,
    validate_genome,
    validate_workload,
)
from .reporting import render, render_studio


_WINDOWS_ERROR_BROKEN_PIPE = 109
_WINDOWS_ERROR_NO_DATA = 232
_WINDOWS_FILE_TYPE_PIPE = 3


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="software-evolution-lab")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    evaluate = commands.add_parser("evaluate", help="schedule one workload with one genome")
    evaluate.add_argument("workload")
    evaluate.add_argument("genome")
    evaluate.add_argument("--format", choices=("text", "json"), default="text")
    run = commands.add_parser("run", help="run one deterministic experiment arm")
    run.add_argument("dataset")
    run.add_argument("config")
    run.add_argument("--arm", choices=("evolve", "random", "frozen"), default="evolve")
    run.add_argument("--format", choices=("text", "json", "csv", "html"), default="json")
    exp = commands.add_parser("experiment", help="compare all three arms on explicit seeds")
    exp.add_argument("dataset")
    exp.add_argument("config")
    exp.add_argument("--seeds", required=True)
    exp.add_argument("--format", choices=("text", "json", "csv", "html"), default="json")
    export = commands.add_parser("export", help="emit standalone trusted Python score source")
    export.add_argument("genome")
    champion = commands.add_parser("champion", help="extract a recorded validation champion genome")
    champion.add_argument("report")
    champion.add_argument("--arm", choices=("evolve", "random", "frozen"))
    champion.add_argument("--seed", type=int)
    champion.add_argument("--phase", type=int)
    studio = commands.add_parser("studio", help="render the offline interactive Evolution Studio")
    studio.add_argument("report")
    return parser


def _seeds(raw: str) -> list[int]:
    try:
        values = [int(value, 10) for value in raw.split(",")]
    except ValueError:
        raise LabError("--seeds must be comma-separated integers") from None
    if not values or any(value < 0 or value > (1 << 53) - 1 for value in values):
        raise LabError("--seeds must be integers in 0..9007199254740991")
    if len(set(values)) != len(values):
        raise LabError("--seeds must not contain duplicates")
    return values


def _read_genome(path: str) -> list[list[Any]]:
    return validate_genome(load_json(path))


def _champion(report: Any, arm: str | None, seed: int | None,
              phase: int | None) -> list[list[Any]]:
    if not isinstance(report, dict) or report.get("schema_version") != 1:
        raise LabError("invalid report")
    if report.get("mode") == "run":
        runs = [report]
    elif report.get("mode") == "experiment" and isinstance(report.get("runs"), list):
        runs = report["runs"]
    else:
        raise LabError("report has no recorded runs")
    candidates = [run for run in runs
                  if (arm is None or run.get("arm") == arm)
                  and (seed is None or run.get("seed") == seed)]
    if len(candidates) != 1:
        raise LabError("arm and seed must resolve to exactly one recorded run")
    run = candidates[0]
    if not isinstance(run.get("phase_champions"), list) or not run["phase_champions"]:
        raise LabError("run has no phase champions")
    index = len(run["phase_champions"]) - 1 if phase is None else phase
    if type(index) is not int or not 0 <= index < len(run["phase_champions"]):
        raise LabError("phase index is out of range")
    champion = run["phase_champions"][index]
    genome = validate_genome(champion.get("genome"))
    if canonical_digest(genome) != champion.get("digest"):
        raise LabError("champion genome digest mismatch")
    birth = next((b for b in run.get("births", [])
                  if isinstance(b, dict) and b.get("id") == champion.get("id")), None)
    if birth is None or birth.get("digest") != champion["digest"] or birth.get("genome") != genome:
        raise LabError("champion reference does not match lineage record")
    return genome


def _write(text: str) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(newline="\n")
    sys.stdout.write(text)
    sys.stdout.flush()


def _is_broken_pipe_error(exc: OSError) -> bool:
    return exc.errno == errno.EPIPE or getattr(exc, "winerror", None) in (
        _WINDOWS_ERROR_BROKEN_PIPE, _WINDOWS_ERROR_NO_DATA)


def _windows_stdout_is_pipe() -> bool:
    if os.name != "nt":
        return False
    try:
        import ctypes
        import msvcrt
        from ctypes import wintypes

        handle = msvcrt.get_osfhandle(sys.stdout.fileno())
        get_file_type = ctypes.WinDLL("kernel32", use_last_error=True).GetFileType
        get_file_type.argtypes = (wintypes.HANDLE,)
        get_file_type.restype = wintypes.DWORD
        file_type = get_file_type(handle)
    except (AttributeError, OSError, ValueError):
        return False
    return file_type == _WINDOWS_FILE_TYPE_PIPE


def _redirect_stdout_to_devnull() -> None:
    stream_fd = sys.stdout.fileno()
    null_fd = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(null_fd, stream_fd)
    finally:
        os.close(null_fd)


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    try:
        args = parser.parse_args(argv)
        if args.command == "evaluate":
            workload = validate_workload(load_json(args.workload))
            genome = _read_genome(args.genome)
            result = dispatch(workload, genome)
            output = (json.dumps(result, sort_keys=True, ensure_ascii=False,
                                 separators=(",", ":")) + "\n"
                      if args.format == "json" else
                      "\n".join(f"{key}: {value}" for key, value in result.items()) + "\n")
        elif args.command == "run":
            dataset = load_dataset(args.dataset)
            config = load_json(args.config)
            output = render(evolve(dataset, config, args.arm), args.format)
        elif args.command == "experiment":
            dataset = load_dataset(args.dataset)
            config = load_json(args.config)
            output = render(experiment(dataset, config, _seeds(args.seeds)), args.format)
        elif args.command == "export":
            output = export_policy(_read_genome(args.genome))
        elif args.command == "champion":
            output = json.dumps(_champion(load_json(args.report), args.arm, args.seed,
                                          args.phase), sort_keys=True,
                                ensure_ascii=False, separators=(",", ":")) + "\n"
        elif args.command == "studio":
            output = render_studio(load_json(args.report))
        else:
            parser.error("unknown command")
            return 2
        try:
            _write(output)
        except OSError as exc:
            windows_pipe_einval = (
                exc.errno == errno.EINVAL and
                _windows_stdout_is_pipe())
            if not _is_broken_pipe_error(exc) and not windows_pipe_einval:
                raise
            _redirect_stdout_to_devnull()
        return 0
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except LabError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
