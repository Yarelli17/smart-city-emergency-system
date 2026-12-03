def _index_vertices(grafo):
    """Crea un mapeo fijo: id del vertice -> indice de fila/columna.
    Las tres representaciones usan este mismo mapeo para ser consistentes."""
    ids_ordenados = sorted(grafo.vertices.keys())
    return {id_v: i for i, id_v in enumerate(ids_ordenados)}


def get_edge_list(grafo):
    """Devuelve la lista de aristas (origen, destino, peso).
    Si el grafo es no dirigido, cada arista aparece una sola vez
    (aunque internamente este guardada en ambos sentidos)."""
    aristas = []
    vistas = set()

    for origen, vecinos in grafo.adyacencia.items():
        for destino, peso in vecinos:
            if grafo.dirigido:
                aristas.append((origen, destino, peso))
            else:
                # frozenset no distingue orden: {A, B} es igual a {B, A}
                clave = frozenset((origen, destino))
                if clave not in vistas:
                    vistas.add(clave)
                    aristas.append((origen, destino, peso))

    return aristas


def build_adjacency_matrix(grafo):
    """Construye la matriz de adyacencia (V x V).
    matriz[i][j] = peso de la arista entre el vertice i y el vertice j (0 si no hay)."""
    indices = _index_vertices(grafo)
    n = len(indices)
    matriz = [[0] * n for _ in range(n)]

    for origen, vecinos in grafo.adyacencia.items():
        i = indices[origen]
        for destino, peso in vecinos:
            j = indices[destino]
            matriz[i][j] = peso if grafo.ponderado else 1

    return matriz, indices


def print_adjacency_matrix(grafo):
    """Imprime la matriz de adyacencia con encabezados de fila y columna."""
    matriz, indices = build_adjacency_matrix(grafo)
    ids_ordenados = sorted(indices, key=lambda k: indices[k])

    print("      " + " ".join(f"{v:>5}" for v in ids_ordenados))
    for v in ids_ordenados:
        fila = matriz[indices[v]]
        print(f"{v:>5} " + " ".join(f"{x:>5}" for x in fila))


def print_adjacency_list(grafo):
    """Imprime la lista de adyacencia de forma legible."""
    for v in sorted(grafo.adyacencia.keys()):
        vecinos = grafo.adyacencia[v]
        texto = ", ".join(f"{dest}(peso={peso})" for dest, peso in vecinos)
        print(f"{v}: {texto if texto else '(sin vecinos)'}")


def build_incidence_matrix(grafo):
    """Construye la matriz de incidencia (V x E).
    No dirigido: 1 en los dos vertices que toca la arista.
    Dirigido: 1 en el vertice de salida, -1 en el de llegada."""
    indices = _index_vertices(grafo)
    aristas = get_edge_list(grafo)
    n = len(indices)
    m = len(aristas)

    matriz = [[0] * m for _ in range(n)]

    for col, (origen, destino, peso) in enumerate(aristas):
        fila_origen = indices[origen]
        fila_destino = indices[destino]

        if grafo.dirigido:
            matriz[fila_origen][col] = 1
            matriz[fila_destino][col] = -1
        else:
            matriz[fila_origen][col] = 1
            matriz[fila_destino][col] = 1

    return matriz, indices, aristas


def print_incidence_matrix(grafo):
    """Imprime la matriz de incidencia con nombres de columnas tipo 'A-B'."""
    matriz, indices, aristas = build_incidence_matrix(grafo)
    ids_ordenados = sorted(indices, key=lambda k: indices[k])

    nombres_columnas = [f"{o}-{d}" for (o, d, _) in aristas]
    print("      " + " ".join(f"{c:>7}" for c in nombres_columnas))

    for v in ids_ordenados:
        fila = matriz[indices[v]]
        print(f"{v:>5} " + " ".join(f"{x:>7}" for x in fila))