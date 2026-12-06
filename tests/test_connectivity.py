import pytest

from src.graph import Graph
from src.connectivity import (
    connected_components,
    strongly_connected_components,
    scc_de,
    alcanzabilidad_fuerte_desde,
)

RUTA_CIUDAD = "data/ciudad.json"


def test_connected_components_dos_sectores_desconectados():
    """Caso limite: dos sectores sin conexion entre si."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "C", "X", "Y"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("X", "Y", 1)

    componentes = connected_components(g)

    assert len(componentes) == 2
    assert {"A", "B", "C"} in componentes
    assert {"X", "Y"} in componentes


def test_connected_components_vertice_aislado():
    """Caso limite: un vertice sin ninguna arista debe ser su propia componente."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "C"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    # C queda aislado, sin aristas

    componentes = connected_components(g)

    assert len(componentes) == 2
    assert {"A", "B"} in componentes
    assert {"C"} in componentes


def test_connected_components_grafo_dirigido_lanza_error():
    """connected_components no aplica a grafos dirigidos."""
    g = Graph(dirigido=True)
    g.add_vertex("A")

    with pytest.raises(ValueError):
        connected_components(g)


def test_connected_components_ciudad_real():
    """Caso de ciudad: con los datos reales, la red debe quedar en una sola componente."""
    g = Graph.from_json(RUTA_CIUDAD)
    componentes = connected_components(g)

    assert len(componentes) == 1
    assert componentes[0] == set(g.vertices.keys())


def test_scc_ciclo_dirigido():
    """Caso sencillo: un ciclo dirigido A->B->C->A es una sola SCC."""
    g = Graph(dirigido=True)
    for v in ["A", "B", "C"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("C", "A", 1)

    sccs = strongly_connected_components(g)

    assert len(sccs) == 1
    assert sccs[0] == {"A", "B", "C"}


def test_scc_enlace_un_solo_sentido_entre_dos_sccs():
    """Caso limite: dos SCC (A<->B y C<->D) unidas por un enlace de un
    solo sentido B->C no deben mezclarse en una sola componente."""
    g = Graph(dirigido=True)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "A", 1)
    g.add_edge("C", "D", 1)
    g.add_edge("D", "C", 1)
    g.add_edge("B", "C", 1)  # enlace de un solo sentido, sin vuelta

    sccs = strongly_connected_components(g)

    assert len(sccs) == 2
    assert {"A", "B"} in sccs
    assert {"C", "D"} in sccs


def test_strongly_connected_components_grafo_no_dirigido_lanza_error():
    """strongly_connected_components no aplica a grafos no dirigidos."""
    g = Graph(dirigido=False)
    g.add_vertex("A")

    with pytest.raises(ValueError):
        strongly_connected_components(g)


def test_scc_de_vertice():
    g = Graph(dirigido=True)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "A", 1)
    g.add_edge("C", "D", 1)
    g.add_edge("D", "C", 1)
    g.add_edge("B", "C", 1)

    assert scc_de(g, "A") == {"A", "B"}
    assert scc_de(g, "D") == {"C", "D"}


def test_alcanzabilidad_fuerte_distingue_un_solo_sentido():
    """Desde A se alcanza C y D (por el enlace de un solo sentido B->C),
    pero la componente fuertemente conexa de A solo es {A, B}."""
    g = Graph(dirigido=True)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "A", 1)
    g.add_edge("C", "D", 1)
    g.add_edge("D", "C", 1)
    g.add_edge("B", "C", 1)

    resultado = alcanzabilidad_fuerte_desde(g, "A")

    assert resultado["alcanzables"] == {"A", "B", "C", "D"}
    assert resultado["componente_fuerte"] == {"A", "B"}
    assert resultado["solo_un_sentido"] == {"C", "D"}
