"""Validated deterministic VM, scheduler, and evolutionary experiment engine."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from contextlib import contextmanager
from contextvars import ContextVar
from fractions import Fraction
from pathlib import Path
from typing import Any, Iterable, Sequence


LIMIT = 1_000_000
MAX_INPUT = 2 * 1024 * 1024
MAX_REPORT = 16 * 1024 * 1024
MAX_INT = (1 << 53) - 1
OPS = ("const", "mov", "neg", "abs", "add", "sub", "mul", "min", "max", "div", "lt")
ARITY = {"const": 3, "mov": 3, "neg": 3, "abs": 3, "add": 4, "sub": 4,
         "mul": 4, "min": 4, "max": 4, "div": 4, "lt": 4}
BASELINES = ("fifo", "spt", "edf", "wspt", "least-slack")
PRIORITIES = ("flow", "tardiness", "cost")
ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}\Z", re.ASCII)
ROOT = Path(__file__).resolve().parents[1]


class LabError(ValueError):
    """Expected invalid-input, resource-bound, or report-validation failure."""


class _ExecutionMeter:
    """Counts actual VM calls and enforces per-run and aggregate limits."""

    def __init__(self, limit: int, aggregate: _ExecutionMeter | None = None):
        self.limit = limit
        self.aggregate = aggregate
        self.total_steps = 0
        self.steps_by_phase: dict[str, int] = {}
        self.calls_by_phase: dict[str, int] = {}

    def record(self, instructions: int, phase: str) -> None:
        if self.total_steps + instructions > self.limit:
            raise LabError(f"VM execution limit {self.limit} exceeded during {phase}")
        if (self.aggregate is not None
                and self.aggregate.total_steps + instructions > self.aggregate.limit):
            raise LabError(
                f"aggregate VM execution limit {self.aggregate.limit} exceeded during {phase}")
        self.total_steps += instructions
        self.steps_by_phase[phase] = self.steps_by_phase.get(phase, 0) + instructions
        self.calls_by_phase[phase] = self.calls_by_phase.get(phase, 0) + 1
        if self.aggregate is not None:
            self.aggregate.record(instructions, phase)


_ACTIVE_METER: ContextVar[tuple[_ExecutionMeter, str] | None] = ContextVar(
    "software_evolution_lab_execution_meter", default=None)


@contextmanager
def _meter_phase(meter: _ExecutionMeter | None, phase: str):
    if meter is None:
        yield
        return
    token = _ACTIVE_METER.set((meter, phase))
    try:
        yield
    finally:
        _ACTIVE_METER.reset(token)


def _integer(value: Any, name: str, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise LabError(f"{name} must be an integer in [{low}, {high}]")
    return value


def _keys(value: Any, required: set[str], name: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != required:
        raise LabError(f"{name} must contain exactly: {', '.join(sorted(required))}")
    return value


def _identifier(value: Any, name: str) -> str:
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise LabError(f"{name} must be an ASCII identifier")
    return value


def canonical_bytes(value: Any) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, ensure_ascii=True,
                          separators=(",", ":"), allow_nan=False).encode("ascii")
    except (TypeError, ValueError, UnicodeEncodeError) as exc:
        raise LabError(f"cannot canonicalize value: {exc}") from None


def canonical_digest(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise LabError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _bad_number(value: str) -> None:
    raise LabError(f"non-integer JSON number is not allowed: {value}")


def _walk_json(value: Any, depth: int = 0, count: list[int] | None = None) -> None:
    if count is None:
        count = [0]
    count[0] += 1
    if depth > 32:
        raise LabError("JSON nesting exceeds 32 levels")
    if count[0] > 100_000:
        raise LabError("JSON contains more than 100000 values")
    if isinstance(value, str):
        if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise LabError("unpaired surrogate is not allowed")
    elif isinstance(value, list):
        for item in value:
            _walk_json(item, depth + 1, count)
    elif isinstance(value, dict):
        for key, item in value.items():
            _walk_json(key, depth + 1, count)
            _walk_json(item, depth + 1, count)
    elif isinstance(value, int) and not isinstance(value, bool):
        if not -MAX_INT <= value <= MAX_INT:
            raise LabError("JSON integer outside signed 53-bit range")
    elif isinstance(value, float):
        raise LabError("floating point values are not allowed")


def loads_json(data: bytes | str) -> Any:
    try:
        if isinstance(data, bytes):
            text = data.decode("utf-8-sig", errors="strict")
        else:
            text = data.lstrip("\ufeff")
        value = json.loads(text, object_pairs_hook=_no_duplicates,
                           parse_float=_bad_number, parse_constant=_bad_number,
                           parse_int=lambda raw: _checked_json_integer(raw))
        _walk_json(value)
        return value
    except LabError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise LabError(f"invalid JSON input: {exc}") from None


def _checked_json_integer(raw: str) -> int:
    value = int(raw)
    if not -MAX_INT <= value <= MAX_INT:
        raise LabError("JSON integer outside signed 53-bit range")
    return value


def load_json(path: str | os.PathLike[str]) -> Any:
    try:
        file_path = Path(path)
        info = file_path.lstat()
        if not stat.S_ISREG(info.st_mode):
            raise LabError(f"input is not a regular file: {path}")
        if info.st_size > MAX_INPUT:
            raise LabError(f"input exceeds {MAX_INPUT} bytes: {path}")
        with file_path.open("rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise LabError(f"input is not a regular file: {path}")
            data = source.read(MAX_INPUT + 1)
        if len(data) > MAX_INPUT:
            raise LabError(f"input exceeds {MAX_INPUT} bytes: {path}")
        return loads_json(data)
    except LabError:
        raise
    except OSError as exc:
        raise LabError(f"cannot read {path}: {exc.strerror or exc}") from None


def validate_workload(workload: Any) -> dict[str, Any]:
    obj = _keys(workload, {"id", "jobs"}, "workload")
    _identifier(obj["id"], "workload id")
    if not isinstance(obj["jobs"], list) or not 1 <= len(obj["jobs"]) <= 32:
        raise LabError("workload jobs must contain 1..32 jobs")
    seen: set[str] = set()
    jobs = []
    for index, raw in enumerate(obj["jobs"]):
        job = _keys(raw, {"id", "release", "duration", "due", "weight"},
                    f"job {index}")
        job_id = _identifier(job["id"], "job id")
        if job_id in seen:
            raise LabError(f"duplicate job id: {job_id}")
        seen.add(job_id)
        jobs.append({
            "id": job_id,
            "release": _integer(job["release"], "release", 0, 1000),
            "duration": _integer(job["duration"], "duration", 1, 100),
            "due": _integer(job["due"], "due", 0, 5000),
            "weight": _integer(job["weight"], "weight", 1, 20),
        })
    return {"id": obj["id"], "jobs": jobs}


def _job_set_digest(workload: dict[str, Any]) -> str:
    jobs = sorted(workload["jobs"], key=lambda j: j["id"])
    return canonical_digest(jobs)


def _attribute_set_digest(workload: dict[str, Any]) -> str:
    attrs = sorted((j["release"], j["duration"], j["due"], j["weight"])
                   for j in workload["jobs"])
    return canonical_digest(attrs)


def validate_dataset(dataset: Any) -> dict[str, Any]:
    obj = _keys(dataset, {"schema_version", "id", "environments"}, "dataset")
    if _integer(obj["schema_version"], "schema_version", 1, 1) != 1:
        raise LabError("unsupported dataset schema_version")
    _identifier(obj["id"], "dataset id")
    envs = obj["environments"]
    if not isinstance(envs, list) or not 2 <= len(envs) <= 4:
        raise LabError("dataset must have 2..4 environments")
    env_ids: set[str] = set()
    workload_ids: set[str] = set()
    job_sets: set[str] = set()
    attr_sets: set[str] = set()
    normalized = []
    train_shapes: set[tuple[int, ...]] = set()
    for env_index, raw_env in enumerate(envs):
        env = _keys(raw_env, {"id", "train", "validation", "test"},
                    f"environment {env_index}")
        env_id = _identifier(env["id"], "environment id")
        if env_id in env_ids:
            raise LabError(f"duplicate environment id: {env_id}")
        env_ids.add(env_id)
        clean_env: dict[str, Any] = {"id": env_id}
        train_counts = []
        for split in ("train", "validation", "test"):
            workloads = env[split]
            if not isinstance(workloads, list) or not 1 <= len(workloads) <= 12:
                raise LabError(f"{env_id}.{split} must contain 1..12 workloads")
            clean_workloads = []
            for raw in workloads:
                workload = validate_workload(raw)
                if workload["id"] in workload_ids:
                    raise LabError(f"duplicate workload id: {workload['id']}")
                workload_ids.add(workload["id"])
                job_digest = _job_set_digest(workload)
                attr_digest = _attribute_set_digest(workload)
                if job_digest in job_sets:
                    raise LabError(f"duplicate workload job set: {workload['id']}")
                if attr_digest in attr_sets:
                    raise LabError(f"duplicate workload job attributes: {workload['id']}")
                job_sets.add(job_digest)
                attr_sets.add(attr_digest)
                clean_workloads.append(workload)
                if split == "train":
                    train_counts.append(len(workload["jobs"]))
            clean_env[split] = clean_workloads
        train_shapes.add(tuple(train_counts))
        normalized.append(clean_env)
    if len(train_shapes) != 1:
        raise LabError("all environments must have equal train workload counts and sizes")
    return {"schema_version": 1, "id": obj["id"], "environments": normalized}


def load_dataset(path: str | os.PathLike[str]) -> dict[str, Any]:
    return validate_dataset(load_json(path))


def validate_config(config: Any, environment_ids: Iterable[str] | None = None) -> dict[str, Any]:
    obj = _keys(config, {"schema_version", "seed", "population", "generations",
                         "elite", "max_vm_steps", "phases"}, "config")
    _integer(obj["schema_version"], "schema_version", 1, 1)
    seed = _integer(obj["seed"], "seed", 0, MAX_INT)
    population = _integer(obj["population"], "population", 8, 64)
    generations = _integer(obj["generations"], "generations", 2, 60)
    elite = _integer(obj["elite"], "elite", 1, population - 2)
    cap = _integer(obj["max_vm_steps"], "max_vm_steps", 1, 100_000_000)
    phases = obj["phases"]
    known_environments = None if environment_ids is None else set(environment_ids)
    if not isinstance(phases, list) or not 1 <= len(phases) <= 4:
        raise LabError("phases must contain 1..4 entries")
    clean_phases = []
    total = 0
    for index, raw in enumerate(phases):
        phase = _keys(raw, {"environment", "generations", "priority"}, f"phase {index}")
        environment = _identifier(phase["environment"], "phase environment")
        if known_environments is not None and environment not in known_environments:
            raise LabError(f"unknown phase environment: {environment}")
        count = _integer(phase["generations"], "phase generations", 1, 60)
        priority = phase["priority"]
        if priority not in PRIORITIES:
            raise LabError(f"unknown phase priority: {priority}")
        total += count
        clean_phases.append({"environment": environment, "generations": count,
                             "priority": priority})
    if total != generations:
        raise LabError("phase generation totals must equal config.generations")
    return {"schema_version": 1, "seed": seed, "population": population,
            "generations": generations, "elite": elite, "max_vm_steps": cap,
            "phases": clean_phases}


def load_config(path: str | os.PathLike[str],
                environment_ids: Iterable[str] | None = None) -> dict[str, Any]:
    return validate_config(load_json(path), environment_ids)


def validate_genome(genome: Any) -> list[list[Any]]:
    if not isinstance(genome, list) or not 1 <= len(genome) <= 24:
        raise LabError("genome must contain 1..24 instructions")
    clean = []
    for index, instruction in enumerate(genome):
        if not isinstance(instruction, list) or not instruction:
            raise LabError(f"instruction {index} must be a nonempty array")
        op = instruction[0]
        if not isinstance(op, str) or op not in ARITY:
            raise LabError(f"unknown opcode at instruction {index}")
        if len(instruction) != ARITY[op]:
            raise LabError(f"invalid arity for {op} at instruction {index}")
        values = list(instruction)
        _integer(values[1], "destination register", 0, 11)
        if op == "const":
            _integer(values[2], "constant", -1000, 1000)
        else:
            for arg in values[2:]:
                _integer(arg, "source register", 0, 11)
        clean.append(values)
    return clean


def _clamp(value: int) -> int:
    return min(LIMIT, max(-LIMIT, value))


def _trunc_div(a: int, b: int) -> int:
    if not b:
        return 0
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def execute(genome: Any, features: Sequence[int]) -> tuple[int, int]:
    program = validate_genome(genome)
    if not isinstance(features, (list, tuple)) or len(features) != 8:
        raise LabError("features must contain exactly eight integers")
    registers = [_clamp(_integer(v, "feature", -MAX_INT, MAX_INT))
                 for v in features] + [0] * 4
    active = _ACTIVE_METER.get()
    if active is not None:
        active[0].record(len(program), active[1])
    for instruction in program:
        op, destination, *args = instruction
        if op == "const":
            value = args[0]
        elif op in ("mov", "neg", "abs"):
            a = registers[args[0]]
            value = a if op == "mov" else (-a if op == "neg" else abs(a))
        else:
            a, b = registers[args[0]], registers[args[1]]
            if op == "add":
                value = a + b
            elif op == "sub":
                value = a - b
            elif op == "mul":
                value = a * b
            elif op == "min":
                value = min(a, b)
            elif op == "max":
                value = max(a, b)
            elif op == "div":
                value = _trunc_div(a, b)
            else:
                value = int(a < b)
        registers[destination] = _clamp(value)
    return registers[0], len(program)


def _features(job: dict[str, Any], now: int, ready_count: int) -> list[int]:
    return [now - job["release"], job["duration"],
            job["due"] - now - job["duration"], job["weight"], ready_count,
            now, job["release"], job["due"]]


def _dispatch(workload: dict[str, Any], genome: list[list[Any]] | None,
              baseline_name: str | None, meter: _ExecutionMeter | None = None,
              phase: str = "training") -> dict[str, Any]:
    clean = validate_workload(workload)
    pending = {j["id"]: j for j in clean["jobs"]}
    now = 0
    flow = tardiness = late = evaluations = vm_steps = 0
    schedule = []
    while pending:
        ready = [job for job in pending.values() if job["release"] <= now]
        if not ready:
            now = min(job["release"] for job in pending.values())
            ready = [job for job in pending.values() if job["release"] <= now]
        evaluations += len(ready)
        scores: dict[str, int] = {}
        if genome is not None:
            for job in ready:
                with _meter_phase(meter, phase):
                    score, steps = execute(genome, _features(job, now, len(ready)))
                scores[job["id"]] = score
                vm_steps += steps
            chosen = min(ready, key=lambda job: (-scores[job["id"]], job["id"]))
            score_value: int | None = scores[chosen["id"]]
        else:
            def key(job: dict[str, Any]) -> tuple[Any, str]:
                if baseline_name == "fifo":
                    primary: Any = job["release"]
                elif baseline_name == "spt":
                    primary = job["duration"]
                elif baseline_name == "edf":
                    primary = job["due"]
                elif baseline_name == "wspt":
                    primary = -Fraction(job["weight"], job["duration"])
                else:
                    primary = job["due"] - now - job["duration"]
                return primary, job["id"]
            chosen = min(ready, key=key)
            score_value = None
        end = now + chosen["duration"]
        schedule.append({"id": chosen["id"], "start": now, "end": end,
                         "score": score_value})
        flow += chosen["weight"] * (end - chosen["release"])
        tardiness += chosen["weight"] * max(0, end - chosen["due"])
        late += int(end > chosen["due"])
        now = end
        del pending[chosen["id"]]
    return {"schedule": schedule, "flow": flow, "tardiness": tardiness,
            "makespan": now, "late_jobs": late,
            "vm_steps": vm_steps if genome is not None else None,
            "decisions": len(schedule), "evaluations": evaluations}


def dispatch(workload: Any, genome: Any) -> dict[str, Any]:
    return _dispatch(workload, validate_genome(genome), None)


def baseline(workload: Any, name: str) -> dict[str, Any]:
    if name not in BASELINES:
        raise LabError(f"unknown baseline: {name}")
    return _dispatch(workload, None, name)


class Stream:
    """Counter-mode SHA-256 stream with rejection-sampled bounded draws."""

    def __init__(self, seed: int, label: str):
        self.seed = _integer(seed, "seed", 0, MAX_INT)
        self.label = _identifier(label, "random stream label")
        self.counter = 0

    def randbelow(self, n: int) -> int:
        _integer(n, "randbelow span", 1, 1 << 63)
        ceiling = (1 << 256) - ((1 << 256) % n)
        while True:
            material = f"sel-v1|{self.seed}|{self.label}|{self.counter}".encode("ascii")
            self.counter += 1
            value = int.from_bytes(hashlib.sha256(material).digest(), "big")
            if value < ceiling:
                return value % n

    def shuffle(self, values: list[Any]) -> None:
        for index in range(len(values) - 1, 0, -1):
            other = self.randbelow(index + 1)
            values[index], values[other] = values[other], values[index]


def _random_instruction(stream: Stream) -> list[Any]:
    op = OPS[stream.randbelow(len(OPS))]
    destination = stream.randbelow(12)
    if op == "const":
        return [op, destination, stream.randbelow(41) - 20]
    count = 1 if op in ("mov", "neg", "abs") else 2
    return [op, destination] + [stream.randbelow(12) for _ in range(count)]


SEED_GENOMES = [
    [["mov", 0, 6], ["neg", 0, 0]],
    [["neg", 0, 1]],
    [["neg", 0, 7]],
    [["neg", 0, 2]],
    [["mov", 0, 3]],
]


def _random_genome(stream: Stream) -> list[list[Any]]:
    return [_random_instruction(stream) for _ in range(1 + stream.randbelow(8))]


def _initial_population(seed: int, population: int) -> list[dict[str, Any]]:
    rng = Stream(seed, "init")
    genomes = [json.loads(json.dumps(g)) for g in SEED_GENOMES]
    genomes.extend(_random_genome(rng) for _ in range(population - len(genomes)))
    return [{"id": i, "genome": genome, "digest": canonical_digest(genome)}
            for i, genome in enumerate(genomes)]


def _dominates(left: Sequence[int], right: Sequence[int]) -> bool:
    return all(a <= b for a, b in zip(left, right)) and any(
        a < b for a, b in zip(left, right))


def pareto_fronts(vectors: Sequence[Sequence[int]]) -> list[list[int]]:
    count = len(vectors)
    remaining = set(range(count))
    fronts: list[list[int]] = []
    while remaining:
        front = [i for i in range(count)
                 if i in remaining and not any(
                     _dominates(vectors[j], vectors[i]) for j in remaining if j != i)]
        if not front:
            raise LabError("Pareto ranking failed to make progress")
        fronts.append(front)
        remaining.difference_update(front)
    return fronts


def _probes() -> list[list[int]]:
    return load_json(ROOT / "examples" / "probes.json")


def _signature_from_scores(scores: Sequence[int]) -> tuple[str, str]:
    signature = "".join("-" if a < b else "+" if a > b else "0"
                        for a, b in zip(scores, scores[1:]))
    return signature, hashlib.sha256(signature.encode("ascii")).hexdigest()


def species_signature(genome: Any, probes: Sequence[Sequence[int]] | None = None
                      ) -> tuple[str, str]:
    program = validate_genome(genome)
    samples = _probes() if probes is None else probes
    if len(samples) != 12 or any(len(row) != 8 for row in samples):
        raise LabError("species probes must be twelve eight-feature vectors")
    scores = [execute(program, row)[0] for row in samples]
    return _signature_from_scores(scores)


def _priority_key(individual: dict[str, Any], priority: str) -> tuple[Any, ...]:
    objectives = individual["objectives"]
    flow, tardiness, steps, size = objectives
    first, second = ((flow, tardiness) if priority == "flow" else
                     (tardiness, flow) if priority == "tardiness" else (steps, flow))
    third = steps if priority != "cost" else tardiness
    return individual["rank"], first, second, third, size, individual["id"]


def _rank_population(population: list[dict[str, Any]], priority: str) -> list[dict[str, Any]]:
    fronts = pareto_fronts([item["objectives"] for item in population])
    for rank, front in enumerate(fronts):
        for index in front:
            population[index]["rank"] = rank
    return sorted(population, key=lambda item: _priority_key(item, priority))


def _species_diverse_order(ordered: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    representatives = []
    remainder = []
    for item in ordered:
        if item["species"] not in seen:
            seen.add(item["species"])
            representatives.append(item)
        else:
            remainder.append(item)
    return representatives + remainder


def _tournament(order: list[dict[str, Any]], rng: Stream) -> dict[str, Any]:
    left = order[rng.randbelow(len(order))]
    right = order[rng.randbelow(len(order))]
    positions = {item["id"]: index for index, item in enumerate(order)}
    return left if positions[left["id"]] <= positions[right["id"]] else right


def _mutate(genome: list[list[Any]], rng: Stream) -> tuple[list[list[Any]], str, str]:
    requested = ("replace", "insert", "delete", "point")[rng.randbelow(4)]
    result = json.loads(json.dumps(genome))
    effective = requested
    if requested == "replace":
        index = rng.randbelow(len(result))
        result[index] = _random_instruction(rng)
    elif requested == "insert":
        if len(result) == 24:
            effective = "replace"
            index = rng.randbelow(len(result))
            result[index] = _random_instruction(rng)
        else:
            index = rng.randbelow(len(result) + 1)
            result.insert(index, _random_instruction(rng))
    elif requested == "delete":
        if len(result) == 1:
            effective = "replace"
            index = rng.randbelow(len(result))
            result[index] = _random_instruction(rng)
        else:
            del result[rng.randbelow(len(result))]
    else:
        instruction = result[rng.randbelow(len(result))]
        operand = 1 + rng.randbelow(len(instruction) - 1)
        if instruction[0] == "const" and operand == 2:
            instruction[operand] = rng.randbelow(41) - 20
        else:
            instruction[operand] = rng.randbelow(12)
    return validate_genome(result), requested, effective


def _child(first: dict[str, Any], order: list[dict[str, Any]], rng: Stream,
           birth_id: int, generation: int) -> dict[str, Any]:
    crossover = rng.randbelow(100) < 35
    parents = [first]
    if crossover:
        second = _tournament(order, rng)
        parents.append(second)
        cut_a = rng.randbelow(len(first["genome"]) + 1)
        cut_b = rng.randbelow(len(second["genome"]) + 1)
        genome = first["genome"][:cut_a] + second["genome"][cut_b:]
        genome = genome[:24] or [first["genome"][0][:]]
    else:
        genome = json.loads(json.dumps(first["genome"]))
    mutated, requested, effective = _mutate(genome, rng)
    return {"id": birth_id, "genome": mutated, "digest": canonical_digest(mutated),
            "parents": [parent["id"] for parent in parents],
            "born_generation": generation, "operator": requested,
            "effective_operator": effective, "crossover": crossover}


def _evaluate_genome(genome: list[list[Any]], workloads: Sequence[dict[str, Any]],
                     meter: _ExecutionMeter | None = None
                     ) -> tuple[list[int], int, int, int, int]:
    flow = tardiness = steps = decisions = candidate_evaluations = 0
    for workload in workloads:
        result = _dispatch(workload, genome, None, meter, "training")
        flow += result["flow"]
        tardiness += result["tardiness"]
        steps += result["vm_steps"] or 0
        decisions += result["decisions"]
        candidate_evaluations += result["evaluations"]
    return ([flow, tardiness, steps, len(genome)], steps, len(workloads),
            decisions, candidate_evaluations)


def _phase_index(generation: int, phases: Sequence[dict[str, Any]]) -> int:
    offset = 0
    for index, phase in enumerate(phases):
        if generation < offset + phase["generations"]:
            return index
        offset += phase["generations"]
    raise LabError("generation does not belong to a phase")


def _candidate_evaluation_bound(workloads: Sequence[dict[str, Any]]) -> int:
    return sum(len(workload["jobs"]) * (len(workload["jobs"]) + 1) // 2
               for workload in workloads)


def _work_bound_details(dataset: dict[str, Any], config: dict[str, Any]) -> dict[str, int]:
    environments = {environment["id"]: environment
                    for environment in dataset["environments"]}
    population = config["population"]
    training_candidate_bound = 0
    for phase in config["phases"]:
        environment = environments[phase["environment"]]
        training_candidate_bound += (
            phase["generations"] * population
            * _candidate_evaluation_bound(environment["train"]))
    probe_calls = config["generations"] * population * 12
    validation_candidate_bound = sum(
        population * _candidate_evaluation_bound(
            environments[phase["environment"]]["validation"])
        for phase in config["phases"])
    held_out_candidate_bound = (
        len(config["phases"])
        * sum(_candidate_evaluation_bound(environment["test"])
              for environment in dataset["environments"]))
    training_steps = training_candidate_bound * 24
    probe_steps = probe_calls * 24
    validation_steps = validation_candidate_bound * 24
    held_out_steps = held_out_candidate_bound * 24
    return {
        "training_candidate_evaluation_bound": training_candidate_bound,
        "training_vm_step_bound": training_steps,
        "probe_call_bound": probe_calls,
        "probe_vm_step_bound": probe_steps,
        "validation_candidate_evaluation_bound": validation_candidate_bound,
        "validation_vm_step_bound": validation_steps,
        "held_out_candidate_evaluation_bound": held_out_candidate_bound,
        "held_out_vm_step_bound": held_out_steps,
        "total_vm_step_bound": (training_steps + probe_steps
                                + validation_steps + held_out_steps),
    }


def _work_bound(dataset: dict[str, Any], config: dict[str, Any]) -> int:
    return _work_bound_details(dataset, config)["total_vm_step_bound"]


def _check_bound(dataset: dict[str, Any], config: dict[str, Any]) -> int:
    bound = _work_bound(dataset, config)
    if bound > config["max_vm_steps"]:
        raise LabError(f"conservative preflight bound {bound} exceeds max_vm_steps "
                       f"{config['max_vm_steps']}")
    return bound


def _run_arm(dataset: dict[str, Any], config: dict[str, Any], arm: str,
             defer_heldout: bool = True,
             meter: _ExecutionMeter | None = None) -> dict[str, Any]:
    if arm not in ("evolve", "random", "frozen"):
        raise LabError(f"unknown arm: {arm}")
    config = validate_config(config, [e["id"] for e in dataset["environments"]])
    _check_bound(dataset, config)
    if meter is None:
        meter = _ExecutionMeter(config["max_vm_steps"])
    population = _initial_population(config["seed"], config["population"])
    births = [{"id": p["id"], "parents": [], "genome": p["genome"],
               "digest": p["digest"], "born_generation": 0, "operator": "init",
               "effective_operator": "init", "crossover": False} for p in population]
    rng = Stream(config["seed"], "evolve")
    random_rng = Stream(config["seed"], "random")
    generations = []
    validation_records = []
    phase_champions = []
    total_steps = 0
    train_candidate_evaluations = 0
    train_candidate_evaluation_bound = 0
    train_genome_workload_evaluations = 0
    train_decisions = 0
    validation_genome_workload_evaluations = 0
    validation_candidate_evaluations = 0
    validation_candidate_evaluation_bound = 0
    validation_decisions = 0
    species_previous: set[str] = set()
    generation_offset = 0
    last_phase_validation: dict[int, list[dict[str, Any]]] = {}
    for phase_number, phase in enumerate(config["phases"]):
        env = next(e for e in dataset["environments"] if e["id"] == phase["environment"])
        for local_index in range(phase["generations"]):
            generation = generation_offset + local_index
            train = env["train"]
            scored = []
            generation_train_steps = 0
            generation_probe_steps = 0
            generation_candidate_evaluations = 0
            generation_genome_workload_evaluations = 0
            generation_decisions = 0
            generation_candidate_evaluation_bound = 0
            for organism in population:
                (objectives, steps, workload_evaluations, decisions,
                 candidate_evaluations) = _evaluate_genome(
                    organism["genome"], train, meter)
                generation_train_steps += steps
                generation_candidate_evaluations += candidate_evaluations
                generation_genome_workload_evaluations += workload_evaluations
                generation_decisions += decisions
                generation_candidate_evaluation_bound += _candidate_evaluation_bound(train)
                probe_scores = []
                for probe in _probes():
                    with _meter_phase(meter, "probes"):
                        score, steps = execute(organism["genome"], probe)
                    probe_scores.append(score)
                    generation_probe_steps += steps
                signature, species = _signature_from_scores(probe_scores)
                scored.append({**organism, "objectives": objectives,
                               "signature": signature, "species": species})
            fronts = _rank_population(scored, phase["priority"])
            diversity_order = _species_diverse_order(fronts)
            generation_steps = generation_train_steps + generation_probe_steps
            total_steps += generation_steps
            train_candidate_evaluations += generation_candidate_evaluations
            train_candidate_evaluation_bound += generation_candidate_evaluation_bound
            train_genome_workload_evaluations += generation_genome_workload_evaluations
            train_decisions += generation_decisions
            species_counts: dict[str, int] = {}
            for item in scored:
                species_counts[item["species"]] = species_counts.get(item["species"], 0) + 1
            species_now = set(species_counts)
            historical_species = set().union(*(set(g["species_counts"])
                                               for g in generations)) if generations else set()
            species_events = {
                "born": sorted(species_now - species_previous - historical_species),
                "extinct": sorted(species_previous - species_now),
                "reappeared": sorted(species_now & historical_species - species_previous),
            }
            species_previous = species_now
            generation_record = {
                "index": generation, "phase": phase_number,
                "environment": phase["environment"],
                "individuals": [{"id": item["id"], "digest": item["digest"],
                                 "objectives": item["objectives"], "rank": item["rank"],
                                 "signature": item["signature"], "species": item["species"],
                                 "genome": item["genome"]} for item in scored],
                "species_counts": dict(sorted(species_counts.items())),
                "species_events": species_events, "species_count": len(species_counts),
                "distinct_genomes": len({item["digest"] for item in scored}),
                "front_size": len(next(front for front in pareto_fronts(
                    [item["objectives"] for item in scored]))),
                "summary": _population_summary(scored),
                "vm_steps": generation_steps, "cumulative_vm_steps": total_steps,
                "train_vm_steps": generation_train_steps,
                "probe_vm_steps": generation_probe_steps,
                "train_genome_workload_evaluations": generation_genome_workload_evaluations,
                "train_decisions": generation_decisions,
                "train_candidate_evaluations": generation_candidate_evaluations,
                "train_candidate_evaluation_bound": generation_candidate_evaluation_bound,
                "probe_vm_calls": len(population) * 12,
                "validation_vm_steps": 0,
                "validation_genome_workload_evaluations": 0,
                "validation_decisions": 0,
                "validation_candidate_evaluations": 0,
                "validation_candidate_evaluation_bound": 0,
            }
            generations.append(generation_record)
            is_phase_end = local_index == phase["generations"] - 1
            if is_phase_end:
                validation_individuals = []
                phase_validation_steps = 0
                phase_validation_workload_evaluations = 0
                phase_validation_decisions = 0
                phase_validation_candidate_evaluations = 0
                phase_validation_candidate_evaluation_bound = 0
                for organism in scored:
                    val_flow = val_tardiness = val_steps = 0
                    for workload in env["validation"]:
                        result = _dispatch(workload, organism["genome"], None,
                                            meter, "validation")
                        val_flow += result["flow"]
                        val_tardiness += result["tardiness"]
                        val_steps += result["vm_steps"] or 0
                        phase_validation_workload_evaluations += 1
                        phase_validation_decisions += result["decisions"]
                        phase_validation_candidate_evaluations += result["evaluations"]
                        phase_validation_candidate_evaluation_bound += (
                            len(workload["jobs"]) * (len(workload["jobs"]) + 1) // 2)
                    total_steps += val_steps
                    phase_validation_steps += val_steps
                    validation_individuals.append({
                        "id": organism["id"], "digest": organism["digest"],
                        "genome": organism["genome"], "flow": val_flow,
                        "tardiness": val_tardiness, "vm_steps": val_steps,
                        "size": len(organism["genome"])})
                validation_records.extend(
                    {"phase": phase_number, "environment": phase["environment"], **item}
                    for item in validation_individuals)
                val_order = sorted(validation_individuals,
                                   key=lambda item: _validation_key(item, phase["priority"]))
                champion = val_order[0]
                phase_champions.append({
                    "phase": phase_number, "environment": phase["environment"],
                    "priority": phase["priority"], "id": champion["id"],
                    "digest": champion["digest"], "genome": champion["genome"],
                    "validation": {k: champion[k] for k in ("flow", "tardiness", "vm_steps", "size")},
                })
                generation_record["validation_vm_steps"] = phase_validation_steps
                generation_record["validation_genome_workload_evaluations"] = (
                    phase_validation_workload_evaluations)
                generation_record["validation_decisions"] = phase_validation_decisions
                generation_record["validation_candidate_evaluations"] = (
                    phase_validation_candidate_evaluations)
                generation_record["validation_candidate_evaluation_bound"] = (
                    phase_validation_candidate_evaluation_bound)
                generation_record["cumulative_vm_steps"] = total_steps
                validation_genome_workload_evaluations += phase_validation_workload_evaluations
                validation_decisions += phase_validation_decisions
                validation_candidate_evaluations += phase_validation_candidate_evaluations
                validation_candidate_evaluation_bound += (
                    phase_validation_candidate_evaluation_bound)
                last_phase_validation[phase_number] = validation_individuals
            if generation < config["generations"] - 1:
                if arm == "evolve":
                    ordered = _rank_population(scored, phase["priority"])
                    diverse = _species_diverse_order(ordered)
                    next_population = [dict(id=item["id"],
                                            genome=json.loads(json.dumps(item["genome"])),
                                            digest=item["digest"])
                                       for item in ordered[:config["elite"]]]
                    while len(next_population) < config["population"]:
                        first = _tournament(diverse, rng)
                        child = _child(first, diverse, rng, len(births), generation + 1)
                        births.append(child)
                        next_population.append({"id": child["id"], "genome": child["genome"],
                                                "digest": child["digest"]})
                    population = sorted(next_population, key=lambda item: item["id"])
                elif arm == "random":
                    next_population = []
                    for _ in range(config["population"]):
                        genome = _random_genome(random_rng)
                        birth = {"id": len(births), "parents": [], "genome": genome,
                                 "digest": canonical_digest(genome),
                                 "born_generation": generation + 1, "operator": "random",
                                 "effective_operator": "random", "crossover": False}
                        births.append(birth)
                        next_population.append({"id": birth["id"], "genome": genome,
                                                "digest": birth["digest"]})
                    population = next_population
                else:
                    population = [{"id": item["id"],
                                   "genome": json.loads(json.dumps(item["genome"])),
                                   "digest": item["digest"]} for item in scored]
        generation_offset += phase["generations"]
    report = {
        "schema_version": 1, "mode": "run", "dataset_digest": canonical_digest(dataset),
        "config_digest": canonical_digest(config), "config": config,
        "seed": config["seed"], "arm": arm, "environments": [e["id"] for e in dataset["environments"]],
        "births": births, "generations": generations,
        "validation": validation_records, "phase_champions": phase_champions,
        "held_out": [], "baselines": {}, "train_candidate_evaluations": train_candidate_evaluations,
        "train_candidate_evaluation_bound": train_candidate_evaluation_bound,
        "train_genome_workload_evaluations": train_genome_workload_evaluations,
        "train_decisions": train_decisions,
        "validation_genome_workload_evaluations": validation_genome_workload_evaluations,
        "validation_decisions": validation_decisions,
        "validation_candidate_evaluations": validation_candidate_evaluations,
        "validation_candidate_evaluation_bound": validation_candidate_evaluation_bound,
        "held_out_genome_workload_evaluations": 0,
        "held_out_decisions": 0,
        "held_out_candidate_evaluations": 0,
        "held_out_candidate_evaluation_bound": 0,
        "total_vm_steps": meter.total_steps,
        "vm_steps_by_phase": dict(sorted(meter.steps_by_phase.items())),
        "vm_calls_by_phase": dict(sorted(meter.calls_by_phase.items())),
        "limits": {"max_vm_steps": config["max_vm_steps"],
                   **_work_bound_details(dataset, config)},
        "train_vm_steps": sum(g["train_vm_steps"] for g in generations),
        "probe_vm_steps": sum(g["probe_vm_steps"] for g in generations),
        "probe_vm_calls": sum(g["probe_vm_calls"] for g in generations),
        "validation_vm_steps": sum(item["vm_steps"] for item in validation_records),
        "held_out_vm_steps": 0,
    }
    if not defer_heldout:
        report["held_out"] = _evaluate_champions(dataset, phase_champions, meter)
        report["baselines"] = _baseline_reports(dataset)
        _set_held_out_counters(report)
        _update_meter_report(report, meter)
    if len(canonical_bytes(report)) + 1 > MAX_REPORT:
        raise LabError("report exceeds 16 MiB limit")
    return report


def _population_summary(population: list[dict[str, Any]]) -> dict[str, Any]:
    def median(values: list[int]) -> dict[str, int]:
        values = sorted(values)
        middle = len(values) // 2
        if len(values) % 2:
            return {"numerator": values[middle], "denominator": 1}
        return {"numerator": values[middle - 1] + values[middle], "denominator": 2}
    return {
        "best_flow": min(i["objectives"][0] for i in population),
        "median_flow": median([i["objectives"][0] for i in population]),
        "best_tardiness": min(i["objectives"][1] for i in population),
        "median_tardiness": median([i["objectives"][1] for i in population]),
        "best_steps": min(i["objectives"][2] for i in population),
        "median_steps": median([i["objectives"][2] for i in population]),
    }


def _validation_key(item: dict[str, Any], priority: str) -> tuple[Any, ...]:
    if priority == "flow":
        return item["flow"], item["tardiness"], item["vm_steps"], item["size"], item["id"]
    if priority == "tardiness":
        return item["tardiness"], item["flow"], item["vm_steps"], item["size"], item["id"]
    return item["vm_steps"], item["flow"], item["tardiness"], item["size"], item["id"]


def _evaluate_champions(dataset: dict[str, Any],
                        champions: Sequence[dict[str, Any]],
                        meter: _ExecutionMeter | None = None) -> list[dict[str, Any]]:
    results = []
    for champion in champions:
        for env in dataset["environments"]:
            for workload in env["test"]:
                results.append({"phase": champion["phase"], "champion_id": champion["id"],
                                "digest": champion["digest"], "environment": env["id"],
                                "workload": workload["id"],
                                "result": _dispatch(workload, champion["genome"], None,
                                                    meter, "held_out")})
    return results


def _set_held_out_counters(report: dict[str, Any]) -> None:
    results = [record["result"] for record in report["held_out"]]
    report["held_out_genome_workload_evaluations"] = len(results)
    report["held_out_decisions"] = sum(result["decisions"] for result in results)
    report["held_out_candidate_evaluations"] = sum(
        result["evaluations"] for result in results)
    report["held_out_candidate_evaluation_bound"] = sum(
        result["decisions"] * (result["decisions"] + 1) // 2 for result in results)
    report["held_out_vm_steps"] = sum(result["vm_steps"] or 0 for result in results)


def _update_meter_report(report: dict[str, Any], meter: _ExecutionMeter) -> None:
    report["total_vm_steps"] = meter.total_steps
    report["vm_steps_by_phase"] = dict(sorted(meter.steps_by_phase.items()))
    report["vm_calls_by_phase"] = dict(sorted(meter.calls_by_phase.items()))


def _baseline_reports(dataset: dict[str, Any]) -> dict[str, Any]:
    reports = {}
    for name in BASELINES:
        reports[name] = {
            env["id"]: {
                split: [{"workload": workload["id"], "result": baseline(workload, name)}
                        for workload in env[split]]
                for split in ("train", "validation", "test")
            }
            for env in dataset["environments"]
        }
    return reports


def evolve(dataset: Any, config: Any, arm: str = "evolve") -> dict[str, Any]:
    data = validate_dataset(dataset)
    clean_config = validate_config(config, [e["id"] for e in data["environments"]])
    meter = _ExecutionMeter(clean_config["max_vm_steps"])
    report = _run_arm(data, clean_config, arm, defer_heldout=True, meter=meter)
    report["held_out"] = _evaluate_champions(data, report["phase_champions"], meter)
    report["baselines"] = _baseline_reports(data)
    _set_held_out_counters(report)
    _update_meter_report(report, meter)
    if len(canonical_bytes(report)) + 1 > MAX_REPORT:
        raise LabError("run report exceeds 16 MiB limit")
    return report


def experiment(dataset: Any, config: Any, seeds: Sequence[int]) -> dict[str, Any]:
    data = validate_dataset(dataset)
    base_config = validate_config(config, [e["id"] for e in data["environments"]])
    if not isinstance(seeds, (list, tuple)) or not 1 <= len(seeds) <= 10:
        raise LabError("seeds must contain 1..10 distinct integers")
    clean_seeds = [_integer(seed, "seed", 0, MAX_INT) for seed in seeds]
    if len(set(clean_seeds)) != len(clean_seeds):
        raise LabError("seeds must be distinct")
    per_run_bound = _work_bound(data, base_config)
    total_bound = per_run_bound * len(clean_seeds) * 3
    if total_bound > 100_000_000:
        raise LabError(f"experiment preflight bound {total_bound} exceeds 100000000 steps")
    aggregate_meter = _ExecutionMeter(100_000_000)
    runs = []
    meters = []
    for seed in clean_seeds:
        config_for_seed = dict(base_config, seed=seed)
        for arm in ("evolve", "random", "frozen"):
            meter = _ExecutionMeter(config_for_seed["max_vm_steps"], aggregate_meter)
            runs.append(_run_arm(data, config_for_seed, arm, defer_heldout=True,
                                 meter=meter))
            meters.append(meter)
    # Held-out work begins only after every arm/seed has completed training and validation.
    for run, meter in zip(runs, meters):
        run["held_out"] = _evaluate_champions(data, run["phase_champions"], meter)
        run["baselines"] = _baseline_reports(data)
        _set_held_out_counters(run)
        _update_meter_report(run, meter)
        if len(canonical_bytes(run)) + 1 > MAX_REPORT:
            raise LabError("run report exceeds 16 MiB limit")
    report = {
        "schema_version": 1, "mode": "experiment",
        "dataset_digest": canonical_digest(data), "config_digest": canonical_digest(base_config),
        "config": base_config, "seeds": clean_seeds,
        "arms": ["evolve", "random", "frozen"], "runs": runs,
        "environments": [e["id"] for e in data["environments"]],
        "paired": _paired_results(runs, clean_seeds),
        "paired_summary": _paired_summary(_paired_results(runs, clean_seeds)),
        "total_vm_steps": aggregate_meter.total_steps,
        "limits": {"aggregate_preflight_bound": total_bound, "aggregate_cap": 100_000_000},
        "vm_steps_by_phase": dict(sorted(aggregate_meter.steps_by_phase.items())),
        "vm_calls_by_phase": dict(sorted(aggregate_meter.calls_by_phase.items())),
    }
    aggregate_counters = (
        "train_genome_workload_evaluations", "train_decisions",
        "train_candidate_evaluations", "train_candidate_evaluation_bound",
        "validation_genome_workload_evaluations", "validation_decisions",
        "validation_candidate_evaluations", "validation_candidate_evaluation_bound",
        "held_out_genome_workload_evaluations", "held_out_decisions",
        "held_out_candidate_evaluations", "held_out_candidate_evaluation_bound",
        "train_vm_steps", "probe_vm_calls", "probe_vm_steps",
        "validation_vm_steps", "held_out_vm_steps",
    )
    report.update({field: sum(run[field] for run in runs)
                   for field in aggregate_counters})
    if len(canonical_bytes(report)) + 1 > MAX_REPORT:
        raise LabError("experiment report exceeds 16 MiB limit")
    return report


def _paired_results(runs: list[dict[str, Any]], seeds: list[int]) -> list[dict[str, Any]]:
    index = {(run["seed"], run["arm"]): run for run in runs}
    output = []
    for seed in seeds:
        evolved = index[(seed, "evolve")]
        final_phase = len(evolved["phase_champions"]) - 1
        for env in evolved["environments"]:
            metrics: dict[str, dict[str, int]] = {}
            for arm in ("evolve", "random", "frozen"):
                run = index[(seed, arm)]
                champion = run["phase_champions"][-1]
                results = [record["result"] for record in run["held_out"]
                           if record["phase"] == final_phase and record["environment"] == env]
                metrics[arm] = {"flow": sum(r["flow"] for r in results),
                                "tardiness": sum(r["tardiness"] for r in results)}
            baseline_values: dict[str, dict[str, int]] = {}
            for name in BASELINES:
                results = [record["result"] for record in
                           evolved["baselines"][name][env]["test"]]
                baseline_values[name] = {
                    "flow": sum(r["flow"] for r in results),
                    "tardiness": sum(r["tardiness"] for r in results),
                }
            comparisons = {}
            for name, reference in {**metrics, **{
                    f"baseline:{key}": value for key, value in baseline_values.items()
            }}.items():
                if name == "evolve":
                    continue
                flow_delta = metrics["evolve"]["flow"] - reference["flow"]
                tardy_delta = metrics["evolve"]["tardiness"] - reference["tardiness"]
                comparisons[name] = {
                    "flow_delta": flow_delta, "tardiness_delta": tardy_delta,
                    "flow_outcome": _outcome(flow_delta),
                    "tardiness_outcome": _outcome(tardy_delta),
                }
            output.append({"seed": seed, "environment": env, "metrics": metrics,
                           "native_baselines": baseline_values,
                           "comparisons": comparisons})
    return output


def _outcome(delta: int) -> str:
    return "win" if delta < 0 else "loss" if delta > 0 else "tie"


def _median_rational(values: Sequence[int]) -> dict[str, int]:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return {"numerator": ordered[middle], "denominator": 1}
    return {"numerator": ordered[middle - 1] + ordered[middle], "denominator": 2}


def _paired_summary(rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        for comparator, comparison in row["comparisons"].items():
            groups.setdefault((row["environment"], comparator), []).append(comparison)
    summaries = []
    for (environment, comparator), values in sorted(groups.items()):
        summary = {"environment": environment, "comparator": comparator}
        for metric in ("flow", "tardiness"):
            deltas = [row[f"{metric}_delta"] for row in values]
            summary[f"{metric}_median_delta"] = _median_rational(deltas)
            summary[f"{metric}_wins"] = sum(row[f"{metric}_outcome"] == "win" for row in values)
            summary[f"{metric}_ties"] = sum(row[f"{metric}_outcome"] == "tie" for row in values)
            summary[f"{metric}_losses"] = sum(row[f"{metric}_outcome"] == "loss" for row in values)
        summaries.append(summary)
    return summaries


def export_policy(genome: Any) -> str:
    program = validate_genome(genome)
    lines = [
        '"""Trusted standalone policy exported by Software Evolution Lab."""',
        "def score(features):",
        '    """Score [wait, duration, slack, weight, ready_count, now, release, due]."""',
        "    if not isinstance(features, (list, tuple)) or len(features) != 8:",
        '        raise ValueError("features must contain eight integers")',
        "    if any(type(x) is not int for x in features):",
        '        raise ValueError("features must contain integers")',
        "    r = [min(1000000, max(-1000000, x)) for x in features] + [0, 0, 0, 0]",
    ]
    for instruction in program:
        op, d, *args = instruction
        if op == "const":
            expression = str(args[0])
        elif op == "mov":
            expression = f"r[{args[0]}]"
        elif op == "neg":
            expression = f"-r[{args[0]}]"
        elif op == "abs":
            expression = f"abs(r[{args[0]}])"
        elif op == "div":
            a, b = args
            expression = (f"(0 if r[{b}] == 0 else "
                          f"(-1 if (r[{a}] < 0) != (r[{b}] < 0) else 1) * "
                          f"(abs(r[{a}]) // abs(r[{b}])))")
        else:
            a, b = args
            expression = {
                "add": f"r[{a}] + r[{b}]", "sub": f"r[{a}] - r[{b}]",
                "mul": f"r[{a}] * r[{b}]", "min": f"min(r[{a}], r[{b}])",
                "max": f"max(r[{a}], r[{b}])",
                "lt": f"int(r[{a}] < r[{b}])",
            }[op]
        lines.append(f"    r[{d}] = min(1000000, max(-1000000, {expression}))")
    lines.append("    return r[0]")
    return "\n".join(lines) + "\n"
