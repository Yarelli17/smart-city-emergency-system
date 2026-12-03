from src.graph import Graph
from src.traversal import bfs, dfs, alcanzables_desde

RUTA_CIUDAD = "data/ciudad.json"


def _grafo_conectado_simple():
    """A - B - C, y A - D (en forma de estrella / cadena corta)."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("A", "D", 1)
    return g


def test_bfs_orden_y_distancias_grafo_simple():
    """Caso sencillo, verificado a mano."""
    g = _grafo_conectado_simple()
    orden, distancias = bfs(g, "A")

    assert orden[0] == "A"
    assert set(orden) == {"A", "B", "C", "D"}
    assert distancias["A"] == 0
    assert distancias["B"] == 1
    assert distancias["D"] == 1
    assert distancias["C"] == 2  # A -> B -> C


def test_dfs_visita_todos_los_vertices():
    g = _grafo_conectado_simple()
    orden = dfs(g, "A")

    assert orden[0] == "A"
    assert set(orden) == {"A", "B", "C", "D"}


def test_alcanzabilidad_desde_estacion_real():
    """Caso relacionado con el problema: que se pueda alcanzar desde E1 en ciudad.json."""
    g = Graph.from_json(RUTA_CIUDAD)
    alcanzables = alcanzables_desde(g, "E1")

    assert "E1" in alcanzables
    assert len(alcanzables) >= 1


def test_componentes_separadas_no_se_mezclan():
    """Caso limite: dos componentes separadas, iniciar en una no debe alcanzar la otra."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "X", "Y"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("X", "Y", 1)  # componente separada, sin conexion con A-B

    alcanzables = alcanzables_desde(g, "A")

    assert alcanzables == {"A", "B"}
    assert "X" not in alcanzables
    assert "Y" not in alcanzables


def test_dfs_no_entra_en_bucle_infinito_con_ciclo():
    """Caso limite: grafo con ciclo, no debe ciclar ni repetir vertices."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "C"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("C", "A", 1)  # cierra el ciclo

    orden = dfs(g, "A")

    assert len(orden) == 3  # cada vertice una sola vez
    assert set(orden) == {"A", "B", "C"}