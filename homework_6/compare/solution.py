"""Рекурсивные сортировки, декоратор времени и сравнение"""

import argparse
import csv
import sys
from functools import wraps
from random import Random
from statistics import median
from time import perf_counter


def merge(
    values: list[int], buffer: list[int], left: int, middle: int, right: int
) -> None:
    i, j, write = left, middle, left
    while i < middle and j < right:
        if values[i] <= values[j]:
            buffer[write] = values[i]
            i += 1
        else:
            buffer[write] = values[j]
            j += 1
        write += 1
    while i < middle:
        buffer[write] = values[i]
        i += 1
        write += 1
    while j < right:
        buffer[write] = values[j]
        j += 1
        write += 1
    for index in range(left, right):
        values[index] = buffer[index]


def partition(values: list[int], left: int, right: int) -> tuple[int, int]:
    pivot = values[(left + right) // 2]
    lower = current = left
    upper = right
    while current < upper:
        if values[current] < pivot:
            values[lower], values[current] = values[current], values[lower]
            lower += 1
            current += 1
        elif values[current] > pivot:
            upper -= 1
            values[current], values[upper] = values[upper], values[current]
        else:
            current += 1
    return lower, upper


def merge_sort(nums: list[int]) -> list[int]:
    values = nums.copy()
    buffer = [0] * len(values)

    def sort(left: int, right: int) -> None:
        if right - left < 2:
            return
        middle = (left + right) // 2
        sort(left, middle)
        sort(middle, right)
        merge(values, buffer, left, middle, right)

    sort(0, len(values))
    return values


def quick_sort(nums: list[int]) -> list[int]:
    values = nums.copy()

    def sort(left: int, right: int) -> None:
        while right - left > 1:
            lower, upper = partition(values, left, right)
            # Меньшая часть уходит в рекурсию, большая продолжается циклом
            if lower - left < right - upper:
                sort(left, lower)
                left = upper
            else:
                sort(upper, right)
                right = lower

    sort(0, len(values))
    return values


def timed(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        result = function(*args, **kwargs)
        elapsed = perf_counter() - start
        return result, elapsed

    return wrapper


def make_cases(size: int) -> dict[str, list[int]]:
    generator = Random(42)
    shuffled = list(range(size))
    generator.shuffle(shuffled)
    almost_sorted = list(range(size))
    for _ in range(size // 100):
        first, second = generator.randrange(size), generator.randrange(size)
        almost_sorted[first], almost_sorted[second] = (
            almost_sorted[second],
            almost_sorted[first],
        )
    return {
        "random": shuffled,
        "sorted": list(range(size)),
        "reversed": list(range(size - 1, -1, -1)),
        "almost_sorted": almost_sorted,
        "few_unique": [generator.randrange(8) for _ in range(size)],
        "all_equal": [7] * size,
    }


def benchmark(size: int = 20_000, repeats: int = 5) -> list[tuple[str, float, float]]:
    if size < 1 or repeats < 1:
        raise ValueError("size and repeats must be positive")
    algorithms = {"merge": timed(merge_sort), "quick": timed(quick_sort)}
    results = []
    for name, values in make_cases(size).items():
        expected = sorted(values)
        samples: dict[str, list[float]] = {"merge": [], "quick": []}
        for repeat in range(repeats):
            order = ("merge", "quick") if repeat % 2 == 0 else ("quick", "merge")
            for algorithm in order:
                result, elapsed = algorithms[algorithm](values)
                if result != expected:
                    raise AssertionError(f"{algorithm}: incorrect result for {name}")
                samples[algorithm].append(elapsed)
        results.append((name, median(samples["merge"]), median(samples["quick"])))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--benchmark", action="store_true", help="сравнить время сортировок"
    )
    parser.add_argument("--size", type=int, default=20_000)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    if args.benchmark:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(
            ("case", "n", "repeats", "merge_ms", "quick_ms", "merge_over_quick")
        )
        for name, merge_time, quick_time in benchmark(args.size, args.repeats):
            ratio = merge_time / quick_time if quick_time else float("inf")
            writer.writerow(
                (
                    name,
                    args.size,
                    args.repeats,
                    f"{merge_time * 1000:.6f}",
                    f"{quick_time * 1000:.6f}",
                    f"{ratio:.3f}",
                )
            )
        return

    nums = [int(value) for value in input().split()]
    print("mergesort:", merge_sort(nums))
    print("quicksort:", quick_sort(nums))


if __name__ == "__main__":
    main()
