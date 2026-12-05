"""Comparación de tamaños; los tiempos medidos no reemplazan el análisis Big O."""
import argparse
import json
import platform
from statistics import median
from time import perf_counter
from src.graph import Graph
from src.shortest_path import dijkstra, bellman_ford
from src.mst import kruskal, prim
from src.bipartite import two_color
from src.assignment import hungarian, hall_condition


def milliseconds(function, repetitions=5):
    samples = []
    for _ in range(repetitions):
        start = perf_counter()
        function()
        samples.append((perf_counter() - start) * 1000)
    return round(median(samples), 4)


def measure():
    rows = []
    for size in (50, 200, 800):
        graph = Graph()
        for i in range(size):
            graph.add_vertex(str(i))
        for i in range(size - 1):
            graph.add_edge(str(i), str(i + 1), 1)
        for i in range(size - 3):
            graph.add_edge(str(i), str(i + 3), 2)
        for name, function in [
            ("Dijkstra", lambda: dijkstra(graph, "0")),
            ("Bellman-Ford", lambda: bellman_ford(graph, "0")),
            ("Kruskal", lambda: kruskal(graph)),
            ("Prim", lambda: prim(graph)),
            ("Bipartito", lambda: two_color(graph)),
        ]:
            rows.append({"algoritmo": name, "vertices": size, "aristas": graph.num_edges(),
                         "mediana_ms": milliseconds(function)})
    for size in (10, 30, 60):
        costs = [[abs(i-j) + (i*j % 7) for j in range(size)] for i in range(size)]
        rows.append({"algoritmo": "Húngaro", "filas": size, "columnas": size,
                     "mediana_ms": milliseconds(lambda: hungarian(costs))})
    for size in (4, 8, 12):
        graph = Graph()
        left, right = [f"Z{i}" for i in range(size)], [f"R{i}" for i in range(size)]
        for vertex in left + right:
            graph.add_vertex(vertex)
        for origin in left:
            for target in right:
                graph.add_edge(origin, target)
        rows.append({"algoritmo": "Hall", "incidentes": size, "recursos": size,
                     "mediana_ms": milliseconds(lambda: hall_condition(graph, left, right))})
    return {"python": platform.python_version(), "plataforma": platform.platform(),
            "repeticiones": 5, "estadistico": "mediana", "mediciones": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output")
    args = parser.parse_args()
    text = json.dumps(measure(), ensure_ascii=False, indent=2)
    if args.output:
        from pathlib import Path
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
