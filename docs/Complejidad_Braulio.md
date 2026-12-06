# Complejidad de los algoritmos de Braulio

V es el número de vértices y E el de aristas. En asignación, I es el número de
incidentes y R el de recursos disponibles. Las cotas corresponden al código,
no solamente a la versión teórica del algoritmo.

## Dijkstra
Tiempo O((V + E) log(V + E)); espacio O(V + E).
Se relajan aristas usando un heap con entradas repetidas y se descartan las obsoletas.
La validación recorre E aristas y los diccionarios de distancias ocupan O(V).
En el grafo simple de la ciudad también se expresa como O((V + E) log V).

## Bellman Ford
Tiempo O(VE); espacio O(V + E).
Se materializa la lista de aristas y se hacen hasta V − 1 rondas de relajación.
Una pasada adicional detecta ciclos negativos alcanzables desde el origen.
El corte al no haber cambios mejora algunos casos, pero no la cota del peor caso.

## Kruskal
Tiempo O(V + E log E); espacio O(V + E).
La ordenación de aristas domina; union find usa compresión de caminos y rango.
La estructura disjunta y el resultado requieren memoria proporcional a los vértices.
Si el grafo no es conexo se devuelve un bosque y su número de componentes.

## Prim
Tiempo O(V + E log(V + E)); espacio O(V + E).
El heap guarda candidatos y descarta los que llegan a un vértice ya incluido.
Se recorren todas las componentes para poder informar una red desconectada.
La cola puede contener varias aristas que lleguen al mismo vértice.

## Grafo bipartito
Tiempo O(V + E); espacio O(V + E).
Se construye una relación simétrica y se colorea cada componente con una cola BFS.
Cada vértice recibe un color y cada conexión se inspecciona un número constante de veces.
La memoria incluye la relación simétrica, los colores y la cola.

## Hall por subconjuntos
Tiempo O(2^I I R + V + E); espacio O(V + E + I + R).
Se enumeran los subconjuntos de incidentes y se forma la unión de sus vecinos.
Un subconjunto con menos recursos vecinos que incidentes prueba que Hall falla.
Esta versión explica el teorema con pocos incidentes; no conviene para ciudades grandes.

## Método húngaro
Tiempo O(I²R) para I ≤ R; espacio O(IR) contando la matriz de entrada.
Cada fila se incorpora mediante potenciales y caminos alternantes sobre columnas.
Los vectores auxiliares ocupan O(I + R); el costo infinito prohíbe una asignación.
Para una matriz cuadrada de orden n, el tiempo es O(n³).

## Pareo perfecto
Tiempo O(n³ + V + E); espacio O(n² + V + E).
Se validan las dos particiones y se exige que tengan el mismo tamaño n.
Se crea una matriz de ceros e infinitos y se resuelve con el método húngaro.
No reemplaza el pareo máximo por caminos incrementables que desarrollará Karol.

## Comparación experimental

Mediciones locales en Windows 11 con Python 3.14.7. Cada valor es la mediana de
cinco ejecuciones; los tiempos pueden variar por carga del equipo y del sistema.

| Algoritmo | 50 vértices | 200 vértices | 800 vértices |
|---|---:|---:|---:|
| Dijkstra | 0.1722 ms | 0.2507 ms | 1.0661 ms |
| Bellman Ford | 0.3428 ms | 0.4340 ms | 1.8201 ms |
| Kruskal | 0.1027 ms | 0.3795 ms | 1.6167 ms |
| Prim | 0.0977 ms | 0.3963 ms | 1.7108 ms |
| Bipartito | 0.1457 ms | 0.2859 ms | 1.1589 ms |

Las redes tienen 96, 396 y 1596 aristas, respectivamente. El orden favorable de
las aristas permite que Bellman Ford corte pronto; la tabla no demuestra su
peor caso. En tamaños tan pequeños influye el costo fijo de cada medición.

Húngaro tomó 0.0866, 0.6240 y 2.5028 ms en matrices de 10, 30 y 60 filas.
Hall tomó 0.0202, 0.2692 y 9.7274 ms con 4, 8 y 12 incidentes en relaciones
completas. El crecimiento de Hall muestra por qué se limita a ejemplos pequeños.

Los resultados originales están en Mediciones.json. Para repetir:

```powershell
.\.venv\Scripts\python.exe -m scripts.benchmark --output docs/Mediciones.json
```
