from itertools import permutations
from math import inf
from random import Random
import pytest
from src.graph import Graph
from src.assignment import hungarian, hall_condition, perfect_matching


def relation(left, right, edges):
    graph = Graph()
    for vertex in left + right:
        graph.add_vertex(vertex)
    for u, v in edges:
        graph.add_edge(u, v)
    return graph


def test_hungaro_matriz_comprobable_a_mano():
    result = hungarian([[4, 1, 3], [2, 0, 5], [3, 2, 2]])
    assert result.feasible and result.total_cost == 5
    assert result.pairs == [(0, 1), (1, 0), (2, 2)]


def test_hungaro_rectangular_recursos_sobrantes_y_costos_negativos():
    result = hungarian([[5, -2, inf], [1, 4, 2]])
    assert result.feasible and result.total_cost == -1
    assert result.pairs == [(0, 1), (1, 0)]


@pytest.mark.parametrize("matrix", [[[inf]], [[1], [2]], [[1, inf], [2, inf]], [[], []]])
def test_hungaro_sin_solucion(matrix):
    result = hungarian(matrix)
    assert not result.feasible and result.pairs == [] and result.total_cost is None


def test_hungaro_vacio_y_unico():
    assert hungarian([]).total_cost == 0
    assert hungarian([[0]]).pairs == [(0, 0)]


@pytest.mark.parametrize("matrix", [[[1], [1, 2]], [[float("nan")]], [[-inf]], [["3"]]])
def test_hungaro_entrada_invalida(matrix):
    with pytest.raises(ValueError):
        hungarian(matrix)


def test_hungaro_coincide_con_busqueda_exhaustiva():
    random = Random(42)
    for n, m in [(1, 3), (2, 2), (3, 4), (4, 5)]:
        for _ in range(25):
            matrix = [[random.choice([inf, -2, 0, 1, 7]) for _ in range(m)] for _ in range(n)]
            expected = min(sum(matrix[i][cols[i]] for i in range(n)) for cols in permutations(range(m), n))
            result = hungarian(matrix)
            assert result.feasible == (expected != inf)
            if result.feasible:
                assert result.total_cost == expected
                assert len({j for _, j in result.pairs}) == n


def test_hall_y_pareo_perfecto_caso_simple():
    left, right = ["Z1", "Z2"], ["B1", "B2"]
    graph = relation(left, right, [("Z1", "B1"), ("Z1", "B2"), ("Z2", "B2")])
    assert hall_condition(graph, left, right).holds
    result = perfect_matching(graph, left, right)
    assert result.feasible and set(result.pairs) == {("Z1", "B1"), ("Z2", "B2")}


def test_hall_testigo_de_falta_de_recursos():
    left, right = ["Z1", "Z2"], ["B1", "B2"]
    graph = relation(left, right, [("Z1", "B1"), ("Z2", "B1")])
    result = hall_condition(graph, left, right)
    assert not result.holds and result.subset == set(left) and result.neighbors == {"B1"}
    assert not perfect_matching(graph, left, right).feasible


def test_cubrir_incidentes_no_es_pareo_perfecto_si_sobran_recursos():
    graph = relation(["Z1"], ["B1", "B2"], [("Z1", "B1")])
    assert hall_condition(graph, ["Z1"], ["B1", "B2"]).holds
    assert not perfect_matching(graph, ["Z1"], ["B1", "B2"]).feasible


def test_hall_vacio_y_particion_invalida():
    assert hall_condition(Graph(), [], []).holds
    assert perfect_matching(Graph(), [], []).feasible
    graph = relation(["Z1"], ["B1"], [])
    with pytest.raises(ValueError):
        hall_condition(graph, ["Z1"], ["Z1"])
    graph.add_edge("Z1", "Z1")
    with pytest.raises(ValueError):
        perfect_matching(graph, ["Z1"], ["B1"])
