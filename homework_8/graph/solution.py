"""Компоненты связности неориентированного графа."""

from ast import literal_eval
from collections import deque
from collections.abc import Hashable
from typing import TypeVar

Vertex = TypeVar("Vertex", bound=Hashable)


def connected_components(graph: dict[Vertex, list[Vertex]]) -> list[list[Vertex]]:
    adjacency: dict[Vertex, list[Vertex]] = {vertex: [] for vertex in graph}
    for vertex, neighbors in graph.items():
        for neighbor in neighbors:
            adjacency[vertex].append(neighbor)
            adjacency.setdefault(neighbor, []).append(vertex)

    visited: set[Vertex] = set()
    components: list[list[Vertex]] = []
    for start in adjacency:
        if start in visited:
            continue

        component = []
        queue = deque([start])
        visited.add(start)
        while queue:
            vertex = queue.popleft()
            component.append(vertex)
            for neighbor in adjacency[vertex]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        components.append(component)

    return components


def main() -> None:
    graph = literal_eval(input())
    print(connected_components(graph))


if __name__ == "__main__":
    main()
