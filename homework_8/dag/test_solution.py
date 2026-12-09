"""Проверка поиска цикла и топологического порядка."""

import subprocess
import sys
import unittest
from copy import deepcopy
from itertools import pairwise, permutations, product
from pathlib import Path

from .solution import cycle_or_topological_order

EXAMPLE = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["F"], "E": ["C"]}


class DagTests(unittest.TestCase):
    def test_dag_example_and_input_preservation(self) -> None:
        graph = deepcopy(EXAMPLE)
        self.assertEqual(
            cycle_or_topological_order(graph), (None, ["E", "A", "C", "B", "D", "F"])
        )
        self.assertEqual(graph, EXAMPLE)

    def test_cycle_example_excludes_path_prefix(self) -> None:
        graph = {**EXAMPLE, "F": ["B"]}
        self.assertEqual(
            cycle_or_topological_order(graph), (["B", "D", "F", "B"], None)
        )

    def test_empty_graph(self) -> None:
        self.assertEqual(cycle_or_topological_order({}), (None, []))

    def test_isolated_vertices(self) -> None:
        cycle, order = cycle_or_topological_order({0: [], 1: []})
        self.assertIsNone(cycle)
        self.assertCountEqual(order, [0, 1])

    def test_self_loop(self) -> None:
        self.assertEqual(cycle_or_topological_order({0: [0]}), ([0, 0], None))

    def test_parallel_edges_to_vertex_without_key(self) -> None:
        self.assertEqual(cycle_or_topological_order({1: [2, 2]}), (None, [1, 2]))

    def test_cycle_in_another_component(self) -> None:
        graph = {0: [1], 2: [3], 3: [4], 4: [2, 4]}
        self.assertEqual(cycle_or_topological_order(graph), ([2, 3, 4, 2], None))

    def test_long_chain_with_and_without_cycle(self) -> None:
        size = 10_000
        graph = {i: [i + 1] for i in range(size - 1)}
        self.assertEqual(cycle_or_topological_order(graph), (None, list(range(size))))

        middle = size // 2
        graph[size - 1] = [middle]
        self.assertEqual(
            cycle_or_topological_order(graph), ([*range(middle, size), middle], None)
        )

    def test_all_directed_graphs_on_three_vertices(self) -> None:
        vertices = range(3)
        possible_edges = list(product(vertices, repeat=2))
        for flags in product((False, True), repeat=len(possible_edges)):
            edges = [edge for edge, present in zip(possible_edges, flags) if present]
            graph = {vertex: [] for vertex in vertices}
            for first, second in edges:
                graph[first].append(second)

            has_topological_order = any(
                all(order.index(first) < order.index(second) for first, second in edges)
                for order in permutations(vertices)
            )
            with self.subTest(edges=edges):
                cycle, order = cycle_or_topological_order(graph)
                if has_topological_order:
                    self.assertIsNone(cycle)
                    self.assertCountEqual(order, vertices)
                    for first, second in edges:
                        self.assertLess(order.index(first), order.index(second))
                else:
                    self.assertIsNone(order)
                    self.assertGreaterEqual(len(cycle), 2)
                    self.assertEqual(cycle[0], cycle[-1])
                    self.assertEqual(len(set(cycle[:-1])), len(cycle) - 1)
                    for first, second in pairwise(cycle):
                        self.assertIn(second, graph[first])

    def test_cli(self) -> None:
        cases = (
            (EXAMPLE, "Топологический порядок: ['E', 'A', 'C', 'B', 'D', 'F']\n"),
            ({**EXAMPLE, "F": ["B"]}, "Цикл: ['B', 'D', 'F', 'B']\n"),
        )
        for graph, expected in cases:
            with self.subTest(graph=graph):
                result = subprocess.run(
                    [sys.executable, str(Path(__file__).with_name("solution.py"))],
                    input=f"{graph}\n",
                    text=True,
                    capture_output=True,
                    check=True,
                    timeout=5,
                )
                self.assertEqual(result.stdout, expected)


if __name__ == "__main__":
    unittest.main()
