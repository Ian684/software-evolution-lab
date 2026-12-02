import hashlib
import json
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

import software_evolution_lab.core as core
from software_evolution_lab import (
    LabError, baseline, canonical_digest, dispatch, evolve, execute, experiment,
    export_policy, pareto_fronts, species_signature, validate_config,
    validate_dataset, validate_genome,
)
from software_evolution_lab.core import (
    BASELINES, LIMIT, Stream, _child, _mutate, load_json, loads_json,
    _paired_summary,
)
from software_evolution_lab.reporting import render, render_studio


ROOT = Path(__file__).resolve().parents[1]


def oracle_vm(genome, features):
    registers = [max(-LIMIT, min(LIMIT, x)) for x in features] + [0] * 4
    for instruction in genome:
        op, destination, *operands = instruction
        if op == "const":
            result = operands[0]
        elif op in ("mov", "neg", "abs"):
            source = registers[operands[0]]
            result = {"mov": source, "neg": -source, "abs": abs(source)}[op]
        else:
            left, right = (registers[i] for i in operands)
            if op == "add":
                result = left + right
            elif op == "sub":
                result = left - right
            elif op == "mul":
                result = left * right
            elif op == "min":
                result = min(left, right)
            elif op == "max":
                result = max(left, right)
            elif op == "div":
                result = (abs(left) // abs(right) *
                          (-1 if (left < 0) != (right < 0) else 1)) if right else 0
            else:
                result = 1 if left < right else 0
        registers[destination] = max(-LIMIT, min(LIMIT, result))
    return registers[0], len(genome)


def oracle_schedule(workload, genome=None, policy=None):
    jobs = {job["id"]: dict(job) for job in workload["jobs"]}
    current = 0
    rows = []
    flow = tardiness = late = calls = steps = 0
    while jobs:
        ready = [job for job in jobs.values() if job["release"] <= current]
        if not ready:
            current = min(job["release"] for job in jobs.values())
            ready = [job for job in jobs.values() if job["release"] <= current]
        calls += len(ready)
        if genome is not None:
            scores = {}
            for job in ready:
                inputs = [current - job["release"], job["duration"],
                          job["due"] - current - job["duration"], job["weight"],
                          len(ready), current, job["release"], job["due"]]
                score, cost = oracle_vm(genome, inputs)
                scores[job["id"]] = score
                steps += cost
            chosen = sorted(ready, key=lambda j: (-scores[j["id"]], j["id"]))[0]
            score = scores[chosen["id"]]
        else:
            if policy == "fifo":
                key = lambda j: (j["release"], j["id"])
            elif policy == "spt":
                key = lambda j: (j["duration"], j["id"])
            elif policy == "edf":
                key = lambda j: (j["due"], j["id"])
            elif policy == "wspt":
                key = lambda j: (-Fraction(j["weight"], j["duration"]), j["id"])
            else:
                key = lambda j: (j["due"] - current - j["duration"], j["id"])
            chosen = min(ready, key=key)
            score = None
        finish = current + chosen["duration"]
        rows.append({"id": chosen["id"], "start": current, "end": finish, "score": score})
        flow += chosen["weight"] * (finish - chosen["release"])
        tardiness += chosen["weight"] * max(0, finish - chosen["due"])
        late += int(finish > chosen["due"])
        current = finish
        del jobs[chosen["id"]]
    return {"schedule": rows, "flow": flow, "tardiness": tardiness,
            "makespan": current, "late_jobs": late,
            "vm_steps": steps if genome is not None else None,
            "decisions": len(rows), "evaluations": calls}


def oracle_ranks(vectors):
    rank = [0] * len(vectors)
    ordered = sorted(range(len(vectors)), key=lambda i: (sum(vectors[i]), vectors[i], i))
    for current in ordered:
        dominators = [other for other in ordered
                      if sum(vectors[other]) < sum(vectors[current])
                      and all(a <= b for a, b in zip(vectors[other], vectors[current]))
                      and any(a < b for a, b in zip(vectors[other], vectors[current]))]
        if dominators:
            rank[current] = max(rank[i] + 1 for i in dominators)
    return rank


def fixtures(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


class FixedStream:
    def __init__(self, values):
        self.values = list(values)
        self.spans = []

    def randbelow(self, span):
        self.spans.append(span)
        value = self.values.pop(0)
        if not 0 <= value < span:
            raise AssertionError(f"{value} is outside randbelow({span})")
        return value


class GoldenContractTests(unittest.TestCase):
    def test_200_named_vm_goldens(self):
        for case in fixtures("golden-vm.json"):
            with self.subTest(case=case["id"]):
                self.assertEqual(execute(case["genome"], case["features"]),
                                 (case["score"], case["steps"]))

    def test_100_named_dispatch_and_five_baselines(self):
        for case in fixtures("golden-dispatch.json"):
            with self.subTest(case=case["id"], policy="genome"):
                self.assertEqual(dispatch(case["workload"], case["genome"]),
                                 case["expected"])
            for name in BASELINES:
                with self.subTest(case=case["id"], policy=name):
                    self.assertEqual(baseline(case["workload"], name),
                                     case["baselines"][name])

    def test_16_named_rng_sequences(self):
        expected = fixtures("golden-rng.json")
        for vector in expected:
            with self.subTest(seed=vector["seed"], label=vector["label"]):
                rng = Stream(vector["seed"], vector["label"])
                for draw in vector["draws"]:
                    self.assertEqual(rng.randbelow(draw["n"]), draw["value"])
                    self.assertEqual(rng.counter, draw["counter"])

    def test_27_shipped_baseline_workloads(self):
        data = load_json(ROOT / "examples" / "baseline-goldens.json")
        dataset = load_json(ROOT / "examples" / "dataset.json")
        seen = 0
        for env in dataset["environments"]:
            for split in ("train", "validation", "test"):
                for workload in env[split]:
                    expected = data[workload["id"]]
                    for name in BASELINES:
                        with self.subTest(workload=workload["id"], policy=name):
                            self.assertEqual(baseline(workload, name), expected[name])
                    seen += 1
        self.assertEqual(seen, 27)


class ValidationAndCoreTests(unittest.TestCase):
    def test_strict_json_and_validation(self):
        for text in ('{"x":1,"x":2}', '{"parent":{"x":1,"x":2}}',
                     '{"x":1.0}', '{"x":NaN}', '{"x":9007199254740992}',
                     '{"x":-9007199254740992}', '{"x":'):
            with self.subTest(text=text), self.assertRaises(LabError):
                loads_json(text)
        self.assertIs(loads_json('{"x":true}')["x"], True)
        with self.assertRaises(LabError):
            validate_genome([["const", 0, True]])
        with self.assertRaises(LabError):
            loads_json(b"\xff")
        with self.assertRaises(LabError):
            loads_json('{"x":' + "[" * 34 + "0" + "]" * 34 + "}")
        with self.assertRaises(LabError):
            loads_json("[" + "0," * 100_001 + "0]")
        for invalid in ([[True, 0, 1]], [["jump", 0, 1]], [["const", 0, 1001]],
                        [["mov", 0, 12]], [["add", 0, 1]]):
            with self.subTest(genome=invalid), self.assertRaises(LabError):
                validate_genome(invalid)

    def test_file_size_regular_file_and_symlink_limits(self):
        from software_evolution_lab.core import load_json as read_json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            oversized = root / "oversized.json"
            oversized.write_bytes(b" " * (2 * 1024 * 1024 + 1))
            with self.assertRaisesRegex(LabError, "exceeds"):
                read_json(oversized)
            with self.assertRaisesRegex(LabError, "regular file"):
                read_json(root)
            target = root / "target.json"
            target.write_text("{}", encoding="utf-8")
            link = root / "link.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(LabError, "regular file"):
                read_json(link)

    def test_division_aliasing_saturation_and_fresh_registers(self):
        genome = [["const", 0, 1000], ["mul", 0, 0, 0], ["div", 0, 0, 0]]
        self.assertEqual(execute(genome, [0] * 8), (1, 3))
        self.assertEqual(execute([["div", 0, 1, 2]], [-7, -3, 0, 0, 0, 0, 0, 0]),
                         (0, 1))
        self.assertEqual(execute([["div", 0, 0, 1]], [-7, 3, 0, 0, 0, 0, 0, 0]),
                         (-2, 1))
        self.assertEqual(execute([["mul", 0, 0, 1]], [1_000_000, 1_000_000,
                                                         0, 0, 0, 0, 0, 0]),
                         (1_000_000, 1))
        self.assertEqual(execute([["mov", 0, 8]], [7] * 8), (0, 1))

    def test_all_baseline_golden_fractions_and_input_immutability(self):
        workload = load_json(ROOT / "examples" / "sample-workload.json")
        genome = load_json(ROOT / "examples" / "sample-genome.json")
        before_w, before_g = json.dumps(workload), json.dumps(genome)
        for name in BASELINES:
            self.assertEqual(baseline(workload, name),
                             oracle_schedule(workload, policy=name))
        self.assertEqual(dispatch(workload, genome), oracle_schedule(workload, genome))
        self.assertEqual(json.dumps(workload), before_w)
        self.assertEqual(json.dumps(genome), before_g)
        self.assertIsNone(baseline(workload, "fifo")["vm_steps"])

    def test_dataset_config_and_canonical_digest(self):
        dataset = load_json(ROOT / "examples" / "dataset.json")
        self.assertEqual(validate_dataset(dataset), dataset)
        self.assertEqual(canonical_digest({"a": 1, "b": 2}),
                         canonical_digest({"b": 2, "a": 1}))
        config = load_json(ROOT / "examples" / "fixed.json")
        validate_config(config, [e["id"] for e in dataset["environments"]])
        broken = json.loads(json.dumps(config))
        broken["phases"][0]["generations"] += 1
        with self.assertRaises(LabError):
            validate_config(broken)

    def test_workload_dataset_and_config_rejection_matrix(self):
        workload = load_json(ROOT / "examples" / "sample-workload.json")
        for field, value in (("release", -1), ("release", 1001),
                             ("duration", 0), ("duration", 101),
                             ("due", 5001), ("weight", 0), ("weight", 21),
                             ("weight", True)):
            invalid = json.loads(json.dumps(workload))
            invalid["jobs"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(LabError):
                dispatch(invalid, [["const", 0, 0]])
        duplicate_job = json.loads(json.dumps(workload))
        duplicate_job["jobs"][1]["id"] = duplicate_job["jobs"][0]["id"]
        with self.assertRaisesRegex(LabError, "duplicate job id"):
            dispatch(duplicate_job, [["const", 0, 0]])
        invalid_id = json.loads(json.dumps(workload))
        invalid_id["jobs"][0]["id"] = "éclair"
        with self.assertRaises(LabError):
            dispatch(invalid_id, [["const", 0, 0]])

        dataset = load_json(ROOT / "examples" / "dataset.json")
        original = json.dumps(dataset, sort_keys=True)
        validate_dataset(dataset)
        self.assertEqual(json.dumps(dataset, sort_keys=True), original)
        duplicate_id = json.loads(original)
        duplicate_id["environments"][0]["validation"][0]["id"] = \
            duplicate_id["environments"][0]["train"][0]["id"]
        with self.assertRaisesRegex(LabError, "duplicate workload id"):
            validate_dataset(duplicate_id)
        duplicate_attrs = json.loads(original)
        cloned = json.loads(json.dumps(duplicate_attrs["environments"][0]["train"][0]))
        cloned["id"] = "copied-workload"
        for index, job in enumerate(cloned["jobs"]):
            job["id"] = f"copy{index}"
        duplicate_attrs["environments"][0]["validation"].append(cloned)
        with self.assertRaisesRegex(LabError, "duplicate workload"):
            validate_dataset(duplicate_attrs)
        bad_count = json.loads(original)
        bad_count["environments"] = bad_count["environments"][:1]
        with self.assertRaises(LabError):
            validate_dataset(bad_count)
        uneven = json.loads(original)
        uneven["environments"][0]["train"].append({
            "id": "extra-train", "jobs": [{"id": "x", "release": 999,
                "duration": 99, "due": 4999, "weight": 19}]})
        with self.assertRaisesRegex(LabError, "equal train"):
            validate_dataset(uneven)
        wrong_size = json.loads(original)
        wrong_size["environments"][0]["train"][0]["jobs"].pop()
        with self.assertRaisesRegex(LabError, "equal train"):
            validate_dataset(wrong_size)

        config = load_json(ROOT / "examples" / "fixed.json")
        ids = [environment["id"] for environment in dataset["environments"]]
        self.assertEqual(validate_config(config, (value for value in ids)), config)
        for key, value in (("population", 7), ("population", 65),
                           ("elite", 0), ("generations", 1),
                           ("max_vm_steps", 0)):
            invalid = json.loads(json.dumps(config))
            invalid[key] = value
            with self.subTest(config_key=key, value=value), self.assertRaises(LabError):
                validate_config(invalid, ids)
        for key, value in (("environment", "unknown"), ("priority", "test")):
            invalid = json.loads(json.dumps(config))
            invalid["phases"][0][key] = value
            with self.subTest(phase_field=key), self.assertRaises(LabError):
                validate_config(invalid, ids)
        with self.assertRaises(LabError):
            experiment(dataset, config, [1, 1])
        with self.assertRaises(LabError):
            experiment(dataset, config, [-1])

    def test_species_and_pareto_exactness(self):
        signature, digest = species_signature([["mov", 0, 0]])
        self.assertEqual(len(signature), 11)
        self.assertEqual(digest, hashlib.sha256(signature.encode("ascii")).hexdigest())
        self.assertEqual(pareto_fronts([[1, 1], [1, 1], [2, 0], [3, 3]]),
                         [[0, 1, 2], [3]])

    def test_exported_source_parity(self):
        genome = [["neg", 0, 2], ["mul", 0, 0, 3], ["div", 0, 0, 1]]
        source = export_policy(genome)
        namespace = {}
        exec(compile(source, "<trusted-generated-policy>", "exec"), namespace)
        for features in ([0, 0, -7, 3, 1, 0, 0, 0], [0, 0, 3, -2, 1, 0, 0, 0],
                         [1_000_001, -1_000_001, 0, 0, 0, 0, 0, 0]):
            self.assertEqual(namespace["score"](features), execute(genome, features)[0])


class GeneratedIndependentVerificationTests(unittest.TestCase):
    def test_600_independent_generated_cases(self):
        rng = random.Random(20261202)
        vm_cases = 100
        dispatch_cases = 100
        pareto_cases = 100
        rng_cases = 100
        export_cases = 100
        evolution_cases = 100

        for _ in range(vm_cases):
            length = rng.randint(1, 24)
            genome = []
            ops = ("const", "mov", "neg", "abs", "add", "sub", "mul",
                   "min", "max", "div", "lt")
            for index in range(length):
                op = ops[(index + rng.randrange(len(ops))) % len(ops)]
                dest = rng.randrange(12)
                if op == "const":
                    genome.append([op, dest, rng.randint(-1000, 1000)])
                else:
                    count = 1 if op in ("mov", "neg", "abs") else 2
                    genome.append([op, dest] + [rng.randrange(12) for _ in range(count)])
            features = [rng.randint(-1_000_001, 1_000_001) for _ in range(8)]
            self.assertEqual(execute(genome, features), oracle_vm(genome, features))

        for case in range(dispatch_cases):
            count = rng.randint(1, 10)
            workload = {"id": f"generated-{case}",
                        "jobs": [{"id": f"j{i}", "release": rng.randrange(20),
                                  "duration": rng.randint(1, 12), "due": rng.randrange(50),
                                  "weight": rng.randint(1, 5)} for i in range(count)]}
            genome = [["sub", 0, rng.randrange(8), rng.randrange(8)],
                      ["mul", 0, 0, rng.randrange(8)]]
            self.assertEqual(dispatch(workload, genome),
                             oracle_schedule(workload, genome))

        for _ in range(pareto_cases):
            vectors = [[rng.randrange(30) for _ in range(4)] for _ in range(rng.randint(1, 20))]
            expected_ranks = oracle_ranks(vectors)
            fronts = pareto_fronts(vectors)
            actual_ranks = [next(i for i, front in enumerate(fronts) if n in front)
                            for n in range(len(vectors))]
            self.assertEqual(actual_ranks, expected_ranks)

        for index in range(rng_cases):
            seed = rng.randrange(1 << 53)
            label = f"g{index}"
            span = rng.randint(1, 1 << 40)
            stream = Stream(seed, label)
            counter = 0
            ceiling = (1 << 256) - ((1 << 256) % span)
            while True:
                raw = int(hashlib.sha256(
                    f"sel-v1|{seed}|{label}|{counter}".encode("ascii")).hexdigest(), 16)
                counter += 1
                if raw < ceiling:
                    expected = raw % span
                    break
            self.assertEqual(stream.randbelow(span), expected)
            self.assertEqual(stream.counter, counter)

        for _ in range(export_cases):
            length = rng.randint(1, 12)
            genome = []
            for _ in range(length):
                op = rng.choice(("const", "mov", "neg", "abs", "add", "sub",
                                 "mul", "min", "max", "div", "lt"))
                dest = rng.randrange(12)
                if op == "const":
                    genome.append([op, dest, rng.randint(-20, 20)])
                else:
                    n = 1 if op in ("mov", "neg", "abs") else 2
                    genome.append([op, dest] + [rng.randrange(12) for _ in range(n)])
            namespace = {}
            exec(compile(export_policy(genome), "<generated-export>", "exec"), namespace)
            features = [rng.randint(-2_000_000, 2_000_000) for _ in range(8)]
            self.assertEqual(namespace["score"](features), oracle_vm(genome, features)[0])

        dataset = load_json(ROOT / "examples" / "dataset.json")
        for seed in range(evolution_cases):
            config = {"schema_version": 1, "seed": seed, "population": 8,
                      "generations": 2, "elite": 1, "max_vm_steps": 5_000_000,
                      "phases": [{"environment": "steady", "generations": 2,
                                  "priority": "flow"}]}
            result = evolve(dataset, config, "evolve")
            self.assertEqual(len(result["generations"]), 2)
            self.assertEqual([len(g["individuals"]) for g in result["generations"]], [8, 8])
            self.assertEqual(len({i["id"] for i in result["generations"][1]["individuals"]}), 8)
        self.assertEqual(vm_cases + dispatch_cases + pareto_cases + rng_cases +
                         export_cases + evolution_cases, 600)

    def test_200_source_comparisons_use_actual_generated_code(self):
        rng = random.Random(684102)
        operations = ("const", "mov", "neg", "abs", "add", "sub", "mul",
                      "min", "max", "div", "lt")
        for case in range(200):
            genome = []
            for index in range(rng.randint(1, 24)):
                op = operations[(case + index + rng.randrange(len(operations)))
                                % len(operations)]
                destination = rng.randrange(12)
                if op == "const":
                    genome.append([op, destination, rng.randint(-1000, 1000)])
                else:
                    count = 1 if op in ("mov", "neg", "abs") else 2
                    genome.append([op, destination] +
                                  [rng.randrange(12) for _ in range(count)])
            namespace = {}
            exec(compile(export_policy(genome), f"<export-{case}>", "exec"), namespace)
            features = [rng.randint(-1_000_001, 1_000_001) for _ in range(8)]
            self.assertEqual(namespace["score"](features), oracle_vm(genome, features)[0])


class EvolutionAndPresentationTests(unittest.TestCase):
    def setUp(self):
        self.dataset = load_json(ROOT / "examples" / "dataset.json")
        self.config = {"schema_version": 1, "seed": 684, "population": 8,
                       "generations": 2, "elite": 1, "max_vm_steps": 5_000_000,
                       "phases": [{"environment": "steady", "generations": 2,
                                   "priority": "flow"}]}

    def test_arms_are_deterministic_and_initial_population_matches(self):
        reports = {arm: evolve(self.dataset, self.config, arm)
                   for arm in ("evolve", "random", "frozen")}
        first = [birth["genome"] for birth in reports["evolve"]["births"][:8]]
        for report in reports.values():
            self.assertEqual([birth["genome"] for birth in report["births"][:8]], first)
        self.assertEqual(reports["frozen"]["births"][8:], [])
        self.assertEqual(len(reports["random"]["births"]), 16)
        repeated = evolve(self.dataset, self.config, "evolve")
        self.assertEqual(render(reports["evolve"]), render(repeated))
        for birth in reports["evolve"]["births"][8:]:
            self.assertTrue(birth["parents"])
            self.assertLess(birth["parents"][0], birth["id"])
        self.assertEqual(reports["evolve"]["generations"][-1]["index"], 1)
        ids = [item["id"] for item in reports["evolve"]["generations"][1]["individuals"]]
        self.assertEqual(ids, sorted(ids))

    def test_small_experiment_report_formats_and_studio_safety(self):
        report = experiment(self.dataset, self.config, [11])
        self.assertEqual(len(report["runs"]), 3)
        self.assertEqual(len(report["paired"]), 3)
        for field in ("train_genome_workload_evaluations", "train_decisions",
                      "train_candidate_evaluations", "train_candidate_evaluation_bound",
                      "validation_genome_workload_evaluations", "validation_decisions",
                      "validation_candidate_evaluations",
                      "validation_candidate_evaluation_bound",
                      "held_out_genome_workload_evaluations", "held_out_decisions",
                      "held_out_candidate_evaluations",
                      "held_out_candidate_evaluation_bound", "train_vm_steps",
                      "probe_vm_calls", "probe_vm_steps", "validation_vm_steps",
                      "held_out_vm_steps"):
            self.assertEqual(report[field], sum(run[field] for run in report["runs"]))
        self.assertTrue(render(report, "csv").startswith("seed,arm,generation"))
        studio = render_studio(report)
        self.assertIn("application/json", studio)
        self.assertNotIn("innerHTML", studio)
        self.assertNotIn("eval(", studio)
        self.assertIn("test outcomes are held out", studio.lower())
        self.assertTrue(render(report, "json").endswith("\n"))
        poisoned = json.loads(json.dumps(report))
        poisoned["config"]["label"] = "</script><script>document.body.innerHTML='bad'</script>"
        safe_studio = render_studio(poisoned)
        self.assertNotIn("</script><script>document.body", safe_studio)
        self.assertIn("\\u003c/script\\u003e", safe_studio)
        for run in report["runs"]:
            self.assertEqual(run["train_genome_workload_evaluations"],
                             report["runs"][0]["train_genome_workload_evaluations"])
            self.assertLessEqual(run["train_candidate_evaluations"],
                                 run["train_candidate_evaluation_bound"])
            self.assertEqual(run["total_vm_steps"],
                             run["train_vm_steps"] + run["probe_vm_steps"] +
                             run["validation_vm_steps"] + run["held_out_vm_steps"])
            self.assertEqual(set(run["baselines"]["fifo"]["steady"]),
                             {"train", "validation", "test"})
            self.assertTrue(all(record["result"]["vm_steps"] is None
                                for record in run["baselines"]["fifo"]["steady"]["train"]))

    def test_exact_paired_median_and_win_tie_loss_counts(self):
        rows = []
        for delta in (-3, 0, 1, 4):
            rows.append({"environment": "x", "comparisons": {
                "random": {"flow_delta": delta, "flow_outcome":
                           "win" if delta < 0 else "tie" if delta == 0 else "loss",
                           "tardiness_delta": -delta, "tardiness_outcome":
                           "win" if delta > 0 else "tie" if delta == 0 else "loss"}}})
        summary = _paired_summary(rows)[0]
        self.assertEqual(summary["flow_median_delta"], {"numerator": 1, "denominator": 2})
        self.assertEqual((summary["flow_wins"], summary["flow_ties"],
                          summary["flow_losses"]), (1, 1, 2))
        self.assertEqual(summary["tardiness_median_delta"],
                         {"numerator": -1, "denominator": 2})

    def test_exported_champion_matches_heldout_schedule(self):
        run = evolve(self.dataset, self.config, "evolve")
        genome = run["phase_champions"][-1]["genome"]
        namespace = {}
        exec(compile(export_policy(genome), "<champion-export>", "exec"), namespace)
        workload = self.dataset["environments"][0]["test"][0]
        now = 0
        pending = {j["id"]: j for j in workload["jobs"]}
        schedule = []
        flow = tardiness = late = calls = steps = 0
        while pending:
            ready = [j for j in pending.values() if j["release"] <= now]
            if not ready:
                now = min(j["release"] for j in pending.values())
                ready = [j for j in pending.values() if j["release"] <= now]
            calls += len(ready)
            scores = {}
            for job in ready:
                features = [now - job["release"], job["duration"],
                            job["due"] - now - job["duration"], job["weight"],
                            len(ready), now, job["release"], job["due"]]
                scores[job["id"]] = namespace["score"](features)
                steps += len(genome)
            chosen = min(ready, key=lambda j: (-scores[j["id"]], j["id"]))
            end = now + chosen["duration"]
            schedule.append({"id": chosen["id"], "start": now,
                             "end": end, "score": scores[chosen["id"]]})
            flow += chosen["weight"] * (end - chosen["release"])
            tardiness += chosen["weight"] * max(0, end - chosen["due"])
            late += int(end > chosen["due"])
            now = end
            del pending[chosen["id"]]
        result = {"schedule": schedule, "flow": flow, "tardiness": tardiness,
                  "makespan": now, "late_jobs": late, "vm_steps": steps,
                  "decisions": len(schedule), "evaluations": calls}
        self.assertEqual(dispatch(workload, genome), result)

    def test_holdout_and_validation_changes_do_not_leak_into_training(self):
        baseline = evolve(self.dataset, self.config, "evolve")
        changed_test = json.loads(json.dumps(self.dataset))
        for env in changed_test["environments"]:
            for workload in env["test"]:
                for job in workload["jobs"]:
                    job["due"] += 1
        heldout_variant = evolve(changed_test, self.config, "evolve")
        self.assertEqual(baseline["births"], heldout_variant["births"])
        self.assertEqual(baseline["generations"], heldout_variant["generations"])
        self.assertEqual(baseline["validation"], heldout_variant["validation"])
        self.assertNotEqual(baseline["held_out"], heldout_variant["held_out"])

        changed_validation = json.loads(json.dumps(self.dataset))
        for env in changed_validation["environments"]:
            for workload in env["validation"]:
                for job in workload["jobs"]:
                    job["due"] += 1
        validation_variant = evolve(changed_validation, self.config, "evolve")
        self.assertEqual(baseline["births"], validation_variant["births"])
        self.assertEqual(baseline["generations"], validation_variant["generations"])

    def test_multiphase_revaluation_and_no_heldout_generation_metrics(self):
        config = {"schema_version": 1, "seed": 91, "population": 8,
                  "generations": 3, "elite": 1, "max_vm_steps": 5_000_000,
                  "phases": [{"environment": "steady", "generations": 1,
                              "priority": "flow"},
                             {"environment": "burst", "generations": 1,
                              "priority": "cost"},
                             {"environment": "urgent", "generations": 1,
                              "priority": "tardiness"}]}
        result = evolve(self.dataset, config)
        self.assertEqual([g["environment"] for g in result["generations"]],
                         ["steady", "burst", "urgent"])
        self.assertEqual([c["environment"] for c in result["phase_champions"]],
                         ["steady", "burst", "urgent"])
        self.assertEqual(len(result["held_out"]), 27)
        self.assertTrue(all("held_out" not in g for g in result["generations"]))
        self.assertEqual(len(result["births"]), 8 + (8 - 1) * 2)

    def test_mutation_and_birth_records_keep_parents_unchanged(self):
        parent = {"id": 0, "genome": [["const", 0, 3]], "digest": "parent"}
        original = json.dumps(parent["genome"])
        for seed in range(40):
            genome, requested, effective = _mutate(parent["genome"], Stream(seed, "evolve"))
            self.assertTrue(1 <= len(genome) <= 24)
            self.assertIn(requested, ("replace", "insert", "delete", "point"))
            self.assertIn(effective, ("replace", "insert", "delete", "point"))
            self.assertEqual(json.dumps(parent["genome"]), original)
        first = {"id": 0, "genome": [["const", 0, 1]], "digest": "a",
                 "objectives": [0, 0, 1, 1], "rank": 0, "species": "x"}
        second = {"id": 1, "genome": [["const", 0, 2]], "digest": "b",
                  "objectives": [1, 1, 1, 1], "rank": 1, "species": "y"}
        child = _child(first, [first, second], Stream(8, "evolve"), 2, 1)
        self.assertEqual(child["id"], 2)
        self.assertTrue(set(child["parents"]).issubset({0, 1}))
        self.assertEqual(first["genome"], [["const", 0, 1]])

    def test_randbelow_errors_and_independent_shuffle(self):
        with self.assertRaises(LabError):
            Stream(1, "fixture").randbelow(0)
        source = list(range(20))
        expected = source[:]
        counter = 0
        for index in range(len(expected) - 1, 0, -1):
            n = index + 1
            ceiling = (1 << 256) - ((1 << 256) % n)
            while True:
                raw = int(hashlib.sha256(
                    f"sel-v1|17|fixture|{counter}".encode("ascii")).hexdigest(), 16)
                counter += 1
                if raw < ceiling:
                    other = raw % n
                    break
            expected[index], expected[other] = expected[other], expected[index]
        actual = source[:]
        Stream(17, "fixture").shuffle(actual)
        self.assertEqual(actual, expected)

    def test_variation_fallback_and_crossover_draw_order(self):
        full = [["const", 0, 0] for _ in range(24)]
        insert_rng = FixedStream([1, 0, 0, 0, 20])
        inserted, requested, effective = _mutate(full, insert_rng)
        self.assertEqual((requested, effective, len(inserted)), ("insert", "replace", 24))
        self.assertEqual(insert_rng.spans, [4, 24, 11, 12, 41])

        one = [["const", 0, 0]]
        delete_rng = FixedStream([2, 0, 0, 0, 20])
        deleted, requested, effective = _mutate(one, delete_rng)
        self.assertEqual((requested, effective, len(deleted)), ("delete", "replace", 1))
        self.assertEqual(delete_rng.spans, [4, 1, 11, 12, 41])

        first = {"id": 0, "genome": one, "digest": "a"}
        second = {"id": 1, "genome": [["const", 0, 1]], "digest": "b"}
        crossover_rng = FixedStream([0, 1, 1, 0, 1, 3, 0, 1, 20])
        child = _child(first, [first, second], crossover_rng, 2, 1)
        self.assertTrue(child["crossover"])
        self.assertEqual(child["parents"], [0, 1])
        self.assertEqual(child["genome"], [["const", 0, 0]])
        self.assertEqual(crossover_rng.spans, [100, 2, 2, 2, 2, 4, 1, 2, 41])

    def test_cli_help_version_and_clean_validation_error(self):
        root = str(ROOT)
        version = subprocess.run([sys.executable, "-m", "software_evolution_lab",
                                 "--version"], cwd=root, capture_output=True, text=True)
        self.assertEqual((version.returncode, version.stdout.strip()), (0, "0.1.0"))
        malformed = subprocess.run([sys.executable, "-m", "software_evolution_lab",
                                    "evaluate", "does-not-exist", "also-missing"],
                                   cwd=root, capture_output=True, text=True)
        self.assertEqual(malformed.returncode, 2)
        self.assertTrue(malformed.stderr.startswith("error:"))
        self.assertNotIn("Traceback", malformed.stderr)

    def test_preflight_rejects_before_training(self):
        config = dict(self.config, max_vm_steps=1)
        with self.assertRaisesRegex(LabError, "preflight"):
            evolve(self.dataset, config)

    def test_instrumented_vm_accounting_across_arms_phases_and_duplicate_genomes(self):
        population_size = self.config["population"]
        duplicate_genome = [["const", 0, 7] for _ in range(24)]

        def duplicate_population(seed, count):
            return [{"id": index, "genome": json.loads(json.dumps(duplicate_genome)),
                     "digest": canonical_digest(duplicate_genome)}
                    for index in range(count)]

        config = {"schema_version": 1, "seed": 37, "population": population_size,
                  "generations": 3, "elite": 1, "max_vm_steps": 5_000_000,
                  "phases": [{"environment": "steady", "generations": 1,
                              "priority": "flow"},
                             {"environment": "burst", "generations": 2,
                              "priority": "cost"}]}
        original_execute = core.execute
        observed = {}

        def observe(genome, features):
            active = core._ACTIVE_METER.get()
            phase = active[1] if active else "unmetered"
            counts = observed.setdefault(phase, {"calls": 0, "steps": 0})
            counts["calls"] += 1
            counts["steps"] += len(genome)
            return original_execute(genome, features)

        for arm in ("evolve", "random", "frozen"):
            observed.clear()
            with mock.patch.object(core, "_initial_population",
                                   side_effect=duplicate_population), \
                    mock.patch.object(core, "execute", side_effect=observe):
                report = evolve(self.dataset, config, arm)

            self.assertEqual(observed["probes"]["calls"],
                             12 * population_size * config["generations"])
            self.assertEqual(report["vm_calls_by_phase"], {
                phase: count["calls"] for phase, count in sorted(observed.items())})
            self.assertEqual(report["vm_steps_by_phase"], {
                phase: count["steps"] for phase, count in sorted(observed.items())})
            self.assertEqual(report["probe_vm_calls"],
                             observed["probes"]["calls"])
            self.assertEqual(report["probe_vm_steps"], observed["probes"]["steps"])
            self.assertEqual(report["train_candidate_evaluations"],
                             observed["training"]["calls"])
            self.assertEqual(report["train_vm_steps"], observed["training"]["steps"])
            self.assertEqual(report["validation_candidate_evaluations"],
                             observed["validation"]["calls"])
            self.assertEqual(report["validation_vm_steps"], observed["validation"]["steps"])
            self.assertEqual(report["held_out_candidate_evaluations"],
                             observed["held_out"]["calls"])
            self.assertEqual(report["held_out_vm_steps"], observed["held_out"]["steps"])
            self.assertEqual(sum(individual["objectives"][2]
                                 for generation in report["generations"]
                                 for individual in generation["individuals"]),
                             observed["training"]["steps"])
            self.assertEqual(sum(generation["train_vm_steps"]
                                 for generation in report["generations"]),
                             observed["training"]["steps"])
            self.assertEqual(sum(item["vm_steps"] for item in report["validation"]),
                             observed["validation"]["steps"])
            self.assertEqual(sum(generation["validation_vm_steps"]
                                 for generation in report["generations"]),
                             observed["validation"]["steps"])
            self.assertEqual(sum(item["result"]["vm_steps"] or 0
                                 for item in report["held_out"]),
                             observed["held_out"]["steps"])
            self.assertEqual(report["total_vm_steps"],
                             sum(value["steps"] for value in observed.values()))
            self.assertEqual(report["train_genome_workload_evaluations"],
                             config["generations"] * population_size * 4)
            self.assertEqual(report["train_decisions"],
                             config["generations"] * population_size * 4 * 8)
            expected_validation_workloads = population_size * sum(
                len(next(env for env in self.dataset["environments"]
                         if env["id"] == phase["environment"])["validation"])
                for phase in config["phases"])
            self.assertEqual(report["validation_genome_workload_evaluations"],
                             expected_validation_workloads)
            self.assertEqual(len(report["validation"]),
                             population_size * len(config["phases"]))
            self.assertEqual(sum(generation["validation_genome_workload_evaluations"]
                                 for generation in report["generations"]),
                             expected_validation_workloads)
            self.assertLessEqual(report["train_candidate_evaluations"],
                                 report["train_candidate_evaluation_bound"])
            self.assertLessEqual(report["validation_candidate_evaluations"],
                                 report["validation_candidate_evaluation_bound"])
            self.assertLessEqual(report["held_out_candidate_evaluations"],
                                 report["held_out_candidate_evaluation_bound"])
            self.assertEqual(len({record["digest"] for record
                                  in report["generations"][0]["individuals"]}), 1)

    def test_candidate_calls_follow_observed_ready_sets_not_bounds(self):
        staggered = {"id": "staggered", "jobs": [
            {"id": "a", "release": 0, "duration": 6, "due": 20, "weight": 1},
            {"id": "b", "release": 0, "duration": 1, "due": 20, "weight": 1},
            {"id": "c", "release": 4, "duration": 1, "due": 20, "weight": 1},
        ]}
        long_first = [["const", 0, 1]]
        shortest_first = [["neg", 0, 1]]
        self.assertEqual(dispatch(staggered, long_first)["evaluations"], 5)
        self.assertEqual(dispatch(staggered, shortest_first)["evaluations"], 4)
        self.assertEqual(dispatch(staggered, long_first),
                         oracle_schedule(staggered, long_first))

        simultaneous = {"id": "simultaneous", "jobs": [
            {"id": f"j{index}", "release": 0, "duration": 1, "due": 30,
             "weight": 1} for index in range(4)]}
        self.assertEqual(dispatch(simultaneous, long_first)["evaluations"], 10)
        idle = {"id": "idle", "jobs": [
            {"id": "a", "release": 10, "duration": 1, "due": 30, "weight": 1},
            {"id": "b", "release": 20, "duration": 1, "due": 30, "weight": 1}]}
        self.assertEqual(dispatch(idle, long_first)["evaluations"], 2)

        simultaneous_32 = {"id": "simultaneous32", "jobs": [
            {"id": f"j{index:02}", "release": 0, "duration": 1,
             "due": 100, "weight": 1} for index in range(32)]}
        staggered_32 = {"id": "staggered32", "jobs": [
            {"id": f"j{index:02}", "release": index * 2, "duration": 1,
             "due": 1000, "weight": 1} for index in range(32)]}
        self.assertEqual(dispatch(simultaneous_32, long_first)["evaluations"], 528)
        self.assertEqual(dispatch(staggered_32, long_first)["evaluations"], 32)
        self.assertEqual(core._candidate_evaluation_bound([simultaneous_32]), 528)
        self.assertEqual(core._candidate_evaluation_bound([staggered_32]), 528)

    def test_phase_aware_preflight_bounds_and_exact_limit(self):
        def workload(identifier, count):
            return {"id": identifier, "jobs": [
                {"id": f"j{index}", "release": index, "duration": 1,
                 "due": 100 + index, "weight": 1} for index in range(count)]}

        one = workload("one", 1)
        thirty_two = workload("thirtytwo", 32)
        dataset = {"environments": [
            {"id": "a", "train": [one], "validation": [one], "test": [thirty_two]},
            {"id": "b", "train": [thirty_two], "validation": [thirty_two],
             "test": [one]},
        ]}
        config = {"population": 8, "generations": 2,
                  "phases": [{"environment": "a", "generations": 1},
                             {"environment": "b", "generations": 1}]}
        details = core._work_bound_details(dataset, config)
        self.assertEqual(core._candidate_evaluation_bound([one]), 1)
        self.assertEqual(core._candidate_evaluation_bound([thirty_two]), 528)
        self.assertEqual(details["training_candidate_evaluation_bound"], 8 * 529)
        self.assertEqual(details["probe_call_bound"], 2 * 8 * 12)
        self.assertEqual(details["validation_candidate_evaluation_bound"], 8 * 529)
        self.assertEqual(details["held_out_candidate_evaluation_bound"], 2 * 529)
        self.assertEqual(details["total_vm_step_bound"],
                         (8 * 529 + 2 * 8 * 12 + 8 * 529 + 2 * 529) * 24)

        exact = dict(self.config)
        exact["phases"] = [{"environment": "steady", "generations": 1,
                            "priority": "flow"},
                           {"environment": "burst", "generations": 1,
                            "priority": "cost"}]
        bound = core._work_bound(self.dataset, exact)
        exact["max_vm_steps"] = bound
        self.assertEqual(evolve(self.dataset, exact, "frozen")["limits"]
                         ["total_vm_step_bound"], bound)
        below = dict(exact, max_vm_steps=bound - 1)
        with self.assertRaisesRegex(LabError, "preflight"):
            evolve(self.dataset, below, "frozen")

    def test_aggregate_preflight_rejects_without_starting_arms(self):
        config = {"schema_version": 1, "seed": 1, "population": 64,
                  "generations": 60, "elite": 1, "max_vm_steps": 100_000_000,
                  "phases": [{"environment": "steady", "generations": 15,
                              "priority": "flow"},
                             {"environment": "burst", "generations": 15,
                              "priority": "flow"},
                             {"environment": "urgent", "generations": 15,
                              "priority": "flow"},
                             {"environment": "steady", "generations": 15,
                              "priority": "flow"}]}
        with mock.patch.object(core, "_run_arm") as run_arm:
            with self.assertRaisesRegex(LabError, "experiment preflight"):
                experiment(self.dataset, config, [11, 23, 47, 89, 684])
            run_arm.assert_not_called()

    def test_runtime_meter_accepts_exact_limit_and_rejects_overflow(self):
        genome = [["const", 0, 1], ["add", 0, 0, 0]]
        meter = core._ExecutionMeter(2)
        with core._meter_phase(meter, "training"):
            self.assertEqual(execute(genome, [0] * 8), (2, 2))
        self.assertEqual((meter.total_steps, meter.calls_by_phase["training"]), (2, 1))
        too_small = core._ExecutionMeter(1)
        with core._meter_phase(too_small, "held_out"):
            with self.assertRaisesRegex(LabError, "limit 1 exceeded"):
                execute(genome, [0] * 8)

        measured = evolve(self.dataset, self.config, "frozen")
        runtime_limited = dict(self.config,
                               max_vm_steps=measured["total_vm_steps"] - 1)
        self.assertGreater(measured["held_out_vm_steps"], 0)
        with mock.patch.object(core, "_work_bound", return_value=0):
            with self.assertRaisesRegex(LabError, "exceeded during held_out"):
                evolve(self.dataset, runtime_limited, "frozen")

    def test_independent_observer_detects_injected_accounting_faults(self):
        genome = [["const", 0, 3]]
        config = {"schema_version": 1, "seed": 45, "population": 8,
                  "generations": 2, "elite": 1, "max_vm_steps": 5_000_000,
                  "phases": [{"environment": "steady", "generations": 2,
                              "priority": "flow"}]}
        population = [{"id": index, "genome": [instruction[:]
                      for instruction in genome], "digest": canonical_digest(genome)}
                      for index in range(config["population"])]
        original_execute = core.execute
        original_record = core._ExecutionMeter.record
        original_evaluate = core._evaluate_genome
        original_dispatch = core._dispatch

        def run_with_observer(*, duplicate_probes=False, theoretical_counter=False,
                              missing_cost_accounting=False,
                              omit_phase_validation=False):
            observed = {}
            skipped_validation = False

            def observe(program, features):
                active = core._ACTIVE_METER.get()
                phase = active[1] if active else "unmetered"
                counts = observed.setdefault(phase, {"calls": 0, "steps": 0})
                counts["calls"] += 1
                counts["steps"] += len(program)
                return original_execute(program, features)

            signature_function = core._signature_from_scores
            evaluate_function = core._evaluate_genome

            def duplicate_signature(scores):
                if duplicate_probes:
                    for probe in core._probes():
                        observe(genome, probe)
                return signature_function(scores)

            def replace_actual_candidate_count(program, workloads, meter=None):
                result = evaluate_function(program, workloads, meter)
                if theoretical_counter:
                    return (*result[:4], core._candidate_evaluation_bound(workloads))
                return result

            def omit_training_cost(meter, instructions, phase):
                if missing_cost_accounting and phase == "training":
                    return
                return original_record(meter, instructions, phase)

            def omit_validation_dispatch(workload, program, baseline_name,
                                         meter=None, phase="training"):
                nonlocal skipped_validation
                if omit_phase_validation and phase == "validation" and not skipped_validation:
                    skipped_validation = True
                    return original_dispatch(workload, None, "fifo", meter, phase)
                return original_dispatch(workload, program, baseline_name, meter, phase)

            with mock.patch.object(core, "_initial_population", return_value=population), \
                    mock.patch.object(core, "_signature_from_scores",
                                      side_effect=duplicate_signature), \
                    mock.patch.object(core, "_evaluate_genome",
                                      side_effect=replace_actual_candidate_count), \
                    mock.patch.object(core, "_dispatch",
                                      side_effect=omit_validation_dispatch), \
                    mock.patch.object(core._ExecutionMeter, "record",
                                      autospec=True, side_effect=omit_training_cost), \
                    mock.patch.object(core, "execute", side_effect=observe):
                report = evolve(self.dataset, config, "frozen")
            return report, observed, skipped_validation

        duplicated, duplicate_observation, _ = run_with_observer(duplicate_probes=True)
        expected_probe_calls = 12 * config["population"] * config["generations"]
        self.assertEqual(duplicate_observation["probes"]["calls"],
                         expected_probe_calls)
        self.assertEqual(duplicate_observation["unmetered"]["calls"],
                         expected_probe_calls)
        self.assertEqual(duplicated["probe_vm_calls"], expected_probe_calls)
        self.assertGreater(sum(item["steps"] for item in duplicate_observation.values()),
                           duplicated["total_vm_steps"])

        undercounted, missing_observation, _ = run_with_observer(
            missing_cost_accounting=True)
        self.assertEqual(missing_observation["training"]["steps"],
                         undercounted["train_vm_steps"])
        self.assertNotEqual(undercounted["total_vm_steps"],
                            sum(item["steps"] for item in missing_observation.values()))

        validation_fault, validation_observation, validation_skipped = run_with_observer(
            omit_phase_validation=True)
        self.assertTrue(validation_skipped)
        self.assertEqual(validation_fault["validation_genome_workload_evaluations"], 16)
        self.assertLess(validation_observation["validation"]["calls"],
                        validation_fault["validation_candidate_evaluations"])

        theoretical, theoretical_observation, _ = run_with_observer(
            theoretical_counter=True)
        actual_train_calls = theoretical_observation["training"]["calls"]
        self.assertNotEqual(actual_train_calls, theoretical["train_candidate_evaluations"])
        self.assertEqual(theoretical["train_candidate_evaluation_bound"],
                         theoretical["train_candidate_evaluations"])

        self.assertEqual(core._candidate_evaluation_bound(
            [{"jobs": [{"id": f"j{i}"} for i in range(32)]}]), 528)
        self.assertNotEqual(32, core._candidate_evaluation_bound(
            [{"jobs": [{"id": f"j{i}"} for i in range(32)]}]))


if __name__ == "__main__":
    unittest.main()
