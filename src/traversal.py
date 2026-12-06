from collections import deque


def bfs(grafo, inicio):
    """Recorrido por niveles (anchura), usando una cola FIFO.
    Devuelve el orden de visita y la distancia (en numero de aristas) desde el inicio."""
    visitados = {inicio}
    cola = deque([inicio])
    orden = []
    distancias = {inicio: 0}

    while cola:
        actual = cola.popleft()
        orden.append(actual)

        for vecino, peso in grafo.get_neighbors(actual):
            if vecino not in visitados:
                visitados.add(vecino)
                distancias[vecino] = distancias[actual] + 1
                cola.append(vecino)

    return orden, distancias


def dfs(grafo, inicio):
    """Recorrido en profundidad, usando una pila (evita problemas de recursion
    en grafos grandes). Devuelve el orden de visita."""
    visitados = set()
    pila = [inicio]
    orden = []

    while pila:
        actual = pila.pop()

        if actual in visitados:
            continue  # ya lo visitamos, no lo repetimos (evita ciclos infinitos)

        visitados.add(actual)
        orden.append(actual)

        vecinos = [v for v, peso in grafo.get_neighbors(actual)]
        # se agregan en orden inverso para que la pila los saque en orden natural
        for vecino in reversed(vecinos):
            if vecino not in visitados:
                pila.append(vecino)

    return orden


def alcanzables_desde(grafo, inicio):
    """Dado un vertice (por ejemplo, una estacion), devuelve el conjunto
    de vertices que se pueden alcanzar desde ahi."""
    orden, _ = bfs(grafo, inicio)
    return set(orden)