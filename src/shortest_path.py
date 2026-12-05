"""Caminos mínimos sobre la lista de adyacencia de Graph."""
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from math import inf, isfinite


@dataclass
class ShortestPathResult:
    source: str
    distances: dict
    previous: dict

    def path_to(self, target):
        if target not in self.distances:
            raise ValueError(f"No existe el destino {target}.")
        if self.distances[target] == inf:
            return []
        route = [target]
        while route[-1] != self.source:
            route.append(self.previous[route[-1]])
        return list(reversed(route))


def _validate(graph, source):
    if source not in graph.vertices:
        raise ValueError(f"No existe el origen {source}.")
    for neighbors in graph.adyacencia.values():
        for _, weight in neighbors:
            if not isinstance(weight, (int, float)) or not isfinite(weight):
                raise ValueError("Los pesos deben ser números finitos.")


def dijkstra(graph, source):
    """Devuelve distancias y predecesores; rechaza cualquier arista negativa."""
    _validate(graph, source)
    if any(w < 0 for neighbors in graph.adyacencia.values() for _, w in neighbors):
        raise ValueError("Dijkstra no admite pesos negativos; usa Bellman-Ford.")
    distances = dict.fromkeys(graph.vertices, inf)
    previous = {}
    distances[source] = 0
    order = count()
    heap = [(0, next(order), source)]
    while heap:
        distance, _, vertex = heappop(heap)
        if distance != distances[vertex]:
            continue
        for neighbor, weight in graph.get_neighbors(vertex):
            candidate = distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = vertex
                heappush(heap, (candidate, next(order), neighbor))
    return ShortestPathResult(source, distances, previous)

class NegativeCycleError(ValueError):
    """Un ciclo negativo alcanzable impide definir un costo mínimo."""


def bellman_ford(graph, source):
    """Relaja todas las aristas y detecta ciclos negativos alcanzables."""
    _validate(graph, source)
    distances = dict.fromkeys(graph.vertices, inf)
    previous = {}
    distances[source] = 0
    edges = [(u, v, w) for u, neighbors in graph.adyacencia.items() for v, w in neighbors]
    for _ in range(len(graph.vertices) - 1):
        changed = False
        for origin, target, weight in edges:
            if distances[origin] != inf and distances[origin] + weight < distances[target]:
                distances[target] = distances[origin] + weight
                previous[target] = origin
                changed = True
        if not changed:
            break
    for origin, target, weight in edges:
        if distances[origin] != inf and distances[origin] + weight < distances[target]:
            raise NegativeCycleError(f"Hay un ciclo negativo alcanzable desde {source}.")
    return ShortestPathResult(source, distances, previous)
