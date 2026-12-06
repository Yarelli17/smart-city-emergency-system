from copy import deepcopy
from dataclasses import dataclass
import json
from math import inf, isfinite
from pathlib import Path
from src.graph import Graph
from src.traversal import bfs
from src.shortest_path import dijkstra, bellman_ford
from src.mst import kruskal, prim
from src.bipartite import two_color
from src.assignment import hall_condition, perfect_matching, hungarian
from src.connectivity import connected_components, strongly_connected_components
from src.tree import is_tree
from src.matching import maximum_matching

DEFAULT_CITY = Path(__file__).resolve().parents[1] / "data" / "ciudad.json"


@dataclass
class City:
    data: dict
    graph: Graph

    def change_street(self, origin, target, weight=None):
        """Cierra la calle si weight es None; de otro modo, actualiza su peso."""
        if target not in dict(self.graph.get_neighbors(origin)):
            raise ValueError("No existe esa calle en el escenario actual.")
        if weight is not None and (not isinstance(weight, (int, float)) or not isfinite(weight) or weight < 0):
            raise ValueError("La distancia debe ser un número finito mayor o igual a cero.")
        if weight is None:
            self.graph.remove_edge(origin, target)
        else:
            self.graph.update_edge(origin, target, weight)
        for edge in list(self.data["aristas"]):
            same = edge["origen"] == origin and edge["destino"] == target
            reverse = not self.graph.dirigido and edge["origen"] == target and edge["destino"] == origin
            if same or reverse:
                if weight is None:
                    self.data["aristas"].remove(edge)
                else:
                    edge["peso"] = weight


def load_city(path=DEFAULT_CITY):
    with open(path, encoding="utf-8-sig") as source:
        data = json.load(source)
    if not isinstance(data, dict) or not isinstance(data.get("vertices"), list) or not isinstance(data.get("aristas"), list):
        raise ValueError("El JSON debe contener listas de vértices y aristas.")
    graph = Graph(dirigido=data.get("dirigido", False), ponderado=data.get("ponderado", True))
    for vertex in data["vertices"]:
        identity = vertex["id"]
        if not isinstance(identity, str) or not identity or identity in graph.vertices:
            raise ValueError("Cada ubicación debe tener un identificador único de texto.")
        graph.add_vertex(identity, vertex.get("nombre"), vertex.get("tipo"))
    seen = set()
    for edge in data["aristas"]:
        weight = edge.get("peso", 1)
        if not isinstance(weight, (int, float)) or not isfinite(weight):
            raise ValueError("Los pesos deben ser números finitos.")
        if data.get("meta", {}).get("unidad_peso") == "km" and weight < 0:
            raise ValueError("Una distancia en kilómetros no puede ser negativa.")
        key = (edge["origen"], edge["destino"]) if graph.dirigido else frozenset((edge["origen"], edge["destino"]))
        if key in seen:
            raise ValueError("El escenario contiene calles repetidas entre las mismas ubicaciones.")
        seen.add(key)
        graph.add_edge(edge["origen"], edge["destino"], weight)
    return City(deepcopy(data), graph)


def infrastructure_graph(city):
    if "infraestructura" not in city.data:
        return None
    graph = Graph()
    for vertex in city.data["vertices"]:
        if vertex.get("tipo") in {"estacion", "hospital"}:
            graph.add_vertex(vertex["id"], vertex.get("nombre"), vertex.get("tipo"))
    for edge in city.data["infraestructura"]["aristas"]:
        graph.add_edge(edge["origen"], edge["destino"], edge["peso"])
    return graph


@dataclass
class DispatchProblem:
    graph: Graph
    incidents: list
    resources: list
    costs: list
    routes: dict

    def solve(self):
        return hungarian(self.costs)


def dispatch_problem(city):
    """Una fila por incidente y una columna por recurso disponible."""
    incidents = [v for v in city.data["vertices"] if v.get("servicio_requerido")]
    resources = []
    seen = set()
    for resource in city.data.get("recursos", []):
        identity = resource["id"]
        if identity in seen or identity in city.graph.vertices:
            raise ValueError("Los recursos deben tener identificadores únicos, distintos de las ubicaciones.")
        seen.add(identity)
        if resource["base"] not in city.graph.vertices:
            raise ValueError(f"La base de {identity} no existe.")
        capacity = resource.get("capacidad", 1)
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity not in (0, 1):
            raise ValueError("Esta versión admite un incidente por recurso; usa unidades con identificadores separados.")
        if resource.get("disponible", True) and capacity == 1:
            resources.append(resource)
    routes = {r["id"]: dijkstra(city.graph, r["base"]) for r in resources}
    relation = Graph()
    for item in incidents + resources:
        relation.add_vertex(item["id"], item.get("nombre", item["id"]), "zona" if item in incidents else "recurso")
    costs = []
    for incident in incidents:
        row = []
        for resource in resources:
            services = resource.get("servicios", [resource.get("tipo_servicio")])
            distance = routes[resource["id"]].distances[incident["id"]]
            limit = resource.get("distancia_maxima", inf)
            if not isinstance(limit, (int, float)) or limit < 0 or limit != limit:
                raise ValueError("La distancia máxima de un recurso debe ser no negativa.")
            allowed = incident["servicio_requerido"] in services and distance != inf and distance <= limit
            row.append(distance if allowed else inf)
            if allowed:
                relation.add_edge(incident["id"], resource["id"], distance)
        costs.append(row)
    return DispatchProblem(relation, incidents, resources, costs, routes)


def analyze_city(city):
    """Reúne los resultados de rutas, infraestructura y asignación."""
    graph = city.graph
    starts = [v for v, info in graph.vertices.items() if info.get("tipo") == "estacion"]
    source = starts[0] if starts else next(iter(graph.vertices), None)
    report = {"vertices": graph.num_vertices(), "calles": graph.num_edges(),
              "origen_recorrido": source,
              "alcanzables": bfs(graph, source)[0] if source is not None else []}
    if graph.dirigido:
        report["componentes_fuertes"] = [sorted(c) for c in strongly_connected_components(graph)]
    else:
        report["componentes_conexas"] = [sorted(c) for c in connected_components(graph)]
        report["es_arbol"] = is_tree(graph)
    if any(w < 0 for adjacent in graph.adyacencia.values() for _, w in adjacent):
        result = bellman_ford(graph, source) if source is not None else None
        report["costos"] = {v: cost if isfinite(cost) else None for v, cost in result.distances.items()} if result else {}
        report["asignacion"] = {"disponible": False, "motivo": "La asignación vial requiere distancias no negativas."}
        return report
    infrastructure = infrastructure_graph(city)
    if infrastructure is not None:
        k, p = kruskal(infrastructure), prim(infrastructure)
        report["infraestructura"] = {"costo_kruskal": k.total_cost, "costo_prim": p.total_cost,
                                    "componentes": k.components, "aristas": k.edges}
    problem = dispatch_problem(city)
    left = [i["id"] for i in problem.incidents]
    right = [r["id"] for r in problem.resources]
    hall = hall_condition(problem.graph, left, right)
    perfect = perfect_matching(problem.graph, left, right)
    assignment = problem.solve()
    report["bipartito"] = two_color(problem.graph).is_bipartite
    report["hall"] = {"cumple": hall.holds, "incidentes_testigo": sorted(hall.subset),
                      "recursos_vecinos": sorted(hall.neighbors)}
    report["pareo_perfecto"] = perfect.feasible
    maximo = maximum_matching(problem.graph, left, right)
    report["pareo_maximo"] = {
        "cardinalidad": maximo.cardinality,
        "incidentes_sin_cubrir": sorted(maximo.unsaturated_left),
        "recursos_sin_usar": sorted(maximo.unsaturated_right),
    }
    report["asignacion"] = {
        "cubre_incidentes": assignment.feasible, "distancia_total_km": assignment.total_cost,
        "pares": [{"incidente": left[i], "recurso": right[j], "distancia_km": problem.costs[i][j],
                   "ruta": problem.routes[right[j]].path_to(left[i])} for i, j in assignment.pairs]}
    return report
