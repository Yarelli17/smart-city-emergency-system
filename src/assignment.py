"""Hall, pareo perfecto y asignación de costo mínimo.

Las filas de la matriz representan incidentes; las columnas, recursos.
Un costo infinito indica una asignación que no está permitida.
"""
from dataclasses import dataclass
from itertools import combinations
from math import inf, isfinite, isnan


@dataclass
class AssignmentResult:
    feasible: bool
    pairs: list
    total_cost: float | None


@dataclass
class HallResult:
    holds: bool
    subset: set
    neighbors: set


def hungarian(costs):
    """Húngaro rectangular: cubre todas las filas con columnas distintas."""
    n = len(costs)
    if n == 0:
        return AssignmentResult(True, [], 0)
    m = len(costs[0])
    if any(len(row) != m for row in costs):
        raise ValueError("La matriz de costos debe ser rectangular.")
    for row in costs:
        for cost in row:
            if not isinstance(cost, (int, float)) or isnan(cost) or cost == -inf:
                raise ValueError("Usa números finitos o +infinito para una asignación prohibida.")
    if n > m:
        return AssignmentResult(False, [], None)

    # u y v son potenciales; p guarda qué fila ocupa cada columna.
    u, v = [0] * (n + 1), [0] * (m + 1)
    p, way = [0] * (m + 1), [0] * (m + 1)
    for row in range(1, n + 1):
        p[0] = row
        column = 0
        minimum = [inf] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[column] = True
            current_row = p[column]
            delta, next_column = inf, 0
            for j in range(1, m + 1):
                if not used[j]:
                    reduced = costs[current_row - 1][j - 1] - u[current_row] - v[j]
                    if reduced < minimum[j]:
                        minimum[j], way[j] = reduced, column
                    if minimum[j] < delta:
                        delta, next_column = minimum[j], j
            if not isfinite(delta):
                return AssignmentResult(False, [], None)
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minimum[j] -= delta
            column = next_column
            if p[column] == 0:
                break
        while column != 0:
            previous_column = way[column]
            p[column] = p[previous_column]
            column = previous_column

    pairs = sorted((p[j] - 1, j - 1) for j in range(1, m + 1) if p[j])
    return AssignmentResult(True, pairs, sum(costs[i][j] for i, j in pairs))


def _partitions(graph, left, right):
    left, right = list(left), list(right)
    if len(set(left)) != len(left) or len(set(right)) != len(right):
        raise ValueError("Una partición contiene vértices repetidos.")
    if set(left) & set(right) or set(left) | set(right) != set(graph.vertices):
        raise ValueError("Las particiones deben ser disjuntas y cubrir el grafo.")
    neighbors = {vertex: set() for vertex in left}
    for origin, adjacent in graph.adyacencia.items():
        for target, _ in adjacent:
            if (origin in neighbors) == (target in neighbors):
                raise ValueError("Hay una arista dentro de una misma partición.")
            if origin in neighbors:
                neighbors[origin].add(target)
            else:
                neighbors[target].add(origin)
    return left, right, neighbors


def hall_condition(graph, left, right):
    """Comprueba |N(S)| >= |S| y devuelve un subconjunto testigo si falla.

    Se enumeran subconjuntos: es apropiado para las cinco zonas del proyecto.
    No sustituye la tarea de pareo máximo por caminos incrementables.
    """
    left, right, neighbors = _partitions(graph, left, right)
    for size in range(1, len(left) + 1):
        for subset in combinations(left, size):
            adjacent = set().union(*(neighbors[vertex] for vertex in subset))
            if len(adjacent) < size:
                return HallResult(False, set(subset), adjacent)
    return HallResult(True, set(), set())


def perfect_matching(graph, left, right):
    """Un pareo perfecto cubre ambos lados, no solamente todos los incidentes."""
    left, right, neighbors = _partitions(graph, left, right)
    if len(left) != len(right):
        return AssignmentResult(False, [], None)
    result = hungarian([[0 if v in neighbors[u] else inf for v in right] for u in left])
    return AssignmentResult(result.feasible,
                            [(left[i], right[j]) for i, j in result.pairs],
                            result.total_cost)
