import pytest

from src.graph import Graph
from src.city import load_city, dispatch_problem
from src.matching import maximum_matching, greedy_maximal_matching


def relation(left, right, edges):
    graph = Graph()
    for vertex in left + right:
        graph.add_vertex(vertex)
    for u, v in edges:
        graph.add_edge(u, v)
    return graph


def test_pareo_maximo_caso_sencillo():
    """Caso sencillo, verificable a mano: dos incidentes, dos recursos,
    cada incidente con un solo recurso compatible y distinto."""
    left, right = ["Z1", "Z2"], ["B1", "B2"]
    graph = relation(left, right, [("Z1", "B1"), ("Z2", "B2")])

    result = maximum_matching(graph, left, right)

    assert result.cardinality == 2
    assert set(result.pairs) == {("Z1", "B1"), ("Z2", "B2")}
    assert result.saturated == {"Z1", "Z2", "B1", "B2"}
    assert result.unsaturated_left == set()
    assert result.unsaturated_right == set()


def test_pareo_maximo_deja_vertices_no_saturados():
    """Caso limite: sobran recursos y falta un incidente sin ningun
    recurso compatible, asi que ninguno de los dos queda saturado."""
    left, right = ["Z1", "Z2"], ["B1", "B2", "B3"]
    graph = relation(left, right, [("Z1", "B1")])  # Z2 no tiene ningun vecino

    result = maximum_matching(graph, left, right)

    assert result.cardinality == 1
    assert result.pairs == [("Z1", "B1")]
    assert result.unsaturated_left == {"Z2"}
    assert result.unsaturated_right == {"B2", "B3"}


def test_maximal_no_es_lo_mismo_que_maximo():
    """Con A-X, A-Y, B-X: si el pareo maximal elige A-X primero (el
    primer vecino libre, sin reasignar), B se queda sin pareja aunque el
    pareo maximo real sea de tamaño 2 (A-Y y B-X)."""
    left, right = ["A", "B"], ["X", "Y"]
    graph = relation(left, right, [("A", "X"), ("A", "Y"), ("B", "X")])

    maximal = greedy_maximal_matching(graph, left, right)
    maximo = maximum_matching(graph, left, right)

    assert maximal.cardinality == 1
    assert maximal.pairs == [("A", "X")]  # maximal: no se puede agregar nada mas

    assert maximo.cardinality == 2
    assert set(maximo.pairs) == {("A", "Y"), ("B", "X")}


def test_ejemplo_de_camino_incrementable_alterna_izquierda_y_derecha():
    """El camino de ejemplo debe alternar izquierda/derecha y, al
    reasignar, A termina con Y y B con X (ver test anterior)."""
    left, right = ["A", "B"], ["X", "Y"]
    graph = relation(left, right, [("A", "X"), ("A", "Y"), ("B", "X")])

    resultado = maximum_matching(graph, left, right)

    # B no tenia pareja; el camino alternante pasa por la pareja existente
    # de X (que era A) y termina en Y, que estaba libre.
    assert resultado.example_path == ["B", "X", "A", "Y"]


def test_pareo_maximo_particion_invalida():
    graph = relation(["Z1"], ["B1"], [])
    with pytest.raises(ValueError):
        maximum_matching(graph, ["Z1"], ["Z1"])

    graph.add_edge("Z1", "Z1")
    with pytest.raises(ValueError):
        maximum_matching(graph, ["Z1"], ["B1"])


def test_pareo_maximo_vacio():
    assert maximum_matching(Graph(), [], []).cardinality == 0


def test_pareo_maximo_con_ciudad_real():
    """Caso de ciudad: con los datos reales hay 5 incidentes y 7
    recursos. El pareo maximo debe cubrir los 5 incidentes (igual que la
    asignacion de Braulio) y dejar 2 recursos sin usar."""
    city = load_city()
    problem = dispatch_problem(city)
    left = [i["id"] for i in problem.incidents]
    right = [r["id"] for r in problem.resources]

    result = maximum_matching(problem.graph, left, right)

    assert result.cardinality == 5
    assert result.unsaturated_left == set()
    assert result.unsaturated_right == {"AMB2", "AMB3"}
