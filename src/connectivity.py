from collections import deque


def _componente_bfs(grafo, inicio, visitados):
    """BFS que respeta un conjunto de visitados compartido entre llamadas,
    para poder reutilizarlo tanto en componentes conexas como en SCC."""
    if inicio in visitados:
        return set()

    visitados.add(inicio)
    cola = deque([inicio])
    componente = {inicio}

    while cola:
        actual = cola.popleft()
        for vecino, _ in grafo.get_neighbors(actual):
            if vecino not in visitados:
                visitados.add(vecino)
                componente.add(vecino)
                cola.append(vecino)

    return componente


def connected_components(grafo):
    """Componentes conexas de un grafo NO dirigido.
    Incluye vertices aislados como componentes de tamano 1.

    Complejidad: O(V + E), igual que un BFS/DFS: cada vertice y cada
    arista se visitan una sola vez en total, sin importar cuantas
    componentes haya. Espacio O(V) para el conjunto de visitados."""
    if grafo.dirigido:
        raise ValueError(
            "connected_components solo aplica a grafos no dirigidos; "
            "usa strongly_connected_components para grafos dirigidos."
        )

    visitados = set()
    componentes = []

    for vertice in grafo.vertices:
        if vertice not in visitados:
            componentes.append(_componente_bfs(grafo, vertice, visitados))

    return componentes


def _orden_por_finalizacion(grafo):
    """DFS iterativo (con pila explicita) que devuelve los vertices en
    orden de finalizacion, necesario para el primer paso de Kosaraju."""
    visitados = set()
    orden_finalizacion = []

    for inicio in grafo.vertices:
        if inicio in visitados:
            continue

        visitados.add(inicio)
        pila = [(inicio, iter(v for v, _ in grafo.get_neighbors(inicio)))]

        while pila:
            actual, vecinos = pila[-1]
            siguiente = next((v for v in vecinos if v not in visitados), None)

            if siguiente is None:
                orden_finalizacion.append(actual)
                pila.pop()
            else:
                visitados.add(siguiente)
                pila.append((siguiente, iter(v for v, _ in grafo.get_neighbors(siguiente))))

    return orden_finalizacion


def _grafo_reverso(grafo):
    """Copia el grafo dirigido con cada arista invertida (para Kosaraju)."""
    from src.graph import Graph

    reverso = Graph(dirigido=True, ponderado=grafo.ponderado)
    for id_vertice, datos in grafo.vertices.items():
        reverso.add_vertex(id_vertice, nombre=datos["nombre"], tipo=datos["tipo"])

    for origen, vecinos in grafo.adyacencia.items():
        for destino, peso in vecinos:
            reverso.add_edge(destino, origen, peso)

    return reverso


def strongly_connected_components(grafo):
    """Componentes fuertemente conexas (SCC) de un grafo dirigido, con
    el algoritmo de Kosaraju: orden de finalizacion con un DFS, luego
    BFS/DFS sobre el grafo reverso en ese orden descendente.

    Complejidad: O(V + E). Se recorre el grafo dos veces (una vez para
    el orden de finalizacion y otra sobre el reverso) y construir el
    reverso tambien toma O(V + E). Espacio O(V + E) por la copia reversa."""
    if not grafo.dirigido:
        raise ValueError(
            "strongly_connected_components solo aplica a grafos dirigidos; "
            "usa connected_components para grafos no dirigidos."
        )

    orden_finalizacion = _orden_por_finalizacion(grafo)
    reverso = _grafo_reverso(grafo)

    visitados = set()
    sccs = []

    for vertice in reversed(orden_finalizacion):
        if vertice not in visitados:
            sccs.append(_componente_bfs(reverso, vertice, visitados))

    return sccs


def scc_de(grafo, vertice, sccs=None):
    """Devuelve la SCC a la que pertenece un vertice de un grafo dirigido."""
    if sccs is None:
        sccs = strongly_connected_components(grafo)

    for componente in sccs:
        if vertice in componente:
            return componente

    raise ValueError(f"El vertice '{vertice}' no esta en ninguna SCC calculada.")


def alcanzabilidad_fuerte_desde(grafo, estacion):
    """Compara, para una estacion de un grafo dirigido, lo que alcanza
    siguiendo las calles (puede incluir enlaces de un solo sentido sin
    vuelta) contra su componente fuertemente conexa (alcanzabilidad
    mutua: ida y vuelta). La diferencia son los vertices a los que la
    estacion puede llegar pero no puede regresar directamente."""
    from src.traversal import alcanzables_desde

    alcanzables = alcanzables_desde(grafo, estacion)
    componente_fuerte = scc_de(grafo, estacion)

    return {
        "alcanzables": alcanzables,
        "componente_fuerte": componente_fuerte,
        "solo_un_sentido": alcanzables - componente_fuerte,
    }
