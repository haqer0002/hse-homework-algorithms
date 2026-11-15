"""Порядковые статистики, повторы и проверка выбора только нужной части"""

import ast
import subprocess
import sys
import unittest
from itertools import pairwise, product
from pathlib import Path
from random import Random
from unittest.mock import patch

from . import solution
from .solution import kth_largest


class NoSortList(list):
    def sort(self, *args, **kwargs):
        raise AssertionError("Sorting is not allowed")

    def copy(self):
        return NoSortList(self)


class KthLargestTests(unittest.TestCase):
    def test_examples(self) -> None:
        self.assertEqual(kth_largest([3, 2, 1, 5, 6, 4], 2), 5)
        self.assertEqual(kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), 4)

    def test_single_element(self) -> None:
        self.assertEqual(kth_largest([0], 1), 0)
        self.assertEqual(kth_largest([-7], 1), -7)

    def test_first_and_last_rank(self) -> None:
        values = [4, -1, 9, 2, 9, 0]
        self.assertEqual(kth_largest(values, 1), 9)
        self.assertEqual(kth_largest(values, len(values)), -1)

    def test_duplicates_count_as_separate_elements(self) -> None:
        values = [5, 5, 5, 3, 3, 1]
        for k, expected in enumerate((5, 5, 5, 3, 3, 1), 1):
            self.assertEqual(kth_largest(values, k), expected)

    def test_all_equal(self) -> None:
        self.assertEqual(kth_largest([7] * 50_000, 12_345), 7)

    def test_negative_zero_and_large_values(self) -> None:
        values = [0, -(10**100), 10**100, -2, 3, -2]
        for k, expected in enumerate(sorted(values, reverse=True), 1):
            self.assertEqual(kth_largest(values, k), expected)

    def test_sorted_and_reversed(self) -> None:
        for values in (list(range(20_000)), list(range(19_999, -1, -1))):
            for k in (1, 2, 10_000, 19_999, 20_000):
                self.assertEqual(kth_largest(values, k), 20_000 - k)

    def test_random_arrays_and_all_ranks(self) -> None:
        generator = Random(42)
        for size in (2, 3, 7, 31, 100):
            values = [generator.randrange(-1000, 1001) for _ in range(size)]
            expected = sorted(values, reverse=True)
            for k in range(1, size + 1):
                self.assertEqual(kth_largest(values, k), expected[k - 1])

    def test_input_unchanged(self) -> None:
        values = [3, 2, 3, 1, 2, 4, 5, 5, 6]
        before = values.copy()
        kth_largest(values, 4)
        self.assertEqual(values, before)

    def test_invalid_rank_and_empty_array(self) -> None:
        for values, k in (
            ([], 1),
            ([], 0),
            ([1], 0),
            ([1], 2),
            ([1, 2], -1),
            ([1, 2], 3),
        ):
            with self.subTest(values=values, k=k), self.assertRaises(ValueError):
                kth_largest(values, k)

    def test_all_small_arrays_and_ranks(self) -> None:
        count = 0
        for size in range(1, 7):
            for data in product((-1, 0, 1), repeat=size):
                expected = sorted(data, reverse=True)
                for k in range(1, size + 1):
                    self.assertEqual(kth_largest(list(data), k), expected[k - 1])
                    count += 1
        self.assertEqual(count, 6015)

    def test_sorting_is_not_used(self) -> None:
        with patch(
            "builtins.sorted", side_effect=AssertionError("Sorting is not allowed")
        ):
            self.assertEqual(kth_largest(NoSortList([3, 2, 1, 5, 6, 4]), 2), 5)

    def test_no_heap_or_sort_imports(self) -> None:
        for node in ast.walk(ast.parse(Path(solution.__file__).read_text())):
            if isinstance(node, ast.Import):
                self.assertFalse(
                    any(alias.name.startswith("heapq") for alias in node.names)
                )
            if isinstance(node, ast.ImportFrom):
                self.assertNotEqual(node.module, "heapq")
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    self.assertNotIn(
                        node.func.id, ("sorted", "merge_sort", "quick_sort")
                    )
                if isinstance(node.func, ast.Attribute):
                    self.assertNotEqual(node.func.attr, "sort")

    def test_only_the_selected_range_is_processed(self) -> None:
        values = [3, 2, 3, 1, 2, 4, 5, 5, 6]
        original_partition = solution.partition
        for k in (1, 4, 9):
            records = []

            def record(data, left, right, records=records):
                lower, upper = original_partition(data, left, right)
                records.append((left, right, lower, upper))
                return lower, upper

            with patch.object(solution, "partition", side_effect=record):
                result = kth_largest(values, k)
            self.assertEqual(result, sorted(values, reverse=True)[k - 1])
            target = len(values) - k
            for current, following in pairwise(records):
                left, right, lower, upper = current
                if target < lower:
                    self.assertEqual(following[:2], (left, lower))
                elif target >= upper:
                    self.assertEqual(following[:2], (upper, right))
                else:
                    self.fail("Search continued after the target was found")

    def test_cli(self) -> None:
        for input_data, expected in (
            ("3 2 1 5 6 4\n2\n", "5\n"),
            ("3 2 3 1 2 4 5 5 6\n4\n", "4\n"),
            ("-7\n1\n", "-7\n"),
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
            self.assertEqual(result.stdout, expected)
            self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
