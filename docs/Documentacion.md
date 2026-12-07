# Sistema Inteligente de Movilidad y Atención de Emergencias Urbanas

**Integrantes:** Braulio Alcantara Romo y Karol Yarelli Bernal Esquivel
**Materia:** Estructuras Computacionales Avanzadas
**Semestre:** tercero
**Fecha de entrega:** 6 de diciembre de 2026
**Avance documentado:** partes de Braulio y Karol integradas en desarrollo-yarelli

## Problema y objetivos

Una ciudad necesita saber qué recursos pueden llegar a una emergencia, qué ruta
conviene y cómo distribuir brigadas sin enviar el mismo recurso a dos incidentes.
También necesita comparar conexiones para comunicar sus instalaciones.

El objetivo es relacionar los algoritmos de grafos con estas decisiones. Los
objetivos específicos son calcular rutas mínimas, proponer una red de
infraestructura, comprobar la compatibilidad entre recursos e incidentes y
minimizar el costo de una asignación que cubra los incidentes.

## Organización y responsabilidades

La planeación original está en Planeacion.md. Karol integró la clase Graph, las
representaciones, BFS/DFS, los datos iniciales, componentes conexas y SCC,
verificación de árbol, pareo máximo por caminos incrementables y el menú de
consola. Braulio desarrolló Dijkstra, Bellman-Ford, Kruskal, Prim, bipartito,
Hall, pareo perfecto, húngaro y la interfaz gráfica. Ambas partes se integraron
en `desarrollo-yarelli`: Karol ligó sus módulos al flujo de `analyze_city` y
agregó tres opciones a la interfaz (Componentes, Árbol, Pareo máximo).

El estado detallado del reparto se encuentra en Pendientes_Karol.docx. Falta la
revisión conjunta, el ensayo de defensa y la fusión final a `main`.

## Modelado y elección de estructuras

Cada ubicación es un vértice y cada calle una arista ponderada. La ciudad base
es no dirigida: las calles se recorren en ambos sentidos. Sus pesos representan
kilómetros. Para descuentos de costos se usa un escenario dirigido independiente,
sin interpretar esos valores negativos como distancias físicas.

La lista de adyacencia permite consultar los vecinos sin recorrer toda una
matriz; ocupa O(V + E) y es apropiada para una red vial dispersa.
La matriz de adyacencia facilita consultar una pareja de ubicaciones, con
O(V²) de memoria. En la versión original el cero también representa ausencia de
arista; por eso las rutas usan la lista y conservan las aristas de peso cero.
La matriz de incidencia relaciona vértices con calles y ocupa O(VE).
Karol conserva la revisión de estas representaciones para casos especiales.

La infraestructura usa un grafo distinto con las seis instalaciones y nueve
enlaces candidatos. Conectar todos sus vértices es un problema de MST.

Para asignación se construye un grafo bipartito: incidentes de un lado y recursos
disponibles del otro. Solo existe una arista cuando el servicio es compatible,
hay ruta desde la base y se respeta la distancia máxima, si se especifica.
El peso de esa relación es la distancia mínima de traslado.

## Datos y origen

ciudad.json tiene 15 ubicaciones, 29 calles, tres estaciones, tres hospitales,
cinco incidentes y siete recursos. Es una ciudad simulada sobre una distribución
esquemática; no se obtuvo de un mapa real. Se conservan los datos base de Karol.
Las coordenadas agregadas solo sirven para dibujar. Datos.md describe las unidades,
las restricciones y el escenario de costos dirigidos.

Cada recurso cubre un incidente por turno. La versión actual admite capacidad
cero o uno; una capacidad mayor se representa con unidades separadas.
No se calculan tiempos de llegada porque no se modelan velocidades.

## Algoritmos de Braulio

### Dijkstra
Entrada: Graph y vértice de origen. Salida: distancias y predecesores, con path_to
para reconstruir una ruta. Se inicia el origen en cero, se extrae el candidato
de menor costo de un heap y se relajan sus vecinos. Una entrada obsoleta del
heap se descarta. Los vértices inaccesibles conservan infinito y su ruta es vacía.
Se rechazan todos los pesos negativos porque invalidan la estrategia voraz.

### Bellman Ford
Usa la misma salida que Dijkstra. Relaja todas las aristas hasta V − 1 veces y
se detiene antes si no cambian las distancias. Una pasada adicional detecta un
ciclo negativo alcanzable y produce NegativeCycleError. Un ciclo en una
componente inaccesible no afecta las rutas desde el origen elegido.
Se utiliza para costos con descuentos, no para kilómetros negativos.

### Kruskal y Prim
Ambos reciben un grafo no dirigido y devuelven aristas, costo total y número de
componentes. Kruskal ordena las conexiones por costo y acepta una arista si
union find indica que no forma ciclo. Prim amplía la red desde un vértice
tomando la conexión más barata hacia uno todavía no visitado.
Si el grafo está desconectado, se devuelve un bosque y su número de componentes.
Las aristas negativas sí son válidas para este problema.

### Grafo bipartito
two_color recorre todas las componentes con BFS y asigna colores opuestos a
los extremos de cada arista. Una arista entre vértices del mismo color es un
conflicto, incluidos los lazos. En un grafo dirigido se ignora la orientación
para comprobar la partición.
El dibujo de recursos muestra la relación de compatibilidad, no calles.

### Hall
Para cada subconjunto S de incidentes, hall_condition calcula sus recursos
vecinos N(S). Si hay menos vecinos que incidentes, devuelve ese subconjunto
como testigo de falta de cobertura. Si no falla ningún subconjunto, existe una
asignación que satura el lado de los incidentes.
Es una implementación explícita del teorema para pocos incidentes y tiene
crecimiento exponencial.

### Pareo perfecto y método húngaro
perfect_matching exige dos particiones del mismo tamaño y una asignación que
cubra todos los vértices. Con cinco incidentes y siete recursos no hay pareo
perfecto de ambos lados, aunque sí sea posible atender los cinco incidentes.

hungarian recibe una matriz rectangular de costos. Los incidentes son filas
y los recursos columnas; infinito prohíbe una asignación. Se incorporan filas
ajustando potenciales y reconstruyendo un camino alternante de columnas.
Devuelve pares fila columna y costo total. Si no puede cubrir todas las filas,
devuelve feasible=false.
Una asignación de costo mínimo no es lo mismo que un pareo máximo o maximal.

## Algoritmos de Karol

### Componentes conexas y SCC
connected_components recorre con BFS cada vértice no visitado del grafo no
dirigido; cada componente incluye los vértices aislados. Para grafos dirigidos,
strongly_connected_components usa Kosaraju: un DFS calcula el orden de
finalización y luego se recorre el grafo reverso en ese orden.
alcanzabilidad_fuerte_desde compara lo alcanzable desde una estación (puede
incluir enlaces de un solo sentido) contra su componente fuertemente conexa.

### Verificación de árbol
is_tree exige un grafo no dirigido simple: primero descarta lazos y aristas
paralelas, luego revisa E = V − 1 como atajo y por último confirma con un BFS
(controlando el vértice padre) que es conexo y acíclico. Contar aristas solo no
basta: un ciclo más un vértice aislado puede dar el mismo conteo que un árbol
real sin serlo. Un grafo vacío se define como no árbol; un grafo dirigido no se
evalúa aquí porque una arborescencia tiene otra definición.

### Pareo máximo por caminos incrementables
maximum_matching implementa Kuhn: por cada vértice izquierdo busca con DFS un
camino alternante que termine en un vértice derecho libre, reasignando parejas
en el camino si hace falta. greedy_maximal_matching empareja sin reasignar, para
mostrar que un pareo maximal puede quedar por debajo del máximo real. Con los
datos de la ciudad, el pareo máximo cubre los cinco incidentes y deja AMB2 y
AMB3 sin usar — coincide con la cobertura de la asignación húngara de Braulio,
aunque la cardinalidad máxima no considera el costo de las rutas.

### Menú de consola
cli.py reutiliza load_city, analyze_city y los algoritmos existentes (de ambos)
sin duplicar lógica. Las opciones y los identificadores de vértice se validan en
un ciclo: una entrada inválida no cierra el programa, vuelve a pedirse o se
cancela escribiendo "menu" para regresar al menú principal.

## Flujo y demostración

1. load_city carga el JSON y construye Graph.
2. El BFS existente muestra qué ubicaciones se alcanzan desde la primera estación.
3. Dijkstra obtiene distancias desde cada recurso hacia los incidentes.
4. Kruskal y Prim comparan la red de infraestructura.
5. Se construye la relación de servicios y se verifican bipartito y Hall.
6. El húngaro asigna recursos distintos con la menor suma de kilómetros.
7. Componentes/SCC, verificación de árbol y pareo máximo se calculan sobre el
   mismo escenario y se agregan al reporte de analyze_city.
8. La interfaz dibuja las rutas elegidas y explica cuándo no existe solución.

src.main imprime el flujo completo en JSON. src.cli ofrece el mismo flujo como
menú interactivo de consola, sin abrir ventana.

## Pruebas y resultados

La batería actual tiene 129 pruebas aprobadas: 86 de la base y el trabajo de
Braulio, más 43 de los módulos de Karol (connectivity, tree, matching, cli) y
su integración en city.py y gui.py. Se prueban casos sencillos, de ciudad,
límites y sin solución. Los detalles ejecutables están en tests/.

| Caso | Resultado esperado y verificado |
|---|---|
| Dijkstra E1 a Z1 | E1 → H1 → Z1, distancia 3.1 km |
| Cierre de E1 a H1 | La nueva ruta E1 a Z1 mide 3.3 km |
| Bellman Ford con descuento | E1 → C1 → Z1 → H1, costo 5 |
| Ciclo negativo alcanzable | Se informa que no existe un costo mínimo |
| Kruskal y Prim | Cinco enlaces, costo total 50 |
| Asignación de la ciudad | Cinco incidentes cubiertos, total 14.5 km |
| BRI4 fuera de servicio | Hall falla para Z5 y no se promete cobertura total |
| Siete recursos y cinco incidentes | Hay cobertura, pero no pareo perfecto de ambos lados |
| Componentes conexas de la ciudad | Una sola componente con los 15 vértices |
| SCC con costos_dirigidos.json | Cuatro componentes de un solo vértice (es un DAG) |
| Verificación de árbol de la ciudad | No es árbol (15 vértices, 29 calles) |
| Pareo máximo de la ciudad | Cardinalidad 5, AMB2 y AMB3 sin usar (igual cobertura que húngaro) |

La asignación calculada es AMB2 a Z1 con 2.9 km, BRI1 a Z2 con 2.7 km, BRI2 a
Z3 con 1.5 km, BRI3 a Z4 con 2.6 km y BRI4 a Z5 con 4.8 km.

Además se contrastan Dijkstra y Bellman-Ford contra Floyd en grafos pequeños,
Kruskal y Prim contra enumeración de árboles y el húngaro contra permutaciones.
Hall se verifica en las 512 relaciones posibles de tres incidentes y tres
recursos. Estas comparaciones se usan como referencia en las pruebas.

Las pruebas de la interfaz ejecutan los once algoritmos del selector (incluidos
Componentes, Árbol y Pareo máximo), el cambio de calle y los casos de error.
También se revisó el trazado de rutas en la ventana.

## Complejidad y mediciones

Complejidad_Braulio.md y Complejidad_Yarelli.md contienen las cotas temporal y
espacial de cada algoritmo, con explicaciones de hasta seis renglones. Mediciones.json
guarda tiempos locales con distintos tamaños y scripts/benchmark.py permite
repetirlos. Se distinguen las mediciones del peor caso teórico; Hall no se
propone para una ciudad grande.

## Interpretación y propuestas

Cerrar una conexión puede aumentar la distancia de respuesta aunque el destino
siga siendo alcanzable. El tipo de servicio importa tanto como la distancia:
una brigada cercana no sustituye otra especialidad. Hall ayuda a explicar por
qué varios incidentes compiten por muy pocos recursos compatibles.

La mejora inmediata del escenario es contar con un segundo recurso de inundación:
BRI4 es un punto de dependencia para Z5. Para una aplicación real habría que
incorporar tránsito, velocidades, turnos, prioridades y calles de un sentido.
También convendría reemplazar la enumeración de Hall por un enfoque de pareo
para atender muchas zonas.

Que el pareo máximo (Karol) y la asignación húngara (Braulio) coincidan en
cubrir los mismos cinco incidentes, con los mismos dos recursos sobrantes,
confirma que la restricción real en este escenario es la compatibilidad de
servicio y no el costo: minimizar distancia no sacrifica cobertura aquí, pero
no sería necesariamente así en una ciudad con más incidentes que recursos.

## Conclusiones del avance

Los algoritmos ya se relacionan dentro de un mismo escenario y producen rutas,
una propuesta de red, un análisis de conectividad/árbol y una asignación con
restricciones. Los ejemplos muestran por qué la conectividad no garantiza
cobertura de servicios y por qué un pareo perfecto no equivale a cubrir solo
los incidentes. Los módulos de ambos integrantes ya están probados e integrados
en `desarrollo-yarelli`; el cierre del sistema requiere la revisión conjunta,
el ensayo de defensa y la fusión final a `main`.

## Fuentes del proyecto

- Proyecto_17nov26.docx, actividad y rúbrica proporcionadas por el profesor.
- Resumen_Braulio.docx, reparto de tareas proporcionado por el equipo.
- docs/Planeacion.md y código inicial de develop, autoría registrada en Git.
- data/ciudad.json y data/costos_dirigidos.json, escenarios simulados del equipo.

No se usaron datos geográficos externos ni bibliotecas que resolvieran los
algoritmos.

## Bibliografía

- Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction
  to Algorithms* (3.ª ed.). MIT Press. — Capítulos de BFS/DFS, componentes
  conexas, Dijkstra, Bellman-Ford, árboles de expansión mínima y flujo máximo.
- Kleinberg, J., & Tardos, É. (2006). *Algorithm Design*. Addison-Wesley. —
  Capítulo 7 (pareos y teorema de Hall) y capítulo 7.13 (algoritmo húngaro).
- Kosaraju, S. R. (1978). *Strong-connectivity algorithm* (no publicado
  formalmente; referenciado en Cormen et al., sección sobre SCC).
- Kuhn, H. W. (1955). The Hungarian method for the assignment problem.
  *Naval Research Logistics Quarterly*, 2(1-2), 83-97.
- West, D. B. (2001). *Introduction to Graph Theory* (2.ª ed.). Prentice Hall.
  — Grafos bipartitos, pareos y teorema de Hall.
- Material y notas de clase de Estructuras de Datos, 2026, sobre
  representación de grafos y recorridos.
