"""Поиск цикла или топологического порядка ориентированного графа."""

from ast import literal_eval
from collections.abc import Hashable
from typing import TypeVar

Vertex = TypeVar("Vertex", bound=Hashable)


def cycle_or_topological_order(
    graph: dict[Vertex, list[Vertex]],
) -> tuple[list[Vertex] | None, list[Vertex] | None]:
    """Вернуть (цикл, None) или (None, топологический порядок)."""
    visited: set[Vertex] = set()
    order: list[Vertex] = []
    for start, start_neighbors in graph.items():
        if start in visited:
            continue

        visited.add(start)
        active = {start: 0}
        stack = [(start, iter(start_neighbors))]
        while stack:
            vertex, neighbors = stack[-1]
            for neighbor in neighbors:
                if neighbor in active:
                    cycle = [node for node, _ in stack[active[neighbor] :]]
                    cycle.append(neighbor)
                    return cycle, None

                if neighbor not in visited:
                    visited.add(neighbor)
                    active[neighbor] = len(stack)
                    stack.append((neighbor, iter(graph.get(neighbor, ()))))
                    break
            else:
                order.append(vertex)
                stack.pop()
                del active[vertex]

    order.reverse()
    return None, order


def main() -> None:
    graph = literal_eval(input())
    cycle, order = cycle_or_topological_order(graph)
    if cycle is not None:
        print("Цикл:", cycle)
    else:
        print("Топологический порядок:", order)


if __name__ == "__main__":
    main()
