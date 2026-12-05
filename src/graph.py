import json


class Graph:
    """Representa la ciudad como un grafo: vertices = ubicaciones, aristas = calles."""

    def __init__(self, dirigido=False, ponderado=True):
        # Si es dirigido, las calles tienen un solo sentido.
        # Si es ponderado, cada calle tiene un peso (distancia o tiempo).
        self.dirigido = dirigido
        self.ponderado = ponderado

        # Aqui guardamos la info de cada vertice: su nombre y su tipo.
        # Ejemplo: vertices["H1"] = {"nombre": "Hospital Central", "tipo": "hospital"}
        self.vertices = {}

        # Lista de adyacencia: para cada vertice, guardamos sus vecinos y el peso.
        # Ejemplo: adyacencia["H1"] = [("E1", 5), ("Z2", 3)]
        self.adyacencia = {}

    def add_vertex(self, id_vertice, nombre=None, tipo=None):
        """Agrega un vertice nuevo si todavia no existe."""
        if id_vertice in self.vertices:
            return  # ya existe, no hacemos nada

        self.vertices[id_vertice] = {"nombre": nombre, "tipo": tipo}
        self.adyacencia[id_vertice] = []  # empieza sin vecinos

    def add_edge(self, origen, destino, peso=1):
        """Agrega una calle (arista) entre dos vertices que ya deben existir."""
        if origen not in self.vertices or destino not in self.vertices:
            raise ValueError(
                f"No se puede agregar la arista: '{origen}' o '{destino}' no existen.")
        # Si no es ponderado, usamos peso 1 para todas las aristas.
        peso_final = peso if self.ponderado else 1

        self.adyacencia[origen].append((destino, peso_final))

        # Si el grafo es no dirigido, la calle tambien se puede recorrer al reves.
        if not self.dirigido:
            self.adyacencia[destino].append((origen, peso_final))

    def remove_edge(self, origen, destino):
        """Quita la calle entre origen y destino (y su reflejo si es no dirigido)."""
        self.adyacencia[origen] = [
            (v, p) for (v, p) in self.adyacencia[origen] if v != destino
        ]

        if not self.dirigido:
            self.adyacencia[destino] = [
                (v, p) for (v, p) in self.adyacencia[destino] if v != origen
            ]

    def update_edge(self, origen, destino, nuevo_peso):
        """Cambia el peso de una arista que ya existe (quita y vuelve a poner)."""
        self.remove_edge(origen, destino)
        self.add_edge(origen, destino, nuevo_peso)

    def get_neighbors(self, id_vertice):
        """Devuelve la lista de vecinos (vertice, peso) de un vertice."""
        if id_vertice not in self.adyacencia:
            raise ValueError(f"El vertice '{id_vertice}' no existe.")
        return self.adyacencia[id_vertice]
    def num_vertices(self):
        """Cuenta cuantos vertices tiene el grafo."""
        return len(self.vertices)

    def num_edges(self):
        """Cuenta cuantas aristas tiene el grafo."""
        total = sum(len(vecinos) for vecinos in self.adyacencia.values())
        # Si es no dirigido, cada arista se guardo dos veces (ida y vuelta).
        return total if self.dirigido else total // 2

    @classmethod
    def from_json(cls, ruta_archivo):
        """Construye un Graph completo leyendo un archivo JSON como data/ciudad.json."""
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        # Sin banderas explícitas se conserva el modelo original de la ciudad.
        grafo = cls(dirigido=datos.get("dirigido", False), ponderado=datos.get("ponderado", True))

        for v in datos["vertices"]:
            grafo.add_vertex(v["id"], nombre=v.get("nombre"), tipo=v.get("tipo"))

        for a in datos["aristas"]:
            grafo.add_edge(a["origen"], a["destino"], a.get("peso", 1))

        return grafo
