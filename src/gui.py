import math
import tkinter as tk
from tkinter import filedialog, ttk
from pathlib import Path
from src.city import DEFAULT_CITY, load_city, infrastructure_graph, dispatch_problem, analyze_city
from src.graph_representations import get_edge_list
from src.shortest_path import dijkstra, bellman_ford
from src.mst import kruskal, prim
from src.bipartite import two_color
from src.assignment import hall_condition, perfect_matching
from src.connectivity import connected_components, strongly_connected_components
from src.tree import is_tree
from src.matching import maximum_matching, greedy_maximal_matching

PAPER = "#f3f1eb"
INK = "#30372f"
COLORS = {"estacion": "#657456", "hospital": "#527684", "zona": "#ad7155",
          "recurso": "#657456", "cruce": "#8a8c82"}


class EmergencyApp:
    def __init__(self, root, path=DEFAULT_CITY):
        self.root = root
        self.path = Path(path)
        self.city = load_city(self.path)
        self.display_graph = self.city.graph
        self.highlighted = set()
        self.layout = None
        self.last_error = None
        root.title("Sistema de emergencias urbanas")
        root.geometry("1180x760")
        root.minsize(1000, 720)
        root.configure(bg=PAPER)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background=PAPER, foreground=INK)
        style.configure("TButton", padding=(12, 7))
        style.configure("TCombobox", padding=5)
        style.configure("TLabelFrame", background=PAPER)
        style.configure("TFrame", background=PAPER)
        shell = ttk.Frame(root, padding=22)
        shell.pack(fill="both", expand=True)
        header = ttk.Frame(shell)
        header.pack(fill="x", pady=(0, 16))
        ttk.Label(header, text="Emergencias urbanas", font=("Cambria", 26)).pack(side="left")
        ttk.Button(header, text="Cargar ciudad", command=self.open_file).pack(side="right")
        self.summary = ttk.Label(shell)
        self.summary.pack(anchor="w", pady=(0, 12))
        main = ttk.Frame(shell)
        main.pack(fill="both", expand=True)
        controls = ttk.Frame(main, width=285)
        controls.pack(side="left", fill="y", padx=(0, 20))
        controls.pack_propagate(False)
        ttk.Label(controls, text="Consulta", font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 12))
        self.algorithm = tk.StringVar(value="Dijkstra")
        self._combo(controls, "Algoritmo", self.algorithm,
                    ["Dijkstra", "Bellman-Ford", "Kruskal", "Prim", "Componentes", "Árbol",
                     "Bipartito", "Hall", "Pareo perfecto", "Pareo máximo", "Asignación"])
        self.origin = tk.StringVar()
        self.target = tk.StringVar()
        self.origin_box = self._combo(controls, "Origen", self.origin, [])
        self.target_box = self._combo(controls, "Destino", self.target, [])
        ttk.Button(controls, text="Calcular", command=self.run_algorithm).pack(fill="x", pady=(4, 8))
        ttk.Button(controls, text="Análisis general", command=self.show_analysis).pack(fill="x")
        ttk.Separator(controls).pack(fill="x", pady=18)
        ttk.Label(controls, text="Cambiar una calle", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        ttk.Label(controls, text="Usa el origen y destino de arriba.", foreground="#6b7165").pack(anchor="w", pady=(5, 8))
        self.new_weight = tk.StringVar(value="2.0")
        ttk.Label(controls, text="Nueva distancia en km").pack(anchor="w")
        ttk.Entry(controls, textvariable=self.new_weight).pack(fill="x", pady=(5, 8))
        actions = ttk.Frame(controls)
        actions.pack(fill="x")
        ttk.Button(actions, text="Actualizar", command=lambda: self.edit_street(False)).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ttk.Button(actions, text="Cerrar calle", command=lambda: self.edit_street(True)).pack(side="left", expand=True, fill="x")
        ttk.Button(controls, text="Restaurar escenario", command=self.reload).pack(fill="x", pady=(8, 12))
        ttk.Label(controls, text="Los cambios se aplican solo a esta sesión.",
                  foreground="#6b7165", wraplength=275).pack(anchor="w")
        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True)
        legend = ttk.Frame(right)
        legend.pack(fill="x", pady=(0, 8))
        for kind, label in [("estacion", "Estación"), ("hospital", "Hospital"), ("zona", "Incidente"), ("cruce", "Cruce")]:
            ttk.Label(legend, text="● " + label, foreground=COLORS[kind]).pack(side="left", padx=(0, 18))
        self.canvas = tk.Canvas(right, bg="#fffefa", highlightthickness=1, highlightbackground="#d0d1c8", height=420)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw())
        output_frame = ttk.Frame(right)
        output_frame.pack(fill="x", pady=(12, 0))
        self.output = tk.Text(output_frame, height=7, wrap="word", font=("Consolas", 10),
                              bg="#fffefa", fg=INK, relief="solid", borderwidth=1, padx=12, pady=10)
        scrollbar = ttk.Scrollbar(output_frame, command=self.output.yview)
        self.output.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.output.pack(fill="x", expand=True)
        self._refresh_choices()

    @staticmethod
    def _combo(parent, label, variable, values):
        ttk.Label(parent, text=label).pack(anchor="w", pady=(0, 4))
        box = ttk.Combobox(parent, textvariable=variable, values=values, state="readonly")
        box.pack(fill="x", pady=(0, 12))
        return box

    def _refresh_choices(self):
        ids = list(self.city.graph.vertices)
        self.origin_box["values"] = self.target_box["values"] = ids
        self.origin.set("E1" if "E1" in ids else ids[0] if ids else "")
        self.target.set("Z1" if "Z1" in ids else ids[-1] if ids else "")
        self.summary.configure(text=f"{self.path.name}   ·   {len(ids)} ubicaciones   ·   {self.city.graph.num_edges()} calles")

    def write(self, text):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def _set_view(self, graph, edges=(), layout=None):
        self.display_graph, self.layout = graph, layout
        self.highlighted = {(u, v) for u, v, *_ in edges}
        self.draw()

    def _error(self, error):
        self.last_error = str(error)
        self._set_view(self.city.graph)
        self.write("No se pudo calcular: " + str(error))

    def run_algorithm(self):
        self.last_error = None
        try:
            algorithm = self.algorithm.get()
            if algorithm in ("Dijkstra", "Bellman-Ford"):
                function = dijkstra if algorithm == "Dijkstra" else bellman_ford
                result = function(self.city.graph, self.origin.get())
                route = result.path_to(self.target.get())
                self._set_view(self.city.graph, list(zip(route, route[1:])))
                if not route:
                    self.write(f"No existe una ruta de {self.origin.get()} a {self.target.get()}.")
                else:
                    unit = self.city.data.get("meta", {}).get("unidad_peso", "unidades de peso")
                    self.write(f"{algorithm}\nRuta: {' → '.join(route)}\nTotal: {result.distances[self.target.get()]:g} {unit}")
            elif algorithm in ("Kruskal", "Prim"):
                graph = infrastructure_graph(self.city)
                if graph is None:
                    raise ValueError("Este escenario no tiene una red de infraestructura.")
                result = kruskal(graph) if algorithm == "Kruskal" else prim(graph)
                self._set_view(graph, result.edges)
                lines = [f"{u} — {v}: {w:g}" for u, v, w in result.edges]
                status = "Red conectada" if result.connected else f"Red sin conexión completa: {result.components} componentes"
                unit = self.city.data["infraestructura"].get("unidad_peso", "unidades de costo")
                self.write(f"{algorithm} · {status}\n" + "\n".join(lines) + f"\nCosto total: {result.total_cost:g} {unit}")
            elif algorithm in ("Componentes", "Árbol"):
                self._connectivity_algorithm(algorithm)
            else:
                self._resource_algorithm(algorithm)
        except (ValueError, KeyError, TypeError, OSError) as error:
            self._error(error)

    def _connectivity_algorithm(self, algorithm):
        graph = self.city.graph
        self._set_view(graph)
        if algorithm == "Componentes":
            if graph.dirigido:
                sccs = strongly_connected_components(graph)
                self.write(f"Componentes fuertemente conexas ({len(sccs)}):\n"
                           + "\n".join(f"  {sorted(c)}" for c in sccs))
            else:
                componentes = connected_components(graph)
                self.write(f"Componentes conexas ({len(componentes)}):\n"
                           + "\n".join(f"  {sorted(c)}" for c in componentes))
        else:  # "Árbol"
            if graph.dirigido:
                raise ValueError("Verificar árbol solo aplica a redes no dirigidas.")
            resultado = is_tree(graph)
            texto = "Es un árbol" if resultado else "No es un árbol"
            self.write(f"{texto} (V={graph.num_vertices()}, E={graph.num_edges()}).")

    def _resource_algorithm(self, algorithm):
        problem = dispatch_problem(self.city)
        left = [i["id"] for i in problem.incidents]
        right = [r["id"] for r in problem.resources]
        layout = {}
        for column, items in enumerate([left, right]):
            for i, vertex in enumerate(items):
                layout[vertex] = (column, i / max(1, len(items) - 1))
        self._set_view(problem.graph, layout=layout)
        if algorithm == "Bipartito":
            result = two_color(problem.graph)
            self.write(f"Grafo bipartito: {'sí' if result.is_bipartite else 'no'}\n"
                       + f"Incidentes: {', '.join(left) or 'ninguno'}\nRecursos: {', '.join(right) or 'ninguno'}")
        elif algorithm == "Hall":
            result = hall_condition(problem.graph, left, right)
            text = "Hall: se pueden cubrir todos los incidentes."
            if not result.holds:
                text = (f"No se cumple Hall.\nIncidentes: {', '.join(sorted(result.subset))}\n"
                        f"Recursos que pueden atenderlos: {', '.join(sorted(result.neighbors)) or 'ninguno'}\n"
                        f"{len(result.subset)} incidentes compiten por {len(result.neighbors)} recursos.")
            self.write(text)
        elif algorithm == "Pareo perfecto":
            result = perfect_matching(problem.graph, left, right)
            self._set_view(problem.graph, result.pairs, layout)
            if result.feasible:
                self.write("Pareo perfecto: ambos grupos están cubiertos.\n"
                           + "\n".join(f"{i} — {r}" for i, r in result.pairs))
            else:
                self.write("No hay pareo perfecto.\n"
                           + f"Incidentes: {len(left)} · Recursos: {len(right)}")
        elif algorithm == "Pareo máximo":
            maximal = greedy_maximal_matching(problem.graph, left, right)
            maximo = maximum_matching(problem.graph, left, right)
            self._set_view(problem.graph, maximo.pairs, layout)
            lines = [f"Pareo maximal (sin reasignar): {maximal.cardinality}",
                     f"Pareo máximo (caminos incrementables): {maximo.cardinality}"]
            if maximo.example_path:
                lines.append("Ejemplo de camino incrementable: " + " → ".join(maximo.example_path))
            lines.append("Sin saturar — incidentes: " + (", ".join(sorted(maximo.unsaturated_left)) or "ninguno")
                         + "; recursos: " + (", ".join(sorted(maximo.unsaturated_right)) or "ninguno"))
            self.write("\n".join(lines))
        elif algorithm == "Asignación":
            result = problem.solve()
            if not result.feasible:
                self.write("No es posible cubrir todos los incidentes con recursos distintos.")
                return
            edges, lines = [], []
            for i, j in result.pairs:
                incident, resource = left[i], right[j]
                route = problem.routes[resource].path_to(incident)
                edges.extend(zip(route, route[1:]))
                lines.append(f"{resource} → {incident}: {problem.costs[i][j]:g} km\n  {' → '.join(route)}")
            self._set_view(self.city.graph, edges)
            self.write("Asignación de menor distancia\n" + "\n".join(lines)
                       + f"\nTotal: {result.total_cost:g} km.")
        else:
            raise ValueError("Selecciona un algoritmo de la lista.")

    def show_analysis(self):
        self.last_error = None
        try:
            report = analyze_city(self.city)
            self._set_view(self.city.graph)
            lines = [f"Ciudad: {report['vertices']} ubicaciones y {report['calles']} calles.",
                     f"BFS desde {report['origen_recorrido']}: {len(report['alcanzables'])} ubicaciones alcanzables."]
            if "infraestructura" in report:
                net = report["infraestructura"]
                lines.append(f"Infraestructura: Kruskal = {net['costo_kruskal']:g}; Prim = {net['costo_prim']:g} unidades de costo.")
                lines.append(f"Componentes de la red propuesta: {net['componentes']}.")
            if "hall" in report:
                lines.append("Hall: " + ("hay recursos suficientes." if report["hall"]["cumple"] else "no alcanza la cobertura."))
                lines.append("Pareo perfecto: " + ("sí." if report["pareo_perfecto"] else "no cubre ambos lados."))
                assigned = report["asignacion"]
                lines.append(f"Asignación: {assigned['distancia_total_km']:g} km." if assigned["cubre_incidentes"] else "No es posible cubrir todos los incidentes.")
                lines.extend(f"  {p['recurso']} → {p['incidente']}: {p['distancia_km']:g} km" for p in assigned["pares"])
            else:
                lines.append(report["asignacion"]["motivo"])
            self.write("\n".join(lines))
        except (ValueError, KeyError, TypeError, OSError) as error:
            self._error(error)

    def edit_street(self, close=False):
        self.last_error = None
        try:
            self.city.change_street(self.origin.get(), self.target.get(),
                                    None if close else float(self.new_weight.get()))
            self._refresh_summary()
            self._set_view(self.city.graph)
            self.write("Calle cerrada." if close else "Distancia actualizada.")
        except (ValueError, KeyError, TypeError) as error:
            self._error(error)

    def _refresh_summary(self):
        self.summary.configure(text=f"{self.path.name}   ·   {self.city.graph.num_vertices()} ubicaciones   ·   {self.city.graph.num_edges()} calles")

    def reload(self):
        try:
            city = load_city(self.path)
            self.city = city
            self._refresh_choices()
            self._set_view(city.graph)
            self.write("Escenario restaurado.")
        except (ValueError, OSError, KeyError, TypeError) as error:
            self._error(error)

    def open_file(self):
        path = filedialog.askopenfilename(title="Cargar una ciudad", initialdir=self.path.parent,
                                          filetypes=[("Archivos JSON", "*.json")])
        if not path:
            return
        try:
            city = load_city(path)
            self.city, self.path = city, Path(path)
            self._refresh_choices()
            self._set_view(city.graph)
            self.write("Escenario cargado.")
        except (ValueError, OSError, KeyError, TypeError) as error:
            self._error(error)

    def draw(self):
        canvas = self.canvas
        canvas.delete("all")
        graph = self.display_graph
        if not graph.vertices:
            canvas.create_text(120, 60, text="No hay ubicaciones en este escenario.", fill=INK, anchor="w")
            return
        raw = self.layout or {}
        if self.layout is None:
            metadata = {v["id"]: v for v in self.city.data["vertices"]}
            for i, vertex in enumerate(graph.vertices):
                item = metadata.get(vertex, {})
                x, y = item.get("x"), item.get("y")
                if not isinstance(x, (int, float)) or not isinstance(y, (int, float)) or not math.isfinite(x) or not math.isfinite(y):
                    angle = 2 * math.pi * i / len(graph.vertices)
                    x, y = math.cos(angle), math.sin(angle)
                raw[vertex] = (x, y)
        min_x, max_x = min(x for x, y in raw.values()), max(x for x, y in raw.values())
        min_y, max_y = min(y for x, y in raw.values()), max(y for x, y in raw.values())
        width, height = max(200, canvas.winfo_width()), max(200, canvas.winfo_height())
        positions = {vertex: (90 + (x - min_x) / (max_x - min_x or 1) * (width - 180),
                              38 + (y - min_y) / (max_y - min_y or 1) * (height - 92))
                     for vertex, (x, y) in raw.items()}
        for origin, target, weight in get_edge_list(graph):
            x1, y1 = positions[origin]
            x2, y2 = positions[target]
            active = (origin, target) in self.highlighted or (not graph.dirigido and (target, origin) in self.highlighted)
            color = "#4d633c" if active else "#c5c8bd"
            canvas.create_line(x1, y1, x2, y2, fill=color, width=4 if active else 1.3,
                               arrow=tk.LAST if graph.dirigido else tk.NONE)
            if self.layout is None:
                middle_x, middle_y = ((x1+x2)/2 + 30, (y1+y2)/2) if abs(x1-x2) < 1 else ((x1+x2)/2 + 9, (y1+y2)/2 - 10)
                label = canvas.create_text(middle_x, middle_y, text=f"{weight:g}", fill="#596150", font=("Segoe UI", 9))
                box = canvas.bbox(label)
                background = canvas.create_rectangle(box, fill="#fffefa", outline="")
                canvas.tag_lower(background, label)
        for vertex, (x, y) in positions.items():
            info = graph.vertices[vertex]
            color = COLORS.get(info.get("tipo"), "#8a8c82")
            canvas.create_oval(x-19, y-19, x+19, y+19, fill=color, outline="#fffefa", width=2)
            canvas.create_text(x, y, text=vertex, fill="white", font=("Segoe UI", 10, "bold"))
            name = info.get("nombre")
            if name and name != vertex:
                label = canvas.create_text(x, y+30, text=name, width=138, fill=INK, font=("Segoe UI", 9))
                background = canvas.create_rectangle(canvas.bbox(label), fill="#fffefa", outline="")
                canvas.tag_lower(background, label)


def launch(path=DEFAULT_CITY):
    root = tk.Tk()
    try:
        EmergencyApp(root, path)
    except (ValueError, KeyError, TypeError, OSError):
        root.destroy()
        raise
    root.mainloop()


if __name__ == "__main__":
    launch()
