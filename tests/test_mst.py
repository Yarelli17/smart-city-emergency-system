import json
import pytest
from src.graph import Graph
from src.mst import kruskal, prim


def graph_of(edges=(), vertices=("A", "B", "C", "D"), directed=False):
    g = Graph(dirigido=directed)
    for vertex in vertices:
        g.add_vertex(vertex)
    for edge in edges:
        g.add_edge(*edge)
    return g


@pytest.mark.parametrize("algorithm", [kruskal, prim])
def test_mst_simple(algorithm):
    g = graph_of([("A", "B", 1), ("B", "C", 2), ("C", "D", 3), ("A", "D", 10), ("A", "C", 8)])
    result = algorithm(g)
    assert result.connected and result.total_cost == 6
    assert len(result.edges) == 3


@pytest.mark.parametrize("algorithm", [kruskal, prim])
def test_mst_red_de_instalaciones(algorithm):
    data = json.load(open("data/ciudad.json", encoding="utf-8"))
    g = graph_of(vertices=[v["id"] for v in data["vertices"] if v["tipo"] in {"estacion", "hospital"}])
    for edge in data["infraestructura"]["aristas"]:
        g.add_edge(edge["origen"], edge["destino"], edge["peso"])
    result = algorithm(g)
    assert result.connected
    assert len(result.edges) == 5 and result.total_cost == 50


@pytest.mark.parametrize("algorithm", [kruskal, prim])
def test_mst_vacio_unico_y_desconectado(algorithm):
    assert algorithm(Graph()).edges == []
    assert algorithm(graph_of(vertices=("A",))).connected
    result = algorithm(graph_of([("A", "B", 2), ("C", "D", 4)]))
    assert not result.connected and result.components == 2
    assert result.total_cost == 6


@pytest.mark.parametrize("algorithm", [kruskal, prim])
def test_mst_pesos_negativos_paralelas_y_lazos(algorithm):
    g = graph_of([("A", "B", 9), ("A", "B", -1), ("B", "C", 0), ("A", "A", -20)], vertices=("A", "B", "C"))
    assert algorithm(g).total_cost == -1


@pytest.mark.parametrize("algorithm", [kruskal, prim])
def test_mst_no_acepta_dirigidos_ni_pesos_invalidos(algorithm):
    with pytest.raises(ValueError, match="no dirigido"):
        algorithm(graph_of(directed=True))
    with pytest.raises(ValueError, match="finitos"):
        algorithm(graph_of([("A", "B", float("nan"))]))


def test_prim_inicio_inexistente():
    with pytest.raises(ValueError):
        prim(graph_of(), "X")
