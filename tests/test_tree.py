import pytest

from src.graph import Graph
from src.tree import is_tree


def test_es_arbol_cadena():
    """Caso sencillo: una cadena A-B-C-D es un arbol."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("C", "D", 1)

    assert is_tree(g) is True


def test_no_es_arbol_ciclo():
    """Un ciclo A-B-C-A tiene V = 3 y E = 3; no es arbol (le falta aciclico)."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "C"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("C", "A", 1)

    assert is_tree(g) is False


def test_no_es_arbol_grafo_desconectado():
    """Caso limite: dos componentes, aunque alguna por si sola parezca arbol."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "X", "Y"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("X", "Y", 1)
    # V=4, E=2=V-2, ya falla el conteo, pero ademas esta desconectado

    assert is_tree(g) is False


def test_es_arbol_un_solo_vertice():
    """Caso limite: un solo vertice sin aristas es un arbol (V=1, E=0=V-1)."""
    g = Graph(dirigido=False)
    g.add_vertex("A")

    assert is_tree(g) is True


def test_grafo_vacio_no_es_arbol():
    """Caso limite: sin vertices no hay raiz posible, se define como NO arbol."""
    g = Graph(dirigido=False)

    assert is_tree(g) is False


def test_mismo_conteo_de_aristas_pero_no_es_arbol():
    """No basta con revisar E = V - 1: un ciclo A-B-C-A (V=3, E=3) mas un
    vertice aislado D (V=4, E=3=V-1) cumple el conteo, pero no es conexo
    ni aciclico, asi que no es un arbol."""
    g = Graph(dirigido=False)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("C", "A", 1)
    # D queda aislado

    assert g.num_edges() == g.num_vertices() - 1  # el conteo "engaña"
    assert is_tree(g) is False


def test_no_es_arbol_con_lazo():
    """Un lazo (arista de un vertice a si mismo) no es un grafo simple."""
    g = Graph(dirigido=False)
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", 1)
    g.add_edge("A", "A", 1)  # lazo

    assert is_tree(g) is False


def test_no_es_arbol_con_arista_paralela():
    """Dos aristas entre el mismo par de vertices no es un grafo simple."""
    g = Graph(dirigido=False)
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("A", "B", 1)
    g.add_edge("A", "B", 2)  # arista paralela

    assert is_tree(g) is False


def test_is_tree_grafo_dirigido_lanza_error():
    """is_tree no aplica a grafos dirigidos (otra definicion de arbol)."""
    g = Graph(dirigido=True)
    g.add_vertex("A")

    with pytest.raises(ValueError):
        is_tree(g)
