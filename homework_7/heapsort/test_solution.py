"""Сортировка по возрастанию и изменение входного списка на месте."""

import subprocess
import sys
import unittest
from itertools import product
from pathlib import Path
from random import Random

from .solution import heapsort


class HeapsortTests(unittest.TestCase):
    def check_sort(self, arr: list[int]) -> None:
        expected = sorted(arr)
        self.assertIs(heapsort(arr), arr)
        self.assertEqual(arr, expected)

    def test_empty_and_single_element(self) -> None:
        self.check_sort([])
        self.check_sort([-7])

    def test_two_elements(self) -> None:
        for arr in ([1, 2], [2, 1], [1, 1]):
            self.check_sort(arr)

    def test_diagram_example(self) -> None:
        self.check_sort([4, 1, 7, 2, 7, -1])

    def test_ascending_and_descending(self) -> None:
        self.check_sort(list(range(6000)))
        self.check_sort(list(range(5999, -1, -1)))

    def test_equal_values(self) -> None:
        self.check_sort([7] * 10_000)

    def test_negative_zero_and_large_values(self) -> None:
        self.check_sort([0, 10**100, -4, -(10**100), 1, -4])

    def test_random_with_duplicates(self) -> None:
        generator = Random(42)
        self.check_sort([generator.randrange(-200, 201) for _ in range(8193)])

    def test_all_small_arrays(self) -> None:
        for size in range(6):
            for values in product((-1, 0, 1), repeat=size):
                self.check_sort(list(values))

    def test_cli(self) -> None:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("solution.py"))],
            input="4 1 7 2 7 -1\n",
            text=True,
            capture_output=True,
            check=True,
            timeout=5,
        )
        self.assertEqual(result.stdout, "[-1, 1, 2, 4, 7, 7]\n")


if __name__ == "__main__":
    unittest.main()
