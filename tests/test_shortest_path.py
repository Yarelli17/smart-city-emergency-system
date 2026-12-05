import math
import pytest
from src.graph import Graph
from src.shortest_path import dijkstra


def make_graph(edges=(), vertices=("A", "B", "C", "D"), directed=False):
    graph = Graph(dirigido=directed)
    for vertex in vertices:
        graph.add_vertex(vertex)
    for edge in edges:
        graph.add_edge(*edge)
    return graph


def test_dijkstra_simple_mejora_ruta_directa():
    graph = make_graph([("A", "B", 1), ("B", "C", 2), ("A", "C", 8)])
    result = dijkstra(graph, "A")
    assert result.distances["C"] == 3
    assert result.path_to("C") == ["A", "B", "C"]
    assert result.path_to("D") == []
    assert math.isinf(result.distances["D"])


def test_dijkstra_ciudad():
    result = dijkstra(Graph.from_json("data/ciudad.json"), "E1")
    assert result.distances["Z1"] == pytest.approx(3.1)
    assert result.path_to("Z1") == ["E1", "H1", "Z1"]


def test_dijkstra_origen_unico_y_peso_cero():
    graph = make_graph([("A", "B", 0)])
    assert dijkstra(graph, "A").distances["B"] == 0
    assert dijkstra(graph, "A").path_to("A") == ["A"]
    assert dijkstra(make_graph(vertices=("A",)), "A").distances == {"A": 0}


def test_dijkstra_rechaza_negativos_y_origen_inexistente():
    with pytest.raises(ValueError, match="negativos"):
        dijkstra(make_graph([("A", "B", -1)]), "A")
    with pytest.raises(ValueError, match="origen"):
        dijkstra(make_graph(), "X")


@pytest.mark.parametrize("weight", [float("nan"), float("inf"), "2"])
def test_dijkstra_pesos_invalidos(weight):
    with pytest.raises(ValueError, match="finitos"):
        dijkstra(make_graph([("A", "B", weight)]), "A")

from src.shortest_path import bellman_ford, NegativeCycleError


def test_bellman_ford_costos_negativos_sin_ciclo():
    graph = Graph.from_json("data/costos_dirigidos.json")
    assert graph.dirigido
    result = bellman_ford(graph, "E1")
    assert result.distances["H1"] == 5
    assert result.path_to("H1") == ["E1", "C1", "Z1", "H1"]
    with pytest.raises(ValueError):
        dijkstra(graph, "E1")


def test_bellman_ford_detecta_ciclo_negativo_alcanzable():
    graph = make_graph([("A", "B", 1), ("B", "C", -3), ("C", "B", 1)], directed=True)
    with pytest.raises(NegativeCycleError):
        bellman_ford(graph, "A")


def test_bellman_ford_no_confunde_ciclo_inalcanzable():
    graph = make_graph([("C", "D", -2), ("D", "C", 1)], directed=True)
    result = bellman_ford(graph, "A")
    assert result.path_to("D") == []
    assert result.path_to("A") == ["A"]


def test_bellman_ford_ciudad_coincide_con_dijkstra():
    graph = Graph.from_json("data/ciudad.json")
    assert bellman_ford(graph, "E1").distances == dijkstra(graph, "E1").distances


def test_bellman_ford_caso_unico_y_arista_negativa_no_dirigida():
    assert bellman_ford(make_graph(vertices=("A",)), "A").distances == {"A": 0}
    with pytest.raises(NegativeCycleError):
        bellman_ford(make_graph([("A", "B", -1)]), "A")


def test_bellman_ford_origen_invalido_y_peso_infinito():
    with pytest.raises(ValueError):
        bellman_ford(make_graph(), "X")
    with pytest.raises(ValueError):
        bellman_ford(make_graph([("A", "B", math.inf)]), "A")
