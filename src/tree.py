from collections import deque


def _tiene_lazo_o_arista_paralela(grafo):
    """Detecta lazos (arista de un vertice a si mismo) y aristas paralelas
    (mas de una arista entre el mismo par de vertices), que rompen la
    nocion de grafo simple que usa esta verificacion."""
    for vertice, vecinos in grafo.adyacencia.items():
        destinos = [v for v, _ in vecinos]
        if vertice in destinos:
            return True  # lazo
        if len(destinos) != len(set(destinos)):
            return True  # arista paralela

    return False


def _es_conexo_y_aciclico(grafo):
    """BFS desde un vertice cualquiera, recordando por que vertice se
    llego (el 'padre') para no confundir la calle de regreso con un
    ciclo real. Si se llega a un vertice ya visitado que no es el
    padre, hay un ciclo. Al final, es conexo si se visito todo."""
    inicio = next(iter(grafo.vertices))
    visitados = {inicio}
    cola = deque([(inicio, None)])

    while cola:
        actual, padre = cola.popleft()
        for vecino, _ in grafo.get_neighbors(actual):
            if vecino == padre:
                continue  # la misma calle por la que llegamos, no es un ciclo
            if vecino in visitados:
                return False  # ciclo: otro camino ya habia llegado aqui
            visitados.add(vecino)
            cola.append((vecino, actual))

    return len(visitados) == len(grafo.vertices)


def is_tree(grafo):
    """Verifica si un grafo NO dirigido simple es un arbol: conexo, sin
    ciclos y con exactamente V - 1 aristas.

    Decisiones de diseno:
    - Grafo dirigido: no se evalua aqui; un arbol dirigido (arborescencia)
      tiene una definicion distinta (con raiz y direccion), asi que se
      lanza un error en vez de adivinar cual se quiere.
    - Grafo vacio (sin vertices): se considera que NO es un arbol, porque
      no hay ningun vertice que pueda ser raiz.
    - Lazos y aristas paralelas: rompen la nocion de grafo simple; si
      aparecen, el grafo NO es un arbol, sin importar el conteo de aristas.

    Complejidad: O(V + E). Una pasada para detectar lazos/paralelas y
    otra (BFS) para conexion y ciclos; ambas visitan cada vertice y
    cada arista una sola vez. Espacio O(V) para el conjunto de visitados."""
    if grafo.dirigido:
        raise ValueError(
            "is_tree solo aplica a grafos no dirigidos simples; "
            "un arbol dirigido (arborescencia) tiene otra definicion."
        )

    if grafo.num_vertices() == 0:
        return False

    if _tiene_lazo_o_arista_paralela(grafo):
        return False

    # E = V - 1 es necesario pero no suficiente: un grafo desconectado con
    # un ciclo en una parte y menos aristas en otra puede dar la misma
    # cuenta. Por eso igual se hace la verificacion real de conexion/ciclos.
    if grafo.num_edges() != grafo.num_vertices() - 1:
        return False

    return _es_conexo_y_aciclico(grafo)
