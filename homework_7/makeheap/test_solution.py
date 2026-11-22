"""Проверка свойства minheap и сохранности элементов."""

import subprocess
import sys
import unittest
from itertools import product
from pathlib import Path
from random import Random

from .solution import makeheap, makeheap_n_log_n

BUILDERS = (makeheap_n_log_n, makeheap)


class MakeheapTests(unittest.TestCase):
    def check_heaps(self, values: list[int]) -> None:
        for build in BUILDERS:
            with self.subTest(build=build.__name__, values=values[:8]):
                arr = values.copy()
                self.assertIs(build(arr), arr)
                self.assertCountEqual(arr, values)
                for index in range(1, len(arr)):
                    self.assertLessEqual(arr[(index - 1) // 2], arr[index])

    def test_empty_and_single_element(self) -> None:
        self.check_heaps([])
        self.check_heaps([-7])

    def test_two_elements(self) -> None:
        for values in ([1, 2], [2, 1], [2, 2]):
            self.check_heaps(values)

    def test_diagram_example(self) -> None:
        self.check_heaps([7, 2, 6, 1, 5, 3, 0])

    def test_ascending_and_descending(self) -> None:
        self.check_heaps(list(range(6000)))
        self.check_heaps(list(range(5999, -1, -1)))

    def test_equal_values(self) -> None:
        self.check_heaps([7] * 10_000)

    def test_negative_zero_and_large_values(self) -> None:
        self.check_heaps([0, 10**100, -4, -(10**100), 1, -4])

    def test_random_with_duplicates(self) -> None:
        generator = Random(42)
        self.check_heaps([generator.randrange(-20, 21) for _ in range(4097)])

    def test_all_small_arrays(self) -> None:
        for size in range(6):
            for values in product((-1, 0, 1), repeat=size):
                self.check_heaps(list(values))

    def test_cli(self) -> None:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("solution.py"))],
            input="7 2 6 1 5 3 0\n",
            text=True,
            capture_output=True,
            check=True,
            timeout=5,
        )
        self.assertEqual(
            result.stdout,
            "makeheap_n_log_n: [0, 2, 1, 7, 5, 6, 3]\nmakeheap: [0, 1, 3, 2, 5, 7, 6]\n",
        )


if __name__ == "__main__":
    unittest.main()
