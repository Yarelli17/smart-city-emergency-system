"""Árboles y bosques de expansión mínima, sin librerías de grafos."""
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from math import isfinite


@dataclass
class MSTResult:
    edges: list
    total_cost: float
    components: int

    @property
    def connected(self):
        return self.components <= 1


class DisjointSet:
    def __init__(self, vertices):
        self.parent = {v: v for v in vertices}
        self.rank = dict.fromkeys(vertices, 0)

    def find(self, vertex):
        while self.parent[vertex] != vertex:
            self.parent[vertex] = self.parent[self.parent[vertex]]
            vertex = self.parent[vertex]
        return vertex

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.rank[a] < self.rank[b]:
            a, b = b, a
        self.parent[b] = a
        if self.rank[a] == self.rank[b]:
            self.rank[a] += 1
        return True


def _edges(graph):
    if graph.dirigido:
        raise ValueError("Kruskal y Prim requieren un grafo no dirigido.")
    index = {v: i for i, v in enumerate(graph.vertices)}
    edges = []
    for origin, neighbors in graph.adyacencia.items():
        for target, weight in neighbors:
            if not isinstance(weight, (int, float)) or not isfinite(weight):
                raise ValueError("Los costos deben ser números finitos.")
            # Conserva aristas paralelas; ignora la copia inversa y los lazos.
            if index[origin] < index[target]:
                edges.append((origin, target, weight))
    return edges


def kruskal(graph):
    edges = sorted(_edges(graph), key=lambda edge: edge[2])
    groups = DisjointSet(graph.vertices)
    chosen = []
    components = len(graph.vertices)
    for origin, target, weight in edges:
        if groups.union(origin, target):
            chosen.append((origin, target, weight))
            components -= 1
    return MSTResult(chosen, sum(w for _, _, w in chosen), components)


def prim(graph, start=None):
    _edges(graph)
    if start is not None and start not in graph.vertices:
        raise ValueError(f"No existe el inicio {start}.")
    visited, chosen = set(), []
    order = count()
    components = 0
    roots = list(graph.vertices)
    if start is not None:
        roots.remove(start)
        roots.insert(0, start)
    for root in roots:
        if root in visited:
            continue
        components += 1
        heap = [(0, next(order), None, root)]
        while heap:
            weight, _, parent, vertex = heappop(heap)
            if vertex in visited:
                continue
            visited.add(vertex)
            if parent is not None:
                chosen.append((parent, vertex, weight))
            for neighbor, cost in graph.get_neighbors(vertex):
                if neighbor not in visited:
                    heappush(heap, (cost, next(order), vertex, neighbor))
    return MSTResult(chosen, sum(w for _, _, w in chosen), components)
