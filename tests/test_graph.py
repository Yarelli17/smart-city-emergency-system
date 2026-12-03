import pytest
from src.graph import Graph


def test_grafo_simple_4_vertices():
    """Caso sencillo: 4 vertices y 4 aristas, verificado a mano."""
    g = Graph(dirigido=False, ponderado=True)
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("C")
    g.add_vertex("D")

    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 2)
    g.add_edge("C", "D", 3)
    g.add_edge("D", "A", 4)

    assert g.num_vertices() == 4
    assert g.num_edges() == 4

    # Como es no dirigido, A debe tener a B y a D como vecinos.
    vecinos_de_A = [v for (v, peso) in g.get_neighbors("A")]
    assert "B" in vecinos_de_A
    assert "D" in vecinos_de_A


def test_vertice_unico_sin_aristas():
    """Caso limite: un solo vertice, sin aristas."""
    g = Graph()
    g.add_vertex("Z1", nombre="Zona unica", tipo="zona")

    assert g.num_vertices() == 1
    assert g.num_edges() == 0
    assert g.get_neighbors("Z1") == []


def test_arista_a_vertice_inexistente_debe_fallar():
    """Caso sin solucion: no se puede conectar un vertice que no existe."""
    g = Graph()
    g.add_vertex("A")

    with pytest.raises(ValueError):
        g.add_edge("A", "NoExiste", 1)