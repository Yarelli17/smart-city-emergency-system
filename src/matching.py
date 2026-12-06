"""Pareo maximo con caminos incrementables (algoritmo de Kuhn) sobre un
grafo bipartito, como el que construye dispatch_problem(city) en city.py:
una fila por incidente, una columna por recurso, y una arista cuando el
recurso puede atender ese incidente.

A diferencia de un recorrido sobre toda la ciudad (ver traversal.py), aqui
la recursion esta acotada por el numero de incidentes/recursos, no por el
tamaño del mapa, asi que un DFS recursivo es seguro y mas claro que llevar
la pila a mano.
"""
from dataclasses import dataclass


@dataclass
class MatchingResult:
    pairs: list  # lista de (vertice_izquierdo, vertice_derecho)
    saturated: set
    unsaturated_left: set
    unsaturated_right: set
    example_path: list | None = None  # ejemplo de camino alternante/incrementable

    @property
    def cardinality(self):
        return len(self.pairs)


def _vecinos_por_lado(graph, left, right):
    """Valida la particion (igual que assignment._partitions) y devuelve,
    para cada vertice de la izquierda, el conjunto de vecinos del lado
    derecho."""
    left, right = list(left), list(right)
    izquierda, derecha = set(left), set(right)
    if len(izquierda) != len(left) or len(derecha) != len(right):
        raise ValueError("Una particion contiene vertices repetidos.")
    if izquierda & derecha or izquierda | derecha != set(graph.vertices):
        raise ValueError("Las particiones deben ser disjuntas y cubrir el grafo.")

    vecinos = {u: set() for u in left}
    for origen, adyacentes in graph.adyacencia.items():
        for destino, _ in adyacentes:
            if (origen in izquierda) == (destino in izquierda):
                raise ValueError("Hay una arista dentro de una misma particion.")
            if origen in izquierda:
                vecinos[origen].add(destino)
            else:
                vecinos[destino].add(origen)
    return left, right, vecinos


def _buscar_camino_incrementable(vecinos, pareja_derecha, u, visitados, camino):
    """DFS recursivo: intenta encontrar un camino alternante que termine en
    un vertice derecho libre, reasignando parejas en el camino si hace
    falta. `camino` acumula el recorrido para poder mostrarlo como ejemplo."""
    for v in sorted(vecinos[u]):
        if v in visitados:
            continue
        visitados.add(v)
        camino.append(v)

        if v not in pareja_derecha:
            pareja_derecha[v] = u  # v esta libre: el camino incrementable termina aqui
            return True

        siguiente = pareja_derecha[v]
        camino.append(siguiente)
        if _buscar_camino_incrementable(vecinos, pareja_derecha, siguiente, visitados, camino):
            pareja_derecha[v] = u
            return True

        camino.pop()  # no funciono por este vecino: deshacer y probar otro
        camino.pop()

    return False


def maximum_matching(graph, left, right):
    """Pareo maximo por caminos incrementables (Kuhn): arranca sin ninguna
    pareja y, para cada vertice izquierdo, busca un camino alternante que
    aumente el pareo actual.

    Complejidad: O(V * E). Hasta V caminos incrementables (uno por vertice
    izquierdo), cada uno recorre en el peor caso todas las aristas.
    Espacio O(V) para el pareo y los vertices visitados en cada busqueda."""
    left, right, vecinos = _vecinos_por_lado(graph, left, right)
    pareja_derecha = {}
    ejemplo_camino = None

    for u in left:
        visitados = set()
        camino = [u]
        if _buscar_camino_incrementable(vecinos, pareja_derecha, u, visitados, camino):
            # Se guarda el camino mas largo encontrado: ilustra mejor la
            # alternancia (pareja existente / arista libre) que uno trivial.
            if ejemplo_camino is None or len(camino) > len(ejemplo_camino):
                ejemplo_camino = list(camino)

    pairs = sorted((u, v) for v, u in pareja_derecha.items())
    saturados = {u for u, _ in pairs} | {v for _, v in pairs}
    no_saturados_izq = set(left) - {u for u, _ in pairs}
    no_saturados_der = set(right) - {v for _, v in pairs}

    return MatchingResult(pairs, saturados, no_saturados_izq, no_saturados_der, ejemplo_camino)


def greedy_maximal_matching(graph, left, right):
    """Pareo MAXIMAL (no necesariamente MAXIMO): recorre los vertices
    izquierdos una sola vez y los empareja con el primer vecino libre que
    encuentra, sin reasignar nada despues. No se puede agregar ninguna
    arista mas sin quitar otra, pero puede quedar mas chico que el pareo
    maximo real (ver test_matching.py para un ejemplo concreto)."""
    left, right, vecinos = _vecinos_por_lado(graph, left, right)
    usados_derecha = set()
    pairs = []

    for u in left:
        for v in sorted(vecinos[u]):
            if v not in usados_derecha:
                usados_derecha.add(v)
                pairs.append((u, v))
                break

    pairs.sort()
    saturados = {u for u, _ in pairs} | {v for _, v in pairs}
    no_saturados_izq = set(left) - {u for u, _ in pairs}
    no_saturados_der = set(right) - {v for _, v in pairs}

    return MatchingResult(pairs, saturados, no_saturados_izq, no_saturados_der)
