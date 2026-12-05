import json
from src.graph import Graph
from src.bipartite import two_color


def test_dos_colores_brigadas_y_zonas():
    g = Graph()
    for v in ["BRI1", "BRI2", "Z1", "Z2"]:
        g.add_vertex(v)
    g.add_edge("BRI1", "Z1")
    g.add_edge("BRI1", "Z2")
    g.add_edge("BRI2", "Z2")
    result = two_color(g)
    assert result.is_bipartite
    assert result.left == {"BRI1", "BRI2"}
    assert result.right == {"Z1", "Z2"}


def test_relaciones_de_servicio_de_ciudad():
    data = json.load(open("data/ciudad.json", encoding="utf-8"))
    g = Graph()
    zones = [v for v in data["vertices"] if v["tipo"] == "zona"]
    for item in data["recursos"] + zones:
        g.add_vertex(item["id"])
    for resource in data["recursos"]:
        for zone in zones:
            if zone["servicio_requerido"] in resource["servicios"]:
                g.add_edge(resource["id"], zone["id"])
    assert two_color(g).is_bipartite


def test_ciclo_impar_no_es_bipartito():
    g = Graph()
    for v in "ABC":
        g.add_vertex(v)
    for u, v in [("A", "B"), ("B", "C"), ("C", "A")]:
        g.add_edge(u, v)
    result = two_color(g)
    assert not result.is_bipartite and result.conflict is not None


def test_vacio_aislados_y_lazo():
    assert two_color(Graph()).is_bipartite
    g = Graph()
    g.add_vertex("A")
    assert two_color(g).colors == {"A": 0}
    g.add_edge("A", "A")
    assert not two_color(g).is_bipartite


def test_dirigido_se_colorea_como_relacion_no_dirigida():
    g = Graph(dirigido=True)
    g.add_vertex("A")
    g.add_vertex("B")
    g.add_edge("B", "A")
    result = two_color(g)
    assert result.is_bipartite
    assert result.colors["A"] != result.colors["B"]
