"""Сравнение времени построения куч."""

import csv
import sys
from random import Random
from statistics import median
from time import perf_counter

from .solution import makeheap, makeheap_n_log_n


def main() -> None:
    size, repeats = 20_000, 5
    shuffled = list(range(size))
    Random(42).shuffle(shuffled)
    cases = (
        ("random", shuffled),
        ("ascending", list(range(size))),
        ("descending", list(range(size - 1, -1, -1))),
        ("all_equal", [7] * size),
    )
    algorithms = (makeheap_n_log_n, makeheap)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("case", "n", "repeats", "makeheap_n_log_n_ms", "makeheap_ms"))
    for name, values in cases:
        samples = {build: [] for build in algorithms}
        for repeat in range(repeats):
            order = algorithms if repeat % 2 == 0 else algorithms[::-1]
            for build in order:
                arr = values.copy()
                start = perf_counter()
                build(arr)
                samples[build].append((perf_counter() - start) * 1000)
        times = [f"{median(samples[build]):.3f}" for build in algorithms]
        writer.writerow((name, size, repeats, *times))


if __name__ == "__main__":
    main()
