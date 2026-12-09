"""Кратчайшие расстояния во взвешенном графе с неотрицательными весами."""

from ast import literal_eval
from collections.abc import Hashable
from heapq import heappop, heappush
from itertools import count
from math import inf
from typing import TypeVar

Vertex = TypeVar("Vertex", bound=Hashable)


def dijkstra(
    graph: dict[Vertex, list[tuple[Vertex, int | float]]], start: Vertex
) -> dict[Vertex, int | float]:
    distances: dict[Vertex, int | float] = dict.fromkeys(graph, inf)
    for edges in graph.values():
        for neighbor, weight in edges:
            if not 0 <= weight < inf:
                raise ValueError("Вес ребра должен быть конечным и неотрицательным")
            distances.setdefault(neighbor, inf)

    if start not in distances:
        raise ValueError("Стартовой вершины нет в графе")

    distances[start] = 0
    sequence = count()
    heap: list[tuple[int | float, int, Vertex]] = [(0, next(sequence), start)]
    while heap:
        distance, _, vertex = heappop(heap)
        if distance != distances[vertex]:
            continue

        for neighbor, weight in graph.get(vertex, ()):
            candidate = distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                heappush(heap, (candidate, next(sequence), neighbor))

    return distances


def main() -> None:
    graph = literal_eval(input())
    start = literal_eval(input())
    print(dijkstra(graph, start))


if __name__ == "__main__":
    main()
