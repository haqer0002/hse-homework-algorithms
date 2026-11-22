"""Сравнение heapsort, sorted и mergesort из шестой домашки."""

import csv
import sys
from random import Random
from statistics import median
from time import perf_counter

from homework_6.compare.solution import merge_sort

from .solution import heapsort


def main() -> None:
    size, repeats = 20_000, 5
    generator = Random(42)
    shuffled = list(range(size))
    generator.shuffle(shuffled)
    cases = (
        ("random", shuffled),
        ("ascending", list(range(size))),
        ("descending", list(range(size - 1, -1, -1))),
        ("few_unique", [generator.randrange(8) for _ in range(size)]),
    )
    algorithms = (heapsort, sorted, merge_sort)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        ("case", "n", "repeats", "heapsort_ms", "sorted_ms", "mergesort_ms")
    )
    for name, values in cases:
        samples = {sort: [] for sort in algorithms}
        expected = sorted(values)
        for repeat in range(repeats):
            offset = repeat % len(algorithms)
            for sort in algorithms[offset:] + algorithms[:offset]:
                arr = values.copy()
                start = perf_counter()
                result = sort(arr)
                elapsed = perf_counter() - start
                if result != expected:
                    raise AssertionError(
                        f"{sort.__name__}: неверный результат для {name}"
                    )
                samples[sort].append(elapsed * 1000)
        times = [f"{median(samples[sort]):.3f}" for sort in algorithms]
        writer.writerow((name, size, repeats, *times))


if __name__ == "__main__":
    main()
