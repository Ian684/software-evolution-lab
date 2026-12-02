"""Focused Phase 3 acceptance regressions with independent expected results."""

from __future__ import annotations

import csv
import errno
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import software_evolution_lab.cli as cli
import software_evolution_lab.core as core
from software_evolution_lab import (
    LabError,
    canonical_digest,
    dispatch,
    evolve,
    execute,
    experiment,
    export_policy,
    render,
    render_studio,
    species_signature,
    validate_config,
    validate_dataset,
    validate_genome,
)
from software_evolution_lab.core import MAX_INT, MAX_REPORT, Stream, _child, _initial_population, _mutate
from software_evolution_lab.reporting import CSV_COLUMNS


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_WORKLOAD = json.loads(
    (ROOT / "examples" / "sample-workload.json").read_text(encoding="utf-8"))
DATASET = json.loads((ROOT / "examples" / "dataset.json").read_text(encoding="utf-8"))
SMALL_CONFIG = {
    "schema_version": 1,
    "seed": 684,
    "population": 8,
    "generations": 2,
    "elite": 1,
    "max_vm_steps": 5_000_000,
    "phases": [{"environment": "steady", "generations": 2, "priority": "flow"}],
}


def _copy(value):
    return json.loads(json.dumps(value))


def _job(identifier, release=0, duration=1, due=20, weight=1):
    return {"id": identifier, "release": release, "duration": duration,
            "due": due, "weight": weight}


def _valid_workload(count=1, prefix="j"):
    return {"id": "workload", "jobs": [
        _job(f"{prefix}{index}", release=index, due=40 + index)
        for index in range(count)
    ]}


class StrictInputBoundaryTests(unittest.TestCase):
    def test_json_rejects_all_non_integer_numbers_and_accepts_bom(self):
        for literal in ("1.5", "NaN", "Infinity", "-Infinity", "1e10"):
            with self.subTest(literal=literal), self.assertRaises(LabError):
                core.loads_json('{"value":' + literal + "}")
        self.assertEqual(core.loads_json(b"\xef\xbb\xbf{\"value\":1}"), {"value": 1})
        for raw in (b"\xff", b"{", b'{"value":'):
            with self.subTest(raw=raw), self.assertRaises(LabError):
                core.loads_json(raw)

    def test_exact_fields_for_each_supported_input_object(self):
        workload = _copy(SAMPLE_WORKLOAD)
        dataset = _copy(DATASET)
        config = _copy(SMALL_CONFIG)
        ids = [env["id"] for env in DATASET["environments"]]

        invalid_workloads = []
        missing = _copy(workload)
        del missing["id"]
        invalid_workloads.append(missing)
        extra = _copy(workload)
        extra["unexpected"] = 1
        invalid_workloads.append(extra)
        missing_job_field = _copy(workload)
        del missing_job_field["jobs"][0]["weight"]
        invalid_workloads.append(missing_job_field)
        extra_job_field = _copy(workload)
        extra_job_field["jobs"][0]["extra"] = 1
        invalid_workloads.append(extra_job_field)
        for invalid in invalid_workloads:
            with self.subTest(schema="workload", invalid=invalid), self.assertRaises(LabError):
                core.validate_workload(invalid)

        invalid_datasets = []
        for field in ("schema_version", "id", "environments"):
            invalid = _copy(dataset)
            del invalid[field]
            invalid_datasets.append(invalid)
        extra_dataset = _copy(dataset)
        extra_dataset["unknown"] = 1
        invalid_datasets.append(extra_dataset)
        missing_environment = _copy(dataset)
        del missing_environment["environments"][0]["test"]
        invalid_datasets.append(missing_environment)
        extra_environment = _copy(dataset)
        extra_environment["environments"][0]["unknown"] = 1
        invalid_datasets.append(extra_environment)
        for invalid in invalid_datasets:
            with self.subTest(schema="dataset", invalid=invalid), self.assertRaises(LabError):
                validate_dataset(invalid)

        invalid_configs = []
        for field in SMALL_CONFIG:
            invalid = _copy(config)
            del invalid[field]
            invalid_configs.append(invalid)
        extra_config = _copy(config)
        extra_config["unexpected"] = 1
        invalid_configs.append(extra_config)
        missing_phase = _copy(config)
        del missing_phase["phases"][0]["priority"]
        invalid_configs.append(missing_phase)
        extra_phase = _copy(config)
        extra_phase["phases"][0]["unexpected"] = 1
        invalid_configs.append(extra_phase)
        for invalid in invalid_configs:
            with self.subTest(schema="config", invalid=invalid), self.assertRaises(LabError):
                validate_config(invalid, ids)

        for instruction in (["const", 0], ["const", 0, 1, 2],
                            ["mov", 0], ["mov", 0, 1, 2],
                            ["add", 0, 1], ["add", 0, 1, 2, 3]):
            with self.subTest(instruction=instruction), self.assertRaises(LabError):
                validate_genome([instruction])

    def test_identifier_alphabet_and_length_boundaries(self):
        for value in ("A", "z", "A" + "x" * 31, "a_0-9"):
            candidate = _copy(SAMPLE_WORKLOAD)
            candidate["id"] = value
            core.validate_workload(candidate)
        for value in ("", "9starts-with-digit", "_starts", "a" * 33, "é", "a.b"):
            candidate = _copy(SAMPLE_WORKLOAD)
            candidate["id"] = value
            with self.subTest(identifier=value), self.assertRaises(LabError):
                core.validate_workload(candidate)

    def test_workload_count_and_every_numeric_boundary(self):
        for count in (1, 32):
            core.validate_workload(_valid_workload(count))
        for count in (0, 33):
            with self.subTest(count=count), self.assertRaises(LabError):
                core.validate_workload(_valid_workload(count))

        bounds = {
            "release": (0, 1000),
            "duration": (1, 100),
            "due": (0, 5000),
            "weight": (1, 20),
        }
        for field, (lower, upper) in bounds.items():
            for value in (lower, upper):
                candidate = _copy(SAMPLE_WORKLOAD)
                candidate["jobs"][0][field] = value
                core.validate_workload(candidate)
            for value in (lower - 1, upper + 1, True):
                candidate = _copy(SAMPLE_WORKLOAD)
                candidate["jobs"][0][field] = value
                with self.subTest(field=field, value=value), self.assertRaises(LabError):
                    core.validate_workload(candidate)

    def test_dataset_environment_split_and_duplicate_boundaries(self):
        ids = [env["id"] for env in DATASET["environments"]]
        for count in (2, 4):
            candidate = _copy(DATASET)
            candidate["environments"] = candidate["environments"][:count]
            if count == 4:
                extra = _copy(DATASET["environments"][0])
                extra["id"] = "extra"
                for split in ("train", "validation", "test"):
                    for index, workload in enumerate(extra[split]):
                        workload["id"] = f"extra-{split}-{index}"
                        for job in workload["jobs"]:
                            job["release"] = (job["release"] + 137) % 1001
                            job["duration"] = (job["duration"] % 100) + 1
                            job["due"] = (job["due"] + 211) % 5001
                            job["weight"] = (job["weight"] % 20) + 1
                candidate["environments"].append(extra)
            validate_dataset(candidate)
        for count in (0, 1, 5):
            candidate = _copy(DATASET)
            candidate["environments"] = candidate["environments"][:count]
            if count == 5:
                for index in range(2):
                    extra = _copy(DATASET["environments"][index])
                    extra["id"] = f"extra-{index}"
                    candidate["environments"].append(extra)
            with self.subTest(environment_count=count), self.assertRaises(LabError):
                validate_dataset(candidate)

        for count in (0, 13):
            candidate = _copy(DATASET)
            candidate["environments"][0]["validation"] = [
                _valid_workload(1, f"v{index}") for index in range(count)]
            with self.subTest(split_count=count), self.assertRaises(LabError):
                validate_dataset(candidate)

        duplicate_env = _copy(DATASET)
        duplicate_env["environments"][1]["id"] = duplicate_env["environments"][0]["id"]
        with self.assertRaisesRegex(LabError, "duplicate environment"):
            validate_dataset(duplicate_env)

        duplicate_jobs = _copy(DATASET)
        first = duplicate_jobs["environments"][0]["train"][0]
        clone = _copy(first)
        clone["id"] = "different-workload-id"
        clone["jobs"] = [_copy(job) for job in first["jobs"]]
        clone["jobs"][0]["id"] = "different-job-id"
        duplicate_jobs["environments"][0]["test"][0] = clone
        with self.assertRaisesRegex(LabError, "duplicate workload"):
            validate_dataset(duplicate_jobs)

        wrong_schema = _copy(DATASET)
        wrong_schema["schema_version"] = 2
        with self.assertRaises(LabError):
            validate_dataset(wrong_schema)
        self.assertEqual(len(ids), 3)

    def test_config_numeric_and_seed_list_boundaries(self):
        environment_ids = [env["id"] for env in DATASET["environments"]]
        for field, values in {
            "seed": (0, MAX_INT),
            "population": (8, 64),
            "generations": (2, 60),
            "max_vm_steps": (1, 100_000_000),
        }.items():
            for value in values:
                candidate = _copy(SMALL_CONFIG)
                candidate[field] = value
                if field == "generations":
                    candidate["phases"][0]["generations"] = value
                validate_config(candidate, environment_ids)
        for value in (7, 65):
            candidate = _copy(SMALL_CONFIG)
            candidate["population"] = value
            with self.assertRaises(LabError):
                validate_config(candidate, environment_ids)
        for value in (2, 60):
            candidate = _copy(SMALL_CONFIG)
            candidate["generations"] = value
            candidate["phases"][0]["generations"] = value
            validate_config(candidate, environment_ids)
        for value in (1, SMALL_CONFIG["population"] - 2):
            candidate = _copy(SMALL_CONFIG)
            candidate["elite"] = value
            validate_config(candidate, environment_ids)
        for value in (0, SMALL_CONFIG["population"] - 1):
            candidate = _copy(SMALL_CONFIG)
            candidate["elite"] = value
            with self.assertRaises(LabError):
                validate_config(candidate, environment_ids)
        for value in (1, 100_000_000):
            candidate = _copy(SMALL_CONFIG)
            candidate["max_vm_steps"] = value
            validate_config(candidate, environment_ids)
        for value in (1, 61):
            candidate = _copy(SMALL_CONFIG)
            candidate["generations"] = value
            candidate["phases"][0]["generations"] = value
            with self.assertRaises(LabError):
                validate_config(candidate, environment_ids)
        for value in (-1, MAX_INT + 1):
            candidate = _copy(SMALL_CONFIG)
            candidate["seed"] = value
            with self.assertRaises(LabError):
                validate_config(candidate, environment_ids)

        for count in (0, 5):
            candidate = _copy(SMALL_CONFIG)
            candidate["phases"] = [
                {"environment": "steady", "generations": 1, "priority": "flow"}
                for _ in range(count)]
            with self.assertRaises(LabError):
                validate_config(candidate, environment_ids)
        for priority in (None, "invalid", 1, []):
            candidate = _copy(SMALL_CONFIG)
            candidate["phases"][0]["priority"] = priority
            with self.assertRaises(LabError):
                validate_config(candidate, environment_ids)

        small_config = _copy(SMALL_CONFIG)
        small_config["max_vm_steps"] = 5_000_000
        for seeds in ([], [1, 1], [-1], [MAX_INT + 1], list(range(11))):
            with self.subTest(seeds=seeds), self.assertRaises(LabError):
                experiment(DATASET, small_config, seeds)
        for seed in (0, MAX_INT):
            result = experiment(DATASET, small_config, [seed])
            self.assertEqual(result["seeds"], [seed])

    def test_cli_malformed_utf8_json_and_no_input_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            workload_path = temp / "bad-workload.json"
            genome_path = temp / "genome.json"
            workload_path.write_bytes(b"\xff")
            genome_path.write_text('[["const",0,0]]\n', encoding="utf-8")
            before = {path.name: path.read_bytes() for path in temp.iterdir()}
            command = [sys.executable, "-m", "software_evolution_lab",
                       "evaluate", str(workload_path), str(genome_path)]
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertTrue(result.stderr.startswith("error:"))
            self.assertNotIn("Traceback", result.stderr)

            workload_path.write_text("{", encoding="utf-8")
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(genome_path.read_bytes(), before["genome.json"])
            self.assertEqual({path.name for path in temp.iterdir()},
                             {"bad-workload.json", "genome.json"})

    def test_input_file_regular_and_size_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with self.assertRaisesRegex(LabError, "regular file"):
                core.load_json(path)
            too_large = path / "too-large.json"
            too_large.write_bytes(b" " * (2 * 1024 * 1024 + 1))
            with self.assertRaisesRegex(LabError, "exceeds"):
                core.load_json(too_large)


class VirtualMachineAndSchedulerBoundaryTests(unittest.TestCase):
    def test_genome_length_opcode_arity_register_and_constant_edges(self):
        one = [["const", 0, -1000]]
        twenty_four = [["const", 0, 1000] for _ in range(24)]
        self.assertEqual(execute(one, [0] * 8), (-1000, 1))
        self.assertEqual(execute(twenty_four, [0] * 8), (1000, 24))
        for genome in ([], [["const", 0, 0]] * 25):
            with self.subTest(length=len(genome)), self.assertRaises(LabError):
                validate_genome(genome)

        valid = {
            "const": ["const", 0, 0],
            "mov": ["mov", 0, 0],
            "neg": ["neg", 0, 0],
            "abs": ["abs", 0, 0],
            "add": ["add", 0, 0, 0],
            "sub": ["sub", 0, 0, 0],
            "mul": ["mul", 0, 0, 0],
            "min": ["min", 0, 0, 0],
            "max": ["max", 0, 0, 0],
            "div": ["div", 0, 0, 0],
            "lt": ["lt", 0, 0, 0],
        }
        for opcode, instruction in valid.items():
            for malformed in (instruction[:-1], instruction + [0]):
                with self.subTest(opcode=opcode, malformed=malformed), self.assertRaises(LabError):
                    validate_genome([malformed])
            validate_genome([instruction])

        for register in (0, 11):
            validate_genome([["mov", register, register]])
        for register in (-1, 12, True):
            with self.subTest(register=register), self.assertRaises(LabError):
                validate_genome([["mov", register, 0]])
            with self.subTest(source=register), self.assertRaises(LabError):
                validate_genome([["neg", 0, register]])
        for constant in (-1000, 1000):
            validate_genome([["const", 0, constant]])
        for constant in (-1001, 1001, True):
            with self.subTest(constant=constant), self.assertRaises(LabError):
                validate_genome([["const", 0, constant]])

    def test_features_scratch_registers_saturation_aliases_and_fresh_calls(self):
        features = [1_000_001, -1_000_001, 3, 4, 5, 6, 7, 8]
        for index, value in enumerate(features):
            expected = max(-1_000_000, min(1_000_000, value))
            self.assertEqual(execute([["mov", 0, index]], features), (expected, 1))
        for register in range(8, 12):
            self.assertEqual(execute([["mov", 0, register]], [9] * 8), (0, 1))

        self.assertEqual(execute([["add", 0, 0, 1]],
                                 [1_000_000, 1_000_000, 0, 0, 0, 0, 0, 0]),
                         (1_000_000, 1))
        self.assertEqual(execute([["add", 1, 1, 2], ["mov", 0, 1]],
                                 [0, 3, 7, 0, 0, 0, 0, 0]), (10, 2))
        self.assertEqual(execute([["const", 8, 17], ["mov", 0, 8]], [0] * 8),
                         (17, 2))
        self.assertEqual(execute([["mov", 0, 8]], [0] * 8), (0, 1))

    def test_all_signed_division_combinations_and_zero(self):
        for numerator, denominator, expected in (
                (7, 3, 2), (7, -3, -2), (-7, 3, -2), (-7, -3, 2),
                (-7, 0, 0)):
            features = [0, numerator, denominator, 0, 0, 0, 0, 0]
            self.assertEqual(execute([["div", 0, 1, 2]], features),
                             (expected, 1))

    def test_hostile_genome_and_ascii_tie_behavior(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "marker"
            with self.assertRaises(LabError):
                validate_genome([["exec", 0, f"open({str(marker)!r},'w')"]])
            self.assertFalse(marker.exists())

        workload = {"id": "ties", "jobs": [
            _job("z", release=0, duration=1),
            _job("A", release=0, duration=1),
        ]}
        result = dispatch(workload, [["const", 0, 0]])
        self.assertEqual([row["id"] for row in result["schedule"]], ["A", "z"])
        self.assertEqual((result["evaluations"], result["decisions"],
                          result["vm_steps"]), (3, 2, 3))

    def test_scheduler_staggered_arrivals_and_exact_vm_work(self):
        workload = {"id": "arrival-check", "jobs": [
            _job("a", release=0, duration=5),
            _job("b", release=0, duration=1),
            _job("c", release=3, duration=1),
        ]}
        result = dispatch(workload, [["const", 0, 0]])
        self.assertEqual([row["id"] for row in result["schedule"]], ["a", "b", "c"])
        self.assertEqual(result["evaluations"], 5)
        self.assertEqual(result["vm_steps"], 5)
        self.assertEqual(result["decisions"], 3)
        self.assertEqual([row["start"] for row in result["schedule"]], [0, 5, 6])

        idle = {"id": "idle-check", "jobs": [
            _job("later", release=50, duration=2),
        ]}
        idle_result = dispatch(idle, [["const", 0, 0]])
        self.assertEqual(idle_result["schedule"][0]["start"], 50)
        self.assertEqual((idle_result["evaluations"], idle_result["vm_steps"]), (1, 1))


class DeterministicEvolutionLifecycleTests(unittest.TestCase):
    def test_forced_rejection_sampling_and_stream_separation(self):
        class FakeDigest:
            def __init__(self, value):
                self.value = value.to_bytes(32, "big")

            def digest(self):
                return self.value

        stream = Stream(7, "fixture")
        with mock.patch.object(core.hashlib, "sha256",
                               side_effect=[FakeDigest((1 << 256) - 1),
                                            FakeDigest(5)]) as digest:
            self.assertEqual(stream.randbelow(3), 2)
        self.assertEqual(stream.counter, 2)
        self.assertEqual(digest.call_count, 2)
        self.assertNotEqual(Stream(684, "init").randbelow(1 << 32),
                            Stream(684, "evolve").randbelow(1 << 32))

    def test_initial_seed_genomes_and_seeded_random_suffix(self):
        population_a = _initial_population(11, 8)
        population_b = _initial_population(23, 8)
        expected = [
            [["mov", 0, 6], ["neg", 0, 0]],
            [["neg", 0, 1]],
            [["neg", 0, 7]],
            [["neg", 0, 2]],
            [["mov", 0, 3]],
        ]
        self.assertEqual([item["genome"] for item in population_a[:5]], expected)
        self.assertEqual([item["genome"] for item in population_b[:5]], expected)
        self.assertNotEqual([item["genome"] for item in population_a[5:]],
                            [item["genome"] for item in population_b[5:]])
        self.assertTrue(all(1 <= len(item["genome"]) <= 8
                            for item in population_a[5:]))

    def test_priority_and_species_diversity_order_and_replacement_sampling(self):
        items = [
            {"id": 0, "objectives": [8, 2, 3, 2], "rank": 0, "species": "a"},
            {"id": 1, "objectives": [4, 8, 1, 1], "rank": 0, "species": "a"},
            {"id": 2, "objectives": [5, 5, 2, 1], "rank": 0, "species": "b"},
        ]
        self.assertEqual([i["id"] for i in sorted(
            items, key=lambda x: core._priority_key(x, "flow"))], [1, 2, 0])
        self.assertEqual([i["id"] for i in sorted(
            items, key=lambda x: core._priority_key(x, "tardiness"))], [0, 2, 1])
        self.assertEqual([i["id"] for i in sorted(
            items, key=lambda x: core._priority_key(x, "cost"))], [1, 2, 0])
        ordered = [items[0], items[1], items[2]]
        self.assertEqual([i["id"] for i in core._species_diverse_order(ordered)],
                         [0, 2, 1])

        class SameDraws:
            def __init__(self):
                self.spans = []

            def randbelow(self, span):
                self.spans.append(span)
                return 1

        same = SameDraws()
        winner = core._tournament(items, same)
        self.assertEqual(winner["id"], 1)
        self.assertEqual(same.spans, [3, 3])
        tied = [
            {"id": 4, "objectives": [1, 1, 1, 1], "rank": 0, "species": "x"},
            {"id": 3, "objectives": [1, 1, 1, 1], "rank": 0, "species": "x"},
        ]
        ordered_tie = sorted(tied, key=lambda item: core._priority_key(item, "flow"))
        self.assertEqual([item["id"] for item in ordered_tie], [3, 4])

        class TieDraws:
            def __init__(self):
                self.calls = 0

            def randbelow(self, span):
                value = (1, 0)[self.calls]
                self.calls += 1
                return value

        self.assertEqual(core._tournament(ordered_tie, TieDraws())["id"], 3)

    def test_crossover_empty_fallback_and_noop_point_mutation_draw_order(self):
        first = {"id": 0, "genome": [["const", 0, 0]], "digest": "a"}
        second = {"id": 1, "genome": [["const", 0, 4]], "digest": "b"}

        class Scripted:
            def __init__(self, values):
                self.values = list(values)
                self.spans = []

            def randbelow(self, span):
                self.spans.append(span)
                value = self.values.pop(0)
                if not 0 <= value < span:
                    raise AssertionError((value, span))
                return value

        rng = Scripted([0, 0, 0, 0, 1, 3, 0, 1, 20])
        child = _child(first, [first, second], rng, 2, 1)
        self.assertEqual(child["genome"], first["genome"])
        self.assertEqual(child["operator"], "point")
        self.assertEqual(child["effective_operator"], "point")
        self.assertEqual(rng.spans, [100, 2, 2, 2, 2, 4, 1, 2, 41])

        full_a = {"id": 0, "genome": [["const", 0, 0] for _ in range(24)],
                  "digest": "full-a"}
        full_b = {"id": 1, "genome": [["const", 0, 1] for _ in range(24)],
                  "digest": "full-b"}
        truncation = Scripted([0, 0, 0, 24, 0, 3, 0, 1, 20])
        truncated = _child(full_a, [full_a, full_b], truncation, 2, 1)
        self.assertEqual(len(truncated["genome"]), 24)
        self.assertEqual(truncated["operator"], "point")
        self.assertEqual(truncated["effective_operator"], "point")

    def test_crossover_prefix_suffix_boundary_matrix(self):
        first_genome = [["const", 0, 0], ["const", 1, 1]]
        second_genome = [["const", 2, 2], ["const", 3, 3]]
        first = {"id": 0, "genome": first_genome, "digest": "a"}
        second = {"id": 1, "genome": second_genome, "digest": "b"}

        class Scripted:
            def __init__(self, values):
                self.values = list(values)
                self.spans = []

            def randbelow(self, span):
                value = self.values.pop(0)
                self.spans.append(span)
                if not 0 <= value < span:
                    raise AssertionError((value, span))
                return value

        for cut_a in range(len(first_genome) + 1):
            for cut_b in range(len(second_genome) + 1):
                with self.subTest(cut_a=cut_a, cut_b=cut_b):
                    expected = first_genome[:cut_a] + second_genome[cut_b:]
                    if not expected:
                        expected = [first_genome[0]]
                    rng = Scripted([0, 0, 0, cut_a, cut_b, 3, 0, 1,
                                    expected[0][2] + 20])
                    child = _child(first, [second], rng, 2, 1)
                    self.assertEqual(child["genome"], expected)
                    self.assertEqual(rng.spans,
                                     [100, 1, 1, 3, 3, 4, len(expected), 2, 41])

    def test_each_mutation_branch_has_valid_output_and_expected_draws(self):
        class Scripted:
            def __init__(self, values):
                self.values = list(values)
                self.spans = []

            def randbelow(self, span):
                value = self.values.pop(0)
                self.spans.append(span)
                if not 0 <= value < span:
                    raise AssertionError((value, span))
                return value

        original = [["const", 0, 5], ["const", 1, 6]]
        cases = (
            ("replace", [0, 0, 0, 0, 20], [4, 2, 11, 12, 41],
             [["const", 0, 0], original[1]]),
            ("insert", [1, 2, 1, 1, 3], [4, 3, 11, 12, 12],
             [original[0], original[1], ["mov", 1, 3]]),
            ("delete", [2, 0], [4, 2], [original[1]]),
            ("point", [3, 0, 1, 25], [4, 2, 2, 41], original),
        )
        for requested, draws, spans, expected in cases:
            with self.subTest(operator=requested):
                rng = Scripted(draws)
                mutated, actual_requested, effective = _mutate(original, rng)
                self.assertEqual((actual_requested, effective), (requested, requested))
                self.assertEqual(mutated, expected)
                self.assertEqual(rng.spans, spans)
                validate_genome(mutated)
        self.assertEqual(original, [["const", 0, 5], ["const", 1, 6]])

    def test_run_birth_identity_elites_parentage_and_reverse_lineage(self):
        report = evolve(DATASET, SMALL_CONFIG, "evolve")
        first, second = report["generations"]
        first_individuals = {item["id"]: item for item in first["individuals"]}
        second_ids = {item["id"] for item in second["individuals"]}
        self.assertEqual(len(second_ids), SMALL_CONFIG["population"])
        self.assertEqual(sorted(birth["id"] for birth in report["births"]),
                         list(range(len(report["births"]))))
        record = {birth["id"]: birth for birth in report["births"]}

        def flow_key(item):
            flow, tardy, steps, size = item["objectives"]
            return (item["rank"], flow, tardy, steps, size, item["id"])

        elite = min(first["individuals"], key=flow_key)
        self.assertIn(elite["id"], second_ids)
        survivor = next(item for item in second["individuals"] if item["id"] == elite["id"])
        self.assertEqual(survivor["genome"], elite["genome"])
        self.assertEqual(record[elite["id"]]["digest"], elite["digest"])

        prior_ids = set(first_individuals)
        children = {}
        for birth in report["births"]:
            children[birth["id"]] = []
            if birth["born_generation"] == 0:
                self.assertEqual(birth["parents"], [])
            else:
                self.assertLessEqual(set(birth["parents"]), prior_ids)
                self.assertLess(birth["born_generation"], len(report["generations"]))
                for parent in birth["parents"]:
                    children[parent].append(birth["id"])
        for parent, offspring in children.items():
            expected = sorted(birth["id"] for birth in report["births"]
                              if parent in birth["parents"])
            self.assertEqual(sorted(offspring), expected)
        self.assertTrue(all(birth["born_generation"] < len(report["generations"])
                            for birth in report["births"]))

    def test_duplicate_genotype_identity_and_control_replacement_invariants(self):
        duplicate = [["const", 0, 7] for _ in range(24)]

        def same_population(seed, count):
            return [{"id": index, "genome": _copy(duplicate),
                     "digest": canonical_digest(duplicate)} for index in range(count)]

        with mock.patch.object(core, "_initial_population", side_effect=same_population):
            for arm in ("frozen", "random"):
                report = evolve(DATASET, SMALL_CONFIG, arm)
                first = report["generations"][0]["individuals"]
                self.assertEqual(len({item["digest"] for item in first}), 1)
                self.assertEqual(len({item["id"] for item in first}), 8)
                if arm == "frozen":
                    self.assertEqual(len(report["births"]), 8)
                    self.assertEqual(report["generations"][0]["individuals"],
                                     report["generations"][1]["individuals"])
                else:
                    self.assertEqual(len(report["births"]), 16)
                    new_ids = {item["id"] for item in report["generations"][1]["individuals"]}
                    self.assertEqual(new_ids, set(range(8, 16)))
                    for birth in report["births"][8:]:
                        self.assertEqual(birth["parents"], [])
                        self.assertEqual(birth["born_generation"], 1)

    def test_species_extinction_and_reappearance_from_controlled_events(self):
        species_a = [["const", 0, 0]]
        species_b = [["mov", 0, 0]]
        self.assertNotEqual(species_signature(species_a), species_signature(species_b))
        initial = [{"id": index,
                    "genome": _copy(species_b if index == 7 else species_a),
                    "digest": canonical_digest(species_b if index == 7 else species_a)}
                   for index in range(8)]

        def scripted_child(first, order, rng, birth_id, generation):
            genome = species_a if generation == 1 or birth_id != 15 else species_b
            return {"id": birth_id, "genome": _copy(genome),
                    "digest": canonical_digest(genome), "parents": [first["id"]],
                    "born_generation": generation, "operator": "point",
                    "effective_operator": "point", "crossover": False}

        with mock.patch.object(core, "_initial_population", return_value=_copy(initial)), \
                mock.patch.object(core, "_child", side_effect=scripted_child):
            config = dict(SMALL_CONFIG, generations=3,
                          phases=[{"environment": "steady", "generations": 3,
                                   "priority": "flow"}])
            report = evolve(DATASET, config, "evolve")
        events = [generation["species_events"] for generation in report["generations"]]
        b_id = species_signature(species_b)[1]
        self.assertIn(b_id, events[0]["born"])
        self.assertIn(b_id, events[1]["extinct"])
        self.assertIn(b_id, events[2]["reappeared"])

    def test_population_summaries_independently_recomputed_and_validation_tie(self):
        same = [["const", 0, 0]]
        population = [{"id": index, "genome": _copy(same),
                       "digest": canonical_digest(same)} for index in range(8)]
        with mock.patch.object(core, "_initial_population", return_value=population):
            report = evolve(DATASET, SMALL_CONFIG, "frozen")
        for generation in report["generations"]:
            raw = generation["individuals"]
            for key, index in (("best_flow", 0), ("best_tardiness", 1),
                               ("best_steps", 2)):
                self.assertEqual(generation["summary"][key],
                                 min(item["objectives"][index] for item in raw))
            for key, index in (("median_flow", 0), ("median_tardiness", 1),
                               ("median_steps", 2)):
                values = sorted(item["objectives"][index] for item in raw)
                expected = {"numerator": values[3] + values[4], "denominator": 2}
                self.assertEqual(generation["summary"][key], expected)
        self.assertEqual(report["phase_champions"][0]["id"], 0)
        self.assertEqual(len(report["validation"]), 8)


class ReportAndCommandLineClosureTests(unittest.TestCase):
    def _write_inputs(self, directory):
        directory = Path(directory)
        workload = directory / "workload.json"
        genome = directory / "genome.json"
        dataset = directory / "dataset.json"
        config = directory / "config.json"
        workload.write_text(json.dumps(SAMPLE_WORKLOAD), encoding="utf-8")
        genome.write_text('[["neg",0,2],["mul",0,0,3]]\n', encoding="utf-8")
        dataset.write_text(json.dumps(DATASET), encoding="utf-8")
        config.write_text(json.dumps(SMALL_CONFIG), encoding="utf-8")
        return workload, genome, dataset, config

    def _cli(self, args):
        return subprocess.run([sys.executable, "-m", "software_evolution_lab", *args],
                              cwd=ROOT, capture_output=True, text=True)

    def test_cli_evaluate_export_run_all_arms_and_formats(self):
        with tempfile.TemporaryDirectory() as directory:
            workload, genome, dataset, config = self._write_inputs(directory)
            before = {path.name: path.read_bytes() for path in Path(directory).iterdir()}
            evaluated = self._cli(["evaluate", str(workload), str(genome), "--format", "json"])
            self.assertEqual(evaluated.returncode, 0, evaluated.stderr)
            expected = dispatch(SAMPLE_WORKLOAD, json.loads(genome.read_text()))
            self.assertEqual(json.loads(evaluated.stdout), expected)
            textual = self._cli(["evaluate", str(workload), str(genome), "--format", "text"])
            self.assertEqual(textual.returncode, 0, textual.stderr)
            self.assertIn("flow:", textual.stdout)

            for arm in ("evolve", "random", "frozen"):
                result = self._cli(["run", str(dataset), str(config), "--arm", arm,
                                    "--format", "json"])
                self.assertEqual(result.returncode, 0, (arm, result.stderr))
                self.assertEqual(json.loads(result.stdout)["arm"], arm)

            for output_format in ("text", "csv", "html"):
                result = self._cli(["run", str(dataset), str(config), "--arm", "frozen",
                                    "--format", output_format])
                self.assertEqual(result.returncode, 0, (output_format, result.stderr))
                if output_format == "csv":
                    self.assertEqual(next(csv.reader(io.StringIO(result.stdout))),
                                     list(CSV_COLUMNS))
                elif output_format == "html":
                    self.assertIn("<!doctype html>", result.stdout.lower())
                else:
                    self.assertIn("synthetic", result.stdout)

            exported = self._cli(["export", str(genome)])
            self.assertEqual(exported.returncode, 0, exported.stderr)
            compile(exported.stdout, "<cli-export>", "exec")
            bad_genome = Path(directory) / "bad-genome.json"
            bad_genome.write_text('[["unknown",0,0]]', encoding="utf-8")
            invalid_export = self._cli(["export", str(bad_genome)])
            self.assertEqual(invalid_export.returncode, 2)
            self.assertEqual(invalid_export.stdout, "")
            self.assertTrue(invalid_export.stderr.startswith("error:"))
            self.assertEqual({path.name: path.read_bytes() for path in Path(directory).iterdir()
                              if path.name in before}, before)
            self.assertEqual({path.name for path in Path(directory).iterdir()},
                             set(before) | {"bad-genome.json"})

    def test_cli_experiment_champion_studio_and_invalid_report_references(self):
        with tempfile.TemporaryDirectory() as directory:
            workload, genome, dataset, config = self._write_inputs(directory)
            experiment_json = self._cli(["experiment", str(dataset), str(config),
                                         "--seeds", "11", "--format", "json"])
            self.assertEqual(experiment_json.returncode, 0, experiment_json.stderr)
            report = json.loads(experiment_json.stdout)
            self.assertEqual(report["seeds"], [11])
            self.assertEqual(report["arms"], ["evolve", "random", "frozen"])
            report_path = Path(directory) / "experiment-report.json"
            report_path.write_text(experiment_json.stdout, encoding="utf-8")

            for output_format in ("text", "csv", "html"):
                result = self._cli(["experiment", str(dataset), str(config),
                                    "--seeds", "11", "--format", output_format])
                self.assertEqual(result.returncode, 0, (output_format, result.stderr))
                if output_format == "text":
                    self.assertIn("Runs retained: 3", result.stdout)
                    self.assertIn("synthetic", result.stdout)
                elif output_format == "csv":
                    rows = list(csv.DictReader(io.StringIO(result.stdout)))
                    self.assertEqual(len(rows), 6)
                    self.assertEqual(tuple(rows[0]), CSV_COLUMNS)
                else:
                    self.assertIn("Evolution Lab report", result.stdout)

            champion = report["runs"][0]["phase_champions"][0]
            extracted = self._cli(["champion", str(report_path), "--arm", "evolve",
                                   "--seed", "11", "--phase", "0"])
            self.assertEqual(extracted.returncode, 0, extracted.stderr)
            self.assertEqual(json.loads(extracted.stdout), champion["genome"])

            studio = self._cli(["studio", str(report_path)])
            self.assertEqual(studio.returncode, 0, studio.stderr)
            self.assertIn("Evolution Studio", studio.stdout)
            self.assertIn("report-data", studio.stdout)

            broken = _copy(report)
            broken["runs"][0]["phase_champions"][0]["digest"] = "0" * 64
            bad_report = Path(directory) / "bad-report.json"
            bad_report.write_text(json.dumps(broken), encoding="utf-8")
            invalid_champion = self._cli(["champion", str(bad_report),
                                          "--arm", "evolve", "--seed", "11"])
            self.assertEqual(invalid_champion.returncode, 2)
            self.assertEqual(invalid_champion.stdout, "")
            self.assertNotIn("Traceback", invalid_champion.stderr)
            broken["runs"][0]["births"][0]["id"] = []
            bad_report.write_text(json.dumps(broken), encoding="utf-8")
            invalid_studio = self._cli(["studio", str(bad_report)])
            self.assertEqual(invalid_studio.returncode, 2)
            self.assertEqual(invalid_studio.stdout, "")
            self.assertNotIn("Traceback", invalid_studio.stderr)

            duplicate = self._cli(["experiment", str(dataset), str(config),
                                   "--seeds", "11,11"])
            self.assertEqual(duplicate.returncode, 2)
            self.assertEqual(duplicate.stdout, "")
            malformed_args = self._cli(["evaluate", str(workload)])
            self.assertEqual(malformed_args.returncode, 2)
            self.assertNotIn("Traceback", malformed_args.stderr)

    def test_cli_broken_pipe_is_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            _, _, dataset, config = self._write_inputs(directory)
            process = subprocess.Popen(
                [sys.executable, "-m", "software_evolution_lab", "run",
                 str(dataset), str(config), "--arm", "evolve", "--format", "json"],
                cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            assert process.stdout is not None
            process.stdout.close()
            returncode = process.wait(timeout=60)
            stderr = process.stderr.read().decode("utf-8") if process.stderr else ""
            if process.stderr:
                process.stderr.close()
            self.assertEqual(returncode, 0, f"child stderr: {stderr!r}")
            self.assertNotIn("Traceback", stderr)

    def test_windows_closed_pipe_oserror_and_unrelated_io_errors(self):
        class FailingStdout:
            def __init__(self, fail_at=None, error=None):
                self.fail_at = fail_at
                self.error = error
                self.close_called = False

            def _fail(self, stage):
                if self.fail_at == stage:
                    raise self.error

            def reconfigure(self, **kwargs):
                self._fail("reconfigure")

            def write(self, text):
                self._fail("write")

            def flush(self):
                self._fail("flush")

            def close(self):
                self.close_called = True

        with tempfile.TemporaryDirectory() as directory:
            genome_path = Path(directory) / "genome.json"
            genome_path.write_text('[["const",0,1]]', encoding="utf-8")

            for stage in ("reconfigure", "write", "flush"):
                with self.subTest(stage=stage):
                    error = OSError(errno.EINVAL, "The pipe is being closed")
                    error.winerror = 232
                    self.assertEqual((type(error), error.errno, error.winerror),
                                     (OSError, errno.EINVAL, 232))
                    stdout = FailingStdout(stage, error)
                    stderr = io.StringIO()
                    with mock.patch.object(cli.sys, "stdout", stdout), \
                            mock.patch.object(cli.sys, "stderr", stderr), \
                            mock.patch.object(cli, "_redirect_stdout_to_devnull") as redirect:
                        result = cli.main(["export", str(genome_path)])
                    self.assertEqual(result, 0)
                    redirect.assert_called_once_with()
                    self.assertFalse(stdout.close_called)
                    self.assertEqual(stderr.getvalue(), "")

            error_without_winerror = OSError(errno.EINVAL, "Invalid argument")
            self.assertIsNone(getattr(error_without_winerror, "winerror", None))
            stdout = FailingStdout("write", error_without_winerror)
            stderr = io.StringIO()
            with mock.patch.object(cli.sys, "stdout", stdout), \
                    mock.patch.object(cli.sys, "stderr", stderr), \
                    mock.patch.object(cli, "_windows_stdout_is_pipe",
                                      return_value=True) as verify_pipe, \
                    mock.patch.object(cli, "_redirect_stdout_to_devnull") as redirect:
                result = cli.main(["export", str(genome_path)])
            self.assertEqual(result, 0)
            verify_pipe.assert_called_once_with()
            redirect.assert_called_once_with()
            self.assertEqual(stderr.getvalue(), "")

            stdout = FailingStdout("write", OSError(errno.EINVAL, "Invalid argument"))
            stderr = io.StringIO()
            with mock.patch.object(cli.sys, "stdout", stdout), \
                    mock.patch.object(cli.sys, "stderr", stderr), \
                    mock.patch.object(cli, "_windows_stdout_is_pipe",
                                      return_value=False) as verify_pipe, \
                    mock.patch.object(cli, "_redirect_stdout_to_devnull") as redirect:
                result = cli.main(["export", str(genome_path)])
            self.assertEqual(result, 2)
            verify_pipe.assert_called_once_with()
            redirect.assert_not_called()
            self.assertIn("Invalid argument", stderr.getvalue())

            stdout = FailingStdout("write", OSError(errno.EIO, "unrelated I/O failure"))
            stderr = io.StringIO()
            with mock.patch.object(cli.sys, "stdout", stdout), \
                    mock.patch.object(cli.sys, "stderr", stderr), \
                    mock.patch.object(cli, "_windows_stdout_is_pipe") as verify_pipe, \
                    mock.patch.object(cli, "_redirect_stdout_to_devnull") as redirect:
                result = cli.main(["export", str(genome_path)])
            self.assertEqual(result, 2)
            verify_pipe.assert_not_called()
            redirect.assert_not_called()
            self.assertIn("unrelated I/O failure", stderr.getvalue())

            stderr = io.StringIO()
            with mock.patch.object(cli, "load_dataset",
                                   side_effect=OSError(errno.EINVAL, "input I/O failure")), \
                    mock.patch.object(cli.sys, "stderr", stderr), \
                    mock.patch.object(cli, "_windows_stdout_is_pipe",
                                      return_value=True) as verify_pipe, \
                    mock.patch.object(cli, "_redirect_stdout_to_devnull") as redirect:
                result = cli.main(["run", "dataset.json", "config.json"])
            self.assertEqual(result, 2)
            verify_pipe.assert_not_called()
            redirect.assert_not_called()
            self.assertIn("input I/O failure", stderr.getvalue())

    def test_report_size_boundary_rejects_instead_of_truncating(self):
        small = evolve(DATASET, SMALL_CONFIG, "frozen")
        small["padding"] = ""
        base_length = len(render(small, "json").encode("utf-8"))
        pad_length = MAX_REPORT - base_length
        self.assertGreater(pad_length, 0)
        small["padding"] = "x" * pad_length
        exact = render(small, "json")
        self.assertEqual(len(exact.encode("utf-8")), MAX_REPORT)
        small["padding"] += "x"
        with self.assertRaisesRegex(LabError, "16 MiB"):
            render(small, "json")

    def test_csv_rows_text_limitations_html_escaping_and_studio_rejection(self):
        report = evolve(DATASET, SMALL_CONFIG, "frozen")
        output = render(report, "json")
        self.assertTrue(output.endswith("\n"))
        self.assertEqual(output.encode("utf-8").count(b"\r\n"), 0)
        self.assertEqual(output, render(report, "json"))
        self.assertEqual(hashlib.sha256(output.encode("utf-8")).hexdigest(),
                         "ce0173ca9a92f86073b8074d9c3251f61f33267411e93fefd601d2f4fdd5ca42")

        rows = list(csv.DictReader(io.StringIO(render(report, "csv"))))
        self.assertEqual(tuple(rows[0]), CSV_COLUMNS)
        self.assertEqual(len(rows), len(report["generations"]))
        for row, generation in zip(rows, report["generations"]):
            summary = generation["summary"]
            expected = {
                "seed": report["seed"], "arm": report["arm"],
                "generation": generation["index"], "phase": generation["phase"],
                "environment": generation["environment"],
                "best_flow": summary["best_flow"],
                "median_flow_numerator": summary["median_flow"]["numerator"],
                "median_flow_denominator": summary["median_flow"]["denominator"],
                "best_tardiness": summary["best_tardiness"],
                "median_tardiness_numerator": summary["median_tardiness"]["numerator"],
                "median_tardiness_denominator": summary["median_tardiness"]["denominator"],
                "best_steps": summary["best_steps"],
                "median_steps_numerator": summary["median_steps"]["numerator"],
                "median_steps_denominator": summary["median_steps"]["denominator"],
                "species_count": generation["species_count"],
                "distinct_genomes": generation["distinct_genomes"],
                "front_size": generation["front_size"],
                "vm_steps": generation["vm_steps"],
                "cumulative_vm_steps": generation["cumulative_vm_steps"],
            }
            self.assertEqual(row, {key: str(value) for key, value in expected.items()})

        summary = render(report, "text")
        self.assertIn("Held-out data are synthetic", summary)
        self.assertIn("Validation phase champions", summary)
        poisoned = _copy(report)
        poisoned["extra"] = "</script><script>window.pwned=1</script>&\u2028"
        studio = render_studio(poisoned)
        static_html = render(poisoned, "html")
        self.assertNotIn("</script><script>", studio)
        self.assertNotIn("</script><script>", static_html)
        self.assertNotIn("innerHTML", studio)
        self.assertNotIn("eval(", studio)
        self.assertIn("\\u003c/script\\u003e", studio)
        self.assertNotIn("https://", studio)
        self.assertIn("No generation data is present", studio)

        for invalid in (None, [], {"schema_version": 2}, {"schema_version": 1}):
            with self.subTest(invalid=invalid), self.assertRaises(LabError):
                render_studio(invalid)

        empty_report = {
            "schema_version": 1, "mode": "experiment", "dataset_digest": "0" * 64,
            "config_digest": "0" * 64, "config": {}, "seeds": [], "arms": [],
            "runs": [], "paired": [], "total_vm_steps": 0,
        }
        empty_studio = render_studio(empty_report)
        self.assertIn('id="empty" hidden', empty_studio)
        self.assertIn("else empty.hidden=false", empty_studio)

        payload_length = len(json.dumps(
            report, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8"))
        oversized = _copy(report)
        oversized["padding"] = "x" * (MAX_REPORT - payload_length + 1)
        with self.assertRaisesRegex(LabError, "16 MiB"):
            render_studio(oversized)

    def test_independent_execution_sequence_observes_all_training_before_heldout(self):
        events = []
        original_eval = core._evaluate_champions

        def observe_heldout(dataset, champions, meter=None):
            events.append(("held_out_start", len(champions)))
            return original_eval(dataset, champions, meter)

        original_execute = core.execute

        def observe_execute(genome, features):
            active = core._ACTIVE_METER.get()
            phase = active[1] if active else "unmetered"
            events.append((phase, len(genome)))
            return original_execute(genome, features)

        with mock.patch.object(core, "_evaluate_champions", side_effect=observe_heldout), \
                mock.patch.object(core, "execute", side_effect=observe_execute):
            report = experiment(DATASET, SMALL_CONFIG, [11])
        first_heldout = next(i for i, event in enumerate(events)
                             if event[0] == "held_out_start")
        self.assertTrue(all(event[0] in ("training", "probes", "validation")
                            for event in events[:first_heldout]))
        expected_validation_calls = sum(
            run["validation_candidate_evaluations"] for run in report["runs"])
        self.assertEqual(sum(event[0] == "validation"
                             for event in events[:first_heldout]),
                         expected_validation_calls)
        self.assertEqual(sum(event[0] == "held_out_start" for event in events), 3)
        self.assertEqual(len(report["runs"]), 3)


if __name__ == "__main__":
    unittest.main()
