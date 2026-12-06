"""Oráculos pequeños e independientes para contrastar los algoritmos."""
from itertools import combinations, permutations
from math import inf
from random import Random
import pytest
from src.graph import Graph
from src.mst import kruskal, prim
from src.shortest_path import dijkstra, bellman_ford
from src.assignment import hall_condition


def test_caminos_minimos_contra_floyd_en_grafos_pequenos():
    random = Random(17)
    for directed in (False, True):
        for _ in range(20):
            n = 6
            graph = Graph(dirigido=directed)
            dist = [[0 if i == j else inf for j in range(n)] for i in range(n)]
            for i in range(n):
                graph.add_vertex(str(i))
            for i in range(n):
                for j in range(n):
                    if i == j or (not directed and i > j) or random.random() > .3:
                        continue
                    w = random.randint(0, 9)
                    graph.add_edge(str(i), str(j), w)
                    dist[i][j] = min(dist[i][j], w)
                    if not directed:
                        dist[j][i] = min(dist[j][i], w)
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
            for source in range(n):
                expected = {str(i): d for i, d in enumerate(dist[source])}
                assert dijkstra(graph, str(source)).distances == expected
                assert bellman_ford(graph, str(source)).distances == expected


def test_mst_contra_enumeracion_de_arboles():
    random = Random(3)
    for _ in range(15):
        graph = Graph()
        vertices = list("ABCD")
        for vertex in vertices:
            graph.add_vertex(vertex)
        edges = [(u, v, random.randint(-2, 8)) for u, v in combinations(vertices, 2)]
        for edge in edges:
            graph.add_edge(*edge)
        candidates = []
        for subset in combinations(edges, 3):
            reached = {"A"}
            for _ in range(3):
                for u, v, _ in subset:
                    if u in reached or v in reached:
                        reached.update((u, v))
            if len(reached) == 4:
                candidates.append(sum(w for _, _, w in subset))
        assert kruskal(graph).total_cost == min(candidates)
        assert prim(graph).total_cost == min(candidates)


def test_hall_contra_asignaciones_en_todas_las_relaciones_de_tres_por_tres():
    left, right = ["Z1", "Z2", "Z3"], ["R1", "R2", "R3"]
    pairs = [(u, v) for u in left for v in right]
    for mask in range(1 << len(pairs)):
        graph = Graph()
        for vertex in left + right:
            graph.add_vertex(vertex)
        allowed = {pair for i, pair in enumerate(pairs) if mask & (1 << i)}
        for u, v in allowed:
            graph.add_edge(u, v)
        expected = any(all((u, v) in allowed for u, v in zip(left, columns)) for columns in permutations(right))
        result = hall_condition(graph, left, right)
        assert result.holds == expected
        if not result.holds:
            assert len(result.neighbors) < len(result.subset)
