"""Рекурсивные сортировки, границы разбиения и декоратор времени"""

import csv
import subprocess
import sys
import unittest
from io import StringIO
from itertools import product
from pathlib import Path
from random import Random
from unittest.mock import patch

from .solution import (
    benchmark,
    make_cases,
    merge,
    merge_sort,
    partition,
    quick_sort,
    timed,
)

SORTS = (merge_sort, quick_sort)


class RecursiveSortTests(unittest.TestCase):
    def check_sorts(self, values: list[int]) -> None:
        expected = sorted(values)
        before = values.copy()
        for function in SORTS:
            with self.subTest(function=function.__name__, values=values[:10]):
                result = function(values)
                self.assertEqual(result, expected)
                self.assertEqual(values, before)
                self.assertIsNot(result, values)

    def test_empty_and_single_element(self) -> None:
        self.check_sorts([])
        self.check_sorts([0])
        self.check_sorts([-1])

    def test_diagram_example(self) -> None:
        self.check_sorts([7, 2, 6, 2, 5, 1, 4, 9])

    def test_sorted_and_reversed(self) -> None:
        self.check_sorts(list(range(5000)))
        self.check_sorts(list(range(4999, -1, -1)))

    def test_duplicates(self) -> None:
        self.check_sorts([7] * 10_000)
        self.check_sorts([2, 1, 2, 0, 1, 0] * 1000)

    def test_negative_zero_and_large_values(self) -> None:
        self.check_sorts([0, -(10**100), 10**100, -3, 0, -1, 2])

    def test_odd_lengths(self) -> None:
        for size in (3, 5, 7, 9, 17, 33, 65):
            self.check_sorts(list(range(size, 0, -1)))

    def test_random_arrays(self) -> None:
        generator = Random(42)
        for size in (2, 3, 7, 31, 200, 1024):
            self.check_sorts(
                [generator.randrange(-10_000, 10_001) for _ in range(size)]
            )

    def test_all_small_arrays(self) -> None:
        count = 0
        for size in range(7):
            for values in product((-1, 0, 1), repeat=size):
                self.check_sorts(list(values))
                count += 1
        self.assertEqual(count, 1093)

    def test_results_are_independent(self) -> None:
        for function in SORTS:
            first = function([2, 1])
            first.append(99)
            self.assertEqual(function([2, 1]), [1, 2])

    def test_merge_respects_range_boundaries(self) -> None:
        for left, middle, right in ((1, 3, 6), (1, 1, 3), (1, 3, 3)):
            values = [999, 1, 5, 2, 4, 8, -999]
            before = values.copy()
            merge(values, [0] * len(values), left, middle, right)
            self.assertEqual(values[:left], before[:left])
            self.assertEqual(values[right:], before[right:])
            self.assertEqual(values[left:right], sorted(before[left:right]))

    def test_partition_groups_and_range_boundaries(self) -> None:
        for size in range(1, 6):
            for data in product((-1, 0, 1), repeat=size):
                values = [999, *data, -999]
                left, right = 1, size + 1
                pivot = values[(left + right) // 2]
                lower, upper = partition(values, left, right)
                self.assertTrue(left <= lower < upper <= right)
                self.assertTrue(all(value < pivot for value in values[left:lower]))
                self.assertTrue(all(value == pivot for value in values[lower:upper]))
                self.assertTrue(all(value > pivot for value in values[upper:right]))
                self.assertEqual(sorted(values[left:right]), sorted(data))
                self.assertEqual((values[0], values[-1]), (999, -999))

    def test_cli(self) -> None:
        for input_data, expected in (
            ("7 2 6 2 5 1 4 9\n", [1, 2, 2, 4, 5, 6, 7, 9]),
            ("\n", []),
            ("-2 0 -2\n", [-2, -2, 0]),
        ):
            result = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).resolve().with_name("solution.py")),
                ],
                input=input_data,
                cwd=Path(__file__).resolve().parents[2],
                text=True,
                capture_output=True,
                check=True,
                timeout=5,
            )
            self.assertEqual(
                result.stdout, f"mergesort: {expected}\nquicksort: {expected}\n"
            )
            self.assertEqual(result.stderr, "")


class TimingTests(unittest.TestCase):
    def test_result_arguments_and_elapsed_time(self) -> None:
        @timed
        def multiply(value, *, factor=2):
            return value * factor

        with patch(
            "homework_6.compare.solution.perf_counter", side_effect=(10.0, 10.125)
        ):
            result, elapsed = multiply(3, factor=4)
        self.assertEqual(result, 12)
        self.assertEqual(elapsed, 0.125)

    def test_metadata_and_result_identity(self) -> None:
        def identity(value):
            """Вернуть тот же объект."""
            return value

        decorated = timed(identity)
        self.assertEqual(decorated.__name__, identity.__name__)
        self.assertEqual(decorated.__doc__, identity.__doc__)
        values = [1, 2]
        result, elapsed = decorated(values)
        self.assertIs(result, values)
        self.assertGreaterEqual(elapsed, 0)

    def test_each_call_gets_its_own_measurement(self) -> None:
        function = timed(lambda: None)
        with patch(
            "homework_6.compare.solution.perf_counter",
            side_effect=(1.0, 1.25, 8.0, 8.5),
        ):
            self.assertEqual(function(), (None, 0.25))
            self.assertEqual(function(), (None, 0.5))

    def test_exception_is_not_hidden(self) -> None:
        error = ValueError("stop")

        @timed
        def fail():
            raise error

        with self.assertRaises(ValueError) as raised:
            fail()
        self.assertIs(raised.exception, error)


class BenchmarkTests(unittest.TestCase):
    def test_cases_are_reproducible_and_cover_different_inputs(self) -> None:
        cases = make_cases(200)
        self.assertEqual(cases, make_cases(200))
        self.assertEqual(len(cases), 6)
        self.assertTrue(all(len(values) == 200 for values in cases.values()))
        self.assertEqual(cases["sorted"], list(range(200)))
        self.assertEqual(cases["reversed"], list(range(199, -1, -1)))
        self.assertEqual(set(cases["all_equal"]), {7})
        self.assertLessEqual(len(set(cases["few_unique"])), 8)
        self.assertEqual(sorted(cases["random"]), list(range(200)))
        self.assertEqual(sorted(cases["almost_sorted"]), list(range(200)))

    def test_small_benchmark(self) -> None:
        results = benchmark(size=32, repeats=3)
        self.assertEqual([row[0] for row in results], list(make_cases(32)))
        for _, merge_time, quick_time in results:
            self.assertGreaterEqual(merge_time, 0)
            self.assertGreaterEqual(quick_time, 0)

    def test_invalid_parameters(self) -> None:
        for size, repeats in ((0, 1), (-1, 1), (1, 0), (1, -1)):
            with self.assertRaises(ValueError):
                benchmark(size, repeats)

    def test_benchmark_cli(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).resolve().with_name("solution.py")),
                "--benchmark",
                "--size",
                "25",
                "--repeats",
                "2",
            ],
            cwd=Path(__file__).resolve().parents[2],
            text=True,
            capture_output=True,
            check=True,
            timeout=5,
        )
        rows = list(csv.DictReader(StringIO(result.stdout)))
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(row["n"] == "25" and row["repeats"] == "2" for row in rows))
        self.assertTrue(
            all(
                float(row["merge_ms"]) >= 0 and float(row["quick_ms"]) >= 0
                for row in rows
            )
        )
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
