from src.graph import Graph
from src.graph_representations import (
    build_adjacency_matrix,
    build_incidence_matrix,
    get_edge_list,
)


def test_matriz_adyacencia_grafo_pequeno():
    """Caso sencillo: 4 vertices, verificado a mano."""
    g = Graph(dirigido=False, ponderado=True)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 2)

    matriz, indices = build_adjacency_matrix(g)

    i_a, i_b, i_c = indices["A"], indices["B"], indices["C"]
    assert matriz[i_a][i_b] == 1
    assert matriz[i_b][i_a] == 1  # no dirigido: se refleja en ambos lados
    assert matriz[i_b][i_c] == 2
    assert matriz[i_a][i_c] == 0  # no hay arista directa A-C


def test_matriz_incidencia_grafo_dirigido():
    """Revisa los signos +1/-1 en un grafo dirigido."""
    g = Graph(dirigido=True, ponderado=True)
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", 5)

    matriz, indices, aristas = build_incidence_matrix(g)

    assert len(aristas) == 1
    col = 0
    assert matriz[indices["A"]][col] == 1   # salida
    assert matriz[indices["B"]][col] == -1  # llegada


def test_vertice_aislado_fila_y_columna_en_ceros():
    """Caso limite: un vertice sin aristas debe quedar en ceros."""
    g = Graph()
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_vertex("AISLADO")
    g.add_edge("A", "B", 1)

    matriz, indices = build_adjacency_matrix(g)
    i_aislado = indices["AISLADO"]

    assert all(x == 0 for x in matriz[i_aislado])  # su fila
    assert all(fila[i_aislado] == 0 for fila in matriz)  # su columna


def test_lista_de_aristas_no_duplica_en_no_dirigido():
    """El grafo no dirigido guarda la arista dos veces internamente,
    pero get_edge_list debe devolverla una sola vez."""
    g = Graph(dirigido=False)
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", 1)

    aristas = get_edge_list(g)
    assert len(aristas) == 1