import json
from src.graph import Graph

RUTA_CIUDAD = "data/ciudad.json"


def _cargar_datos():
    with open(RUTA_CIUDAD, "r", encoding="utf-8") as archivo:
        return json.load(archivo)


def test_json_carga_sin_errores():
    """El archivo debe tener un formato JSON valido."""
    datos = _cargar_datos()
    assert "vertices" in datos
    assert "aristas" in datos


def test_minimos_de_vertices_y_aristas():
    """Debe cumplir los minimos del proyecto: 15+ vertices, 25+ aristas."""
    datos = _cargar_datos()
    assert len(datos["vertices"]) >= 15
    assert len(datos["aristas"]) >= 25


def test_tipos_minimos_de_vertices():
    """Debe haber al menos 3 estaciones, 3 hospitales y 5 zonas de incidente."""
    datos = _cargar_datos()
    tipos = [v["tipo"] for v in datos["vertices"]]
    assert tipos.count("estacion") >= 3
    assert tipos.count("hospital") >= 3
    assert tipos.count("zona") >= 5


def test_aristas_no_apuntan_a_vertice_inexistente():
    """Cada origen/destino de una arista debe existir en la lista de vertices."""
    datos = _cargar_datos()
    ids_validos = {v["id"] for v in datos["vertices"]}

    for arista in datos["aristas"]:
        assert arista["origen"] in ids_validos
        assert arista["destino"] in ids_validos


def test_pesos_no_negativos():
    """Los pesos (distancias) no deben ser negativos."""
    datos = _cargar_datos()
    for arista in datos["aristas"]:
        assert arista["peso"] >= 0


def test_graph_carga_ciudad_json():
    g = Graph.from_json(RUTA_CIUDAD)
    assert g.num_vertices() >= 15
    assert g.num_edges() >= 25