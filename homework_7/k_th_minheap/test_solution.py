"""Проверка обеих реализаций поиска k-го максимума."""

import subprocess
import sys
import unittest
from itertools import product
from pathlib import Path
from random import Random
from unittest.mock import patch

from .solution import kth_largest, kth_largest_heapq

SOLVERS = (kth_largest, kth_largest_heapq)


class KthLargestTests(unittest.TestCase):
    def check_rank(self, nums: list[int], k: int, expected: int) -> None:
        before = nums.copy()
        for solve in SOLVERS:
            with self.subTest(solve=solve.__name__, k=k, nums=before[:8]):
                self.assertEqual(solve(nums, k), expected)
                self.assertEqual(nums, before)

    def test_examples(self) -> None:
        self.check_rank([3, 2, 1, 5, 6, 4], 2, 5)
        self.check_rank([3, 2, 3, 1, 2, 4, 5, 5, 6], 4, 4)

    def test_single_element(self) -> None:
        self.check_rank([-7], 1, -7)

    def test_first_and_last_rank(self) -> None:
        nums = [4, -2, 9, 3, 9, 0]
        self.check_rank(nums, 1, 9)
        self.check_rank(nums, len(nums), -2)

    def test_duplicates_count_as_separate_elements(self) -> None:
        nums = [5, 3, 5, 1, 5, 3]
        for k, expected in enumerate((5, 5, 5, 3, 3, 1), 1):
            self.check_rank(nums, k, expected)

    def test_equal_values(self) -> None:
        self.check_rank([7] * 10_000, 5001, 7)

    def test_negative_zero_and_large_values(self) -> None:
        self.check_rank([0, -(10**100), -4, 10**100, -2], 3, -2)

    def test_invalid_rank_and_empty_array(self) -> None:
        for solve in SOLVERS:
            for nums, k in (([], 1), ([1], 0), ([1], -1), ([1], 2)):
                with (
                    self.subTest(solve=solve.__name__, nums=nums, k=k),
                    self.assertRaises(ValueError),
                ):
                    solve(nums, k)

    def test_all_small_arrays_and_ranks(self) -> None:
        for size in range(1, 6):
            for data in product((-1, 0, 1), repeat=size):
                nums = list(data)
                for k, expected in enumerate(sorted(nums, reverse=True), 1):
                    self.check_rank(nums, k, expected)

    def test_random_with_duplicates(self) -> None:
        generator = Random(42)
        nums = [generator.randrange(-500, 501) for _ in range(5000)]
        expected = sorted(nums, reverse=True)
        for k in (1, 2, 19, 2499, 4999, 5000):
            self.check_rank(nums, k, expected[k - 1])

    def test_manual_heap_is_independent_of_heapq(self) -> None:
        error = AssertionError("Ручная куча вызвала heapq")
        with (
            patch("heapq.heapify", side_effect=error),
            patch("heapq.heapreplace", side_effect=error),
        ):
            self.assertEqual(kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6, 2], 4), 4)

    def test_cli_both_implementations(self) -> None:
        script = str(Path(__file__).with_name("solution.py"))
        for flags in ((), ("--heapq",)):
            result = subprocess.run(
                [sys.executable, script, *flags],
                input="3 2 1 5 6 4\n2\n",
                text=True,
                capture_output=True,
                check=True,
                timeout=5,
            )
            self.assertEqual(result.stdout, "5\n")


if __name__ == "__main__":
    unittest.main()
