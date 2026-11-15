"""Итеративные сортировки на типичных и граничных входах"""

import ast
import subprocess
import sys
import unittest
from itertools import product
from pathlib import Path
from random import Random

from .solution import merge_sort, quick_sort

SORTS = (merge_sort, quick_sort)


class IterativeSortTests(unittest.TestCase):
    def check_sorts(self, values: list[int]) -> None:
        before = values.copy()
        expected = sorted(values)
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

    def test_two_elements(self) -> None:
        for values in ([2, 1], [1, 2], [1, 1]):
            self.check_sorts(values)

    def test_incomplete_last_block(self) -> None:
        for size in (3, 5, 7, 9, 17, 33, 65, 127, 129):
            self.check_sorts(list(range(size, 0, -1)))

    def test_duplicates(self) -> None:
        self.check_sorts([7] * 10_000)
        self.check_sorts([2, 0, 1, 0, 2, 1] * 1000)

    def test_negative_zero_and_large_values(self) -> None:
        self.check_sorts([0, -(10**100), 10**100, -2, 3, -2])

    def test_large_sorted_and_reversed(self) -> None:
        self.check_sorts(list(range(20_000)))
        self.check_sorts(list(range(19_999, -1, -1)))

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

    def test_no_direct_recursive_calls(self) -> None:
        source = ast.parse(Path(__file__).with_name("solution.py").read_text())
        for function in source.body:
            if isinstance(function, ast.FunctionDef):
                for node in ast.walk(function):
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                        self.assertNotEqual(node.func.id, function.name)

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


if __name__ == "__main__":
    unittest.main()
