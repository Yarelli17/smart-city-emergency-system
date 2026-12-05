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
