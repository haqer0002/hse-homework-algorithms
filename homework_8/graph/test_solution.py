"""Проверка компонент связности."""

import subprocess
import sys
import unittest
from copy import deepcopy
from itertools import combinations, product
from pathlib import Path

from .solution import connected_components

EXAMPLE = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "E": ["F"], "G": []}


class ConnectedComponentsTests(unittest.TestCase):
    def test_example_and_input_preservation(self) -> None:
        graph = deepcopy(EXAMPLE)
        self.assertEqual(
            connected_components(graph), [["A", "B", "C", "D"], ["E", "F"], ["G"]]
        )
        self.assertEqual(graph, EXAMPLE)

    def test_empty_graph(self) -> None:
        self.assertEqual(connected_components({}), [])

    def test_single_vertex(self) -> None:
        self.assertEqual(connected_components({7: []}), [[7]])

    def test_only_isolated_vertices(self) -> None:
        self.assertCountEqual(
            connected_components({1: [], 2: [], 3: []}), [[1], [2], [3]]
        )

    def test_connected_graph_with_edges_in_both_lists(self) -> None:
        graph = {0: [1, 2], 1: [0, 2], 2: [0, 1, 3], 3: [2]}
        self.assertEqual(connected_components(graph), [[0, 1, 2, 3]])

    def test_edge_listed_once_and_vertex_without_key(self) -> None:
        graph = {1: [], 2: [1, 3], 4: [3]}
        self.assertEqual(connected_components(graph), [[1, 2, 3, 4]])

    def test_loops_and_parallel_edges(self) -> None:
        graph = {1: [1, 2, 2], 2: [1, 2], 3: [3]}
        self.assertEqual(connected_components(graph), [[1, 2], [3]])

    def test_long_chain(self) -> None:
        size = 10_000
        graph = {i: [i + 1] for i in range(size - 1)}
        self.assertEqual(connected_components(graph), [list(range(size))])

    def test_all_simple_graphs_on_five_vertices(self) -> None:
        vertices = range(5)
        possible_edges = list(combinations(vertices, 2))
        for flags in product((False, True), repeat=len(possible_edges)):
            graph = {vertex: [] for vertex in vertices}
            reachable = [[first == second for second in vertices] for first in vertices]
            for (first, second), present in zip(possible_edges, flags):
                if present:
                    graph[first].append(second)
                    reachable[first][second] = reachable[second][first] = True

            for via in vertices:
                for first in vertices:
                    for second in vertices:
                        if reachable[first][via] and reachable[via][second]:
                            reachable[first][second] = True

            expected = {
                tuple(second for second in vertices if row[second]) for row in reachable
            }
            with self.subTest(edges=graph):
                self.assertCountEqual(
                    [
                        tuple(sorted(component))
                        for component in connected_components(graph)
                    ],
                    expected,
                )

    def test_cli(self) -> None:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("solution.py"))],
            input=f"{EXAMPLE}\n",
            text=True,
            capture_output=True,
            check=True,
            timeout=5,
        )
        self.assertEqual(result.stdout, "[['A', 'B', 'C', 'D'], ['E', 'F'], ['G']]\n")


if __name__ == "__main__":
    unittest.main()
