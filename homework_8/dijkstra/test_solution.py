"""Проверка кратчайших расстояний."""

import subprocess
import sys
import unittest
from copy import deepcopy
from itertools import product
from math import inf
from pathlib import Path

from .solution import dijkstra

EXAMPLE = {
    "A": [("B", 8), ("C", 2)],
    "B": [("D", 3)],
    "C": [("B", 2), ("D", 8)],
    "D": [],
    "E": [],
}


class DijkstraTests(unittest.TestCase):
    def test_example_and_input_preservation(self) -> None:
        graph = deepcopy(EXAMPLE)
        self.assertEqual(
            dijkstra(graph, "A"), {"A": 0, "B": 4, "C": 2, "D": 7, "E": inf}
        )
        self.assertEqual(graph, EXAMPLE)

    def test_single_vertex(self) -> None:
        self.assertEqual(dijkstra({7: []}, 7), {7: 0})

    def test_vertex_without_outgoing_edges_or_key(self) -> None:
        graph = {1: [(2, 5)]}
        self.assertEqual(dijkstra(graph, 1), {1: 0, 2: 5})
        self.assertEqual(dijkstra(graph, 2), {1: inf, 2: 0})

    def test_unreachable_component_with_its_own_edges(self) -> None:
        graph = {0: [(1, 1)], 2: [(3, 2)], 3: [(2, 2)]}
        self.assertEqual(dijkstra(graph, 0), {0: 0, 1: 1, 2: inf, 3: inf})

    def test_zero_weight_cycle_loop_and_parallel_edges(self) -> None:
        graph = {0: [(1, 8), (1, 0), (0, 0)], 1: [(0, 0), (2, 0)]}
        self.assertEqual(dijkstra(graph, 0), {0: 0, 1: 0, 2: 0})

    def test_tied_distances_with_noncomparable_vertices(self) -> None:
        graph = {"start": [(1, 2), ("end", 2)], 1: [("end", 0)]}
        self.assertEqual(dijkstra(graph, "start"), {"start": 0, 1: 2, "end": 2})

    def test_fractional_weights(self) -> None:
        graph = {0: [(1, 0.25), (2, 1.0)], 1: [(2, 0.5)]}
        self.assertEqual(dijkstra(graph, 0), {0: 0, 1: 0.25, 2: 0.75})

    def test_large_integer_weights(self) -> None:
        weight = 10**400
        graph = {0: [(1, weight)], 1: [(2, weight)]}
        self.assertEqual(dijkstra(graph, 0), {0: 0, 1: weight, 2: 2 * weight})

    def test_missing_start(self) -> None:
        for graph in ({}, {1: []}):
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                dijkstra(graph, 0)

    def test_invalid_weight_even_on_unreachable_edge(self) -> None:
        for weight in (-1, inf, float("nan")):
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                dijkstra({0: [], 1: [(2, weight)]}, 0)

    def test_all_small_graphs_against_floyd_warshall(self) -> None:
        vertices = range(3)
        edges = [
            (first, second)
            for first in vertices
            for second in vertices
            if first != second
        ]
        for weights in product((None, 0, 3), repeat=len(edges)):
            graph = {vertex: [] for vertex in vertices}
            expected = [
                [0 if first == second else inf for second in vertices]
                for first in vertices
            ]
            for (first, second), weight in zip(edges, weights):
                if weight is not None:
                    graph[first].append((second, weight))
                    expected[first][second] = weight

            for via in vertices:
                for first in vertices:
                    for second in vertices:
                        expected[first][second] = min(
                            expected[first][second],
                            expected[first][via] + expected[via][second],
                        )

            for start in vertices:
                with self.subTest(edges=graph, start=start):
                    self.assertEqual(
                        dijkstra(graph, start), dict(enumerate(expected[start]))
                    )

    def test_cli(self) -> None:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("solution.py"))],
            input=f"{EXAMPLE}\n'A'\n",
            text=True,
            capture_output=True,
            check=True,
            timeout=5,
        )
        self.assertEqual(result.stdout, "{'A': 0, 'B': 4, 'C': 2, 'D': 7, 'E': inf}\n")


if __name__ == "__main__":
    unittest.main()
