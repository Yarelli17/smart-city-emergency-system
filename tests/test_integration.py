import json
from math import inf
import pytest
from src.city import load_city, analyze_city, dispatch_problem, infrastructure_graph
from src.shortest_path import dijkstra
from src.mst import kruskal


def test_flujo_ciudad_y_asignacion():
    city = load_city()
    report = analyze_city(city)
    assert len(report["alcanzables"]) == 15
    assert report["infraestructura"]["costo_kruskal"] == 50
    assert report["infraestructura"]["costo_prim"] == 50
    assert report["hall"]["cumple"] and report["bipartito"]
    assert not report["pareo_perfecto"]  # siete recursos para cinco incidentes
    assigned = report["asignacion"]
    assert assigned["cubre_incidentes"] and len(assigned["pares"]) == 5
    assert len({pair["recurso"] for pair in assigned["pares"]}) == 5
    assert assigned["distancia_total_km"] == pytest.approx(2.9 + 2.7 + 1.5 + 2.6 + 4.8)
    assert report["pendiente_karol"]


def test_restricciones_de_servicio_disponibilidad_y_distancia():
    city = load_city()
    city.data["recursos"][-1]["disponible"] = False  # única brigada de inundación
    report = analyze_city(city)
    assert not report["asignacion"]["cubre_incidentes"]
    assert report["hall"]["incidentes_testigo"] == ["Z5"]
    city = load_city()
    city.data["recursos"][-1]["distancia_maxima"] = 0
    assert not dispatch_problem(city).solve().feasible


def test_cerrar_calle_cambia_ruta_y_no_toca_archivo():
    city = load_city()
    before = dijkstra(city.graph, "E1").distances["Z1"]
    city.change_street("E1", "H1")
    after = dijkstra(city.graph, "E1").distances["Z1"]
    assert before == pytest.approx(3.1) and after == pytest.approx(3.3)
    assert dijkstra(load_city().graph, "E1").distances["Z1"] == before


def test_modificar_distancia_y_validar_calle():
    city = load_city()
    city.change_street("E1", "H1", 0.1)
    assert dijkstra(city.graph, "E1").distances["Z1"] == pytest.approx(1.4)
    with pytest.raises(ValueError):
        city.change_street("E1", "Z5")
    with pytest.raises(ValueError):
        city.change_street("E1", "H1", -1)


def test_incidente_inaccesible_no_genera_asignacion():
    city = load_city()
    for neighbor, _ in list(city.graph.get_neighbors("Z5")):
        city.change_street("Z5", neighbor)
    assert not dispatch_problem(city).solve().feasible
    assert analyze_city(city)["hall"]["incidentes_testigo"] == ["Z5"]


def test_datos_invalidos_y_capacidad_no_soportada(tmp_path):
    city = load_city()
    city.data["vertices"].append(dict(city.data["vertices"][0]))
    path = tmp_path / "duplicado.json"
    path.write_text(json.dumps(city.data), encoding="utf-8")
    with pytest.raises(ValueError, match="único"):
        load_city(path)
    city = load_city()
    city.data["recursos"][0]["capacidad"] = 2
    with pytest.raises(ValueError, match="un incidente"):
        dispatch_problem(city)


def test_escenario_dirigido_negativo_tiene_ruta_sin_asignacion_vial():
    report = analyze_city(load_city("data/costos_dirigidos.json"))
    assert report["costos"]["H1"] == 5
    assert not report["asignacion"]["disponible"]


def test_asignacion_sin_incidentes_y_red_desconectada(tmp_path):
    city = load_city()
    for v in city.data["vertices"]:
        v.pop("servicio_requerido", None)
    problem = dispatch_problem(city)
    assert problem.solve().feasible and problem.solve().total_cost == 0
    city.data["infraestructura"]["aristas"] = []
    assert kruskal(infrastructure_graph(city)).components == 6

