"""Dos colores para separar recursos e incidentes."""
from collections import deque
from dataclasses import dataclass


@dataclass
class BipartiteResult:
    is_bipartite: bool
    colors: dict
    conflict: tuple | None = None

    @property
    def left(self):
        return {v for v, color in self.colors.items() if color == 0}

    @property
    def right(self):
        return {v for v, color in self.colors.items() if color == 1}


def two_color(graph):
    """BFS en todas las componentes; las flechas se ignoran para colorear."""
    neighbors = {v: set() for v in graph.vertices}
    for origin, adjacent in graph.adyacencia.items():
        for target, _ in adjacent:
            neighbors[origin].add(target)
            neighbors[target].add(origin)
    colors = {}
    for start in graph.vertices:
        if start in colors:
            continue
        colors[start] = 0
        queue = deque([start])
        while queue:
            vertex = queue.popleft()
            for neighbor in sorted(neighbors[vertex]):
                if neighbor not in colors:
                    colors[neighbor] = 1 - colors[vertex]
                    queue.append(neighbor)
                elif colors[neighbor] == colors[vertex]:
                    return BipartiteResult(False, colors, (vertex, neighbor))
    return BipartiteResult(True, colors)
