"""Menú de consola para analizar la ciudad sin abrir la interfaz gráfica.

Reutiliza `load_city` y `analyze_city` de city.py, y los algoritmos ya
existentes, para no duplicar lógica (ver docs/Pendientes_Karol.docx, T13).
"""
import json

from src.city import DEFAULT_CITY, load_city, analyze_city, dispatch_problem, infrastructure_graph
from src.traversal import bfs, dfs, alcanzables_desde
from src.connectivity import connected_components, strongly_connected_components, alcanzabilidad_fuerte_desde
from src.tree import is_tree
from src.shortest_path import dijkstra, bellman_ford
from src.mst import kruskal, prim
from src.bipartite import two_color
from src.assignment import hall_condition, perfect_matching
from src.matching import maximum_matching, greedy_maximal_matching


CANCELAR = "menu"

OPCIONES = {
    "1": "Cargar otro escenario",
    "2": "BFS / DFS desde una estacion",
    "3": "Componentes conexas / SCC",
    "4": "Verificar si la red es un arbol",
    "5": "Ruta mas corta (Dijkstra o Bellman-Ford)",
    "6": "Red de menor costo (Kruskal y Prim)",
    "7": "Grafo bipartito de incidentes y recursos",
    "8": "Pareo maximo (caminos incrementables)",
    "9": "Asignacion (Hall, pareo perfecto y hungaro)",
    "10": "Analisis completo de la ciudad",
    "0": "Salir",
}


class Cancelado(Exception):
    """El usuario escribio 'menu' para volver sin terminar la operacion."""


class ConsoleMenu:
    """Encapsula el estado del menu para poder probarlo sin terminal real:
    `entrada` y `salida` son funciones intercambiables (por defecto input/print)."""

    def __init__(self, entrada=input, salida=print):
        self.entrada = entrada
        self.salida = salida
        self.city = None

    # -- utilidades de entrada ------------------------------------------------
    def pedir(self, mensaje):
        return self.entrada(mensaje).strip()

    def pedir_opcion(self, mensaje, opciones):
        """Repite hasta recibir una opcion valida; nunca cierra el programa."""
        while True:
            valor = self.pedir(mensaje)
            if valor in opciones:
                return valor
            self.salida(f"Opcion invalida: '{valor}'. Elige una de: {', '.join(opciones)}.")

    def pedir_vertice(self, mensaje):
        """Pide un identificador de vertice; 'menu' cancela la operacion
        y vuelve al menu principal sin cerrar el programa."""
        while True:
            valor = self.pedir(mensaje)
            if valor.lower() == CANCELAR:
                raise Cancelado()
            if valor in self.city.graph.vertices:
                return valor
            disponibles = ", ".join(sorted(self.city.graph.vertices))
            self.salida(f"No existe el vertice '{valor}'. Escribe '{CANCELAR}' para cancelar, o uno de: {disponibles}.")

    # -- carga -----------------------------------------------------------------
    def load(self, ruta=None):
        """Carga un escenario; si falla, informa el error y conserva el
        escenario anterior (si habia uno) en vez de cerrar el programa."""
        ruta = ruta if ruta is not None else str(DEFAULT_CITY)
        try:
            self.city = load_city(ruta)
            self.salida(f"Escenario cargado: {ruta} "
                        f"({self.city.graph.num_vertices()} vertices, {self.city.graph.num_edges()} calles).")
        except (ValueError, OSError, KeyError, TypeError) as error:
            self.salida(f"No se pudo cargar '{ruta}': {error}")
        return self.city

    # -- acciones por opcion ----------------------------------------------------
    def run_traversal(self):
        inicio = self.pedir_vertice("Vertice de inicio: ")
        orden_bfs, distancias = bfs(self.city.graph, inicio)
        orden_dfs = dfs(self.city.graph, inicio)
        self.salida(f"BFS desde {inicio}: {orden_bfs}")
        self.salida(f"Distancias en numero de calles: {distancias}")
        self.salida(f"DFS desde {inicio}: {orden_dfs}")
        self.salida(f"Alcanzables desde {inicio}: {sorted(alcanzables_desde(self.city.graph, inicio))}")

    def run_connectivity(self):
        if self.city.graph.dirigido:
            sccs = strongly_connected_components(self.city.graph)
            self.salida(f"Componentes fuertemente conexas ({len(sccs)}): {[sorted(c) for c in sccs]}")
            estacion = self.pedir_vertice("Estacion para comparar alcanzabilidad (o 'menu'): ")
            resultado = alcanzabilidad_fuerte_desde(self.city.graph, estacion)
            self.salida(f"Alcanzables desde {estacion}: {sorted(resultado['alcanzables'])}")
            self.salida(f"Su componente fuerte: {sorted(resultado['componente_fuerte'])}")
            self.salida(f"Solo de ida (sin poder volver): {sorted(resultado['solo_un_sentido'])}")
        else:
            componentes = connected_components(self.city.graph)
            self.salida(f"Componentes conexas ({len(componentes)}): {[sorted(c) for c in componentes]}")

    def run_tree_check(self):
        if self.city.graph.dirigido:
            self.salida("El escenario es dirigido: verificar arbol solo aplica a grafos no dirigidos.")
            return
        resultado = is_tree(self.city.graph)
        self.salida(f"Es arbol: {resultado} "
                    f"(V={self.city.graph.num_vertices()}, E={self.city.graph.num_edges()})")

    def run_shortest_path(self):
        algoritmo = self.pedir_opcion("Algoritmo [1] Dijkstra  [2] Bellman-Ford: ", {"1", "2"})
        origen = self.pedir_vertice("Vertice de origen: ")
        destino = self.pedir_vertice("Vertice de destino: ")
        resultado = dijkstra(self.city.graph, origen) if algoritmo == "1" else bellman_ford(self.city.graph, origen)
        distancia = resultado.distances[destino]
        self.salida(f"Distancia {origen} -> {destino}: {distancia}")
        self.salida(f"Ruta: {resultado.path_to(destino)}")

    def run_mst(self):
        """Kruskal y Prim corren sobre la red de infraestructura entre
        instalaciones (estaciones/hospitales), no sobre todo el mapa de calles."""
        grafo = infrastructure_graph(self.city)
        if grafo is None:
            self.salida("Este escenario no define una red de infraestructura; no se puede calcular Kruskal/Prim.")
            return
        k, p = kruskal(grafo), prim(grafo)
        self.salida(f"Kruskal: costo {k.total_cost}, componentes {k.components}, aristas {k.edges}")
        self.salida(f"Prim: costo {p.total_cost}, componentes {p.components}, aristas {p.edges}")

    def run_bipartite(self):
        resultado = two_color(dispatch_problem(self.city).graph)
        self.salida(f"Es bipartito: {resultado.is_bipartite}")
        self.salida(f"Lado izquierdo (incidentes): {sorted(resultado.left)}")
        self.salida(f"Lado derecho (recursos): {sorted(resultado.right)}")

    def run_matching(self):
        problem = dispatch_problem(self.city)
        left = [i["id"] for i in problem.incidents]
        right = [r["id"] for r in problem.resources]
        maximal, maximo = greedy_maximal_matching(problem.graph, left, right), maximum_matching(problem.graph, left, right)
        self.salida(f"Pareo maximal (sin reasignar): {maximal.cardinality} -> {maximal.pairs}")
        self.salida(f"Pareo maximo (caminos incrementables): {maximo.cardinality} -> {maximo.pairs}")
        if maximo.example_path:
            self.salida(f"Ejemplo de camino incrementable: {' -> '.join(maximo.example_path)}")
        self.salida(f"Sin saturar: incidentes {sorted(maximo.unsaturated_left)}, recursos {sorted(maximo.unsaturated_right)}")

    def run_assignment(self):
        problem = dispatch_problem(self.city)
        left = [i["id"] for i in problem.incidents]
        right = [r["id"] for r in problem.resources]
        hall, perfect, asignacion = (hall_condition(problem.graph, left, right),
                                      perfect_matching(problem.graph, left, right), problem.solve())
        self.salida(f"Hall se cumple: {hall.holds} (testigo: {sorted(hall.subset)})")
        self.salida(f"Pareo perfecto posible: {perfect.feasible}")
        self.salida(f"Asignacion: cubre todos los incidentes={asignacion.feasible}, costo total={asignacion.total_cost}")
        for i, j in asignacion.pairs:
            self.salida(f"  {left[i]} -> {right[j]} ({problem.costs[i][j]} km)")

    def run_full_analysis(self):
        self.salida(json.dumps(analyze_city(self.city), ensure_ascii=False, indent=2, allow_nan=False))

    # -- bucle principal --------------------------------------------------------
    def run(self):
        self.load()
        while self.city is None:
            ruta = self.pedir("Ruta del escenario (vacio para cancelar): ")
            if not ruta:
                self.salida("No se cargo ningun escenario. Saliendo.")
                return
            self.load(ruta)

        acciones = {
            "2": self.run_traversal, "3": self.run_connectivity, "4": self.run_tree_check,
            "5": self.run_shortest_path, "6": self.run_mst, "7": self.run_bipartite,
            "8": self.run_matching, "9": self.run_assignment, "10": self.run_full_analysis,
        }

        while True:
            self._mostrar_menu()
            opcion = self.pedir_opcion("Elige una opcion: ", OPCIONES.keys())
            if opcion == "0":
                self.salida("Hasta luego.")
                return
            if opcion == "1":
                ruta = self.pedir("Ruta del nuevo escenario (vacio para la ciudad por defecto): ")
                self.load(ruta or None)
                continue
            try:
                acciones[opcion]()
            except Cancelado:
                self.salida("Operacion cancelada. Volviendo al menu.")
            except (ValueError, KeyError) as error:
                self.salida(f"No se pudo completar la operacion: {error}")

    def _mostrar_menu(self):
        descripcion = self.city.data.get("meta", {}).get("descripcion", "sin descripcion") if self.city else "sin escenario"
        self.salida("\n===== Sistema de emergencias urbanas =====")
        self.salida(f"Escenario actual: {descripcion}")
        for clave, texto in OPCIONES.items():
            self.salida(f" {clave}. {texto}")


def main():
    ConsoleMenu().run()


if __name__ == "__main__":
    main()
