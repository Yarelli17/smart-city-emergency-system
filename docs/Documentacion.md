# Sistema Inteligente de Movilidad y Atención de Emergencias Urbanas

**Integrantes:** Braulio Alcantara Romo y Karol Yarelli Bernal Esquivel  
**Materia:** Estructuras Computacionales Avanzadas  
**Semestre:** tercero  
**Fecha de entrega:** 6 de diciembre de 2026  
**Avance documentado:** parte de Braulio sobre desarrollo-braulio

## Problema y objetivos

Una ciudad necesita saber qué recursos pueden llegar a una emergencia, qué ruta
conviene y cómo distribuir brigadas sin enviar el mismo recurso a dos incidentes.
También necesita comparar conexiones para comunicar sus instalaciones.

El objetivo es relacionar los algoritmos de grafos con estas decisiones. Los
objetivos específicos son calcular rutas mínimas, proponer una red de
infraestructura, comprobar la compatibilidad entre recursos e incidentes y
minimizar el costo de una asignación que cubra los incidentes.

## Organización y responsabilidades

La planeación original está en Planeacion.md. Karol ya había integrado la clase
Graph, las representaciones, BFS/DFS y los datos iniciales. Se conserva ese
trabajo. Braulio desarrolla Dijkstra, Bellman-Ford, Kruskal, Prim, bipartito,
Hall, pareo perfecto, húngaro, la interfaz y su parte del flujo integral.

En esta rama no están implementadas las tareas pendientes de Karol: componentes
conexas y SCC, verificación de árbol, pareo máximo por caminos incrementables y
menú de consola. El estado completo se encuentra en Pendientes_Karol.docx.
El documento final del equipo deberá incorporar sus resultados después de la
integración. La revisión, la defensa y la publicación de la versión final siguen
siendo actividades compartidas o de cierre; no se dan por realizadas aquí.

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
No se está resolviendo un árbol de Steiner ni usando kilómetros como dinero.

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
cero o uno; una capacidad mayor debe representarse con unidades separadas y no
se acepta silenciosamente como si fuera un solo cupo.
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
Si no existe un árbol que conecte todo, se informa un bosque; no se oculta la
falta de conexión. Las aristas negativas sí son válidas para este problema.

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
crecimiento exponencial. No sustituye la implementación de pareo máximo de Karol.

### Pareo perfecto y método húngaro
perfect_matching exige dos particiones del mismo tamaño y una asignación que
cubra todos los vértices. Con cinco incidentes y siete recursos no hay pareo
perfecto de ambos lados, aunque sí sea posible atender los cinco incidentes.

hungarian recibe una matriz rectangular de costos. Los incidentes son filas
y los recursos columnas; infinito prohíbe una asignación. Se incorporan filas
ajustando potenciales y reconstruyendo un camino alternante de columnas.
Devuelve pares fila columna y costo total. Si no puede cubrir todas las filas,
devuelve feasible=false, sin presentar una asignación parcial como completa.
Una asignación de costo mínimo no es lo mismo que un pareo máximo o maximal.

## Flujo y demostración

1. load_city carga el JSON y construye Graph.
2. El BFS existente muestra qué ubicaciones se alcanzan desde la primera estación.
3. Dijkstra obtiene distancias desde cada recurso hacia los incidentes.
4. Kruskal y Prim comparan la red de infraestructura.
5. Se construye la relación de servicios y se verifican bipartito y Hall.
6. El húngaro asigna recursos distintos con la menor suma de kilómetros.
7. La interfaz dibuja las rutas elegidas y explica cuándo no existe solución.

La entrada src.main imprime el flujo en JSON. No es el menú interactivo T13;
ese módulo queda para Karol. Los análisis de componentes y árbol se incorporarán
cuando estén sus funciones. No se presentan resultados inventados para ellos.

## Pruebas y resultados

La batería actual tiene 86 pruebas aprobadas. Incluye los casos originales de
Karol y los casos nuevos del trabajo de Braulio. Se prueban casos sencillos,
de ciudad, límites y sin solución. Los detalles ejecutables están en tests/.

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

La asignación calculada es AMB2 a Z1 con 2.9 km, BRI1 a Z2 con 2.7 km, BRI2 a
Z3 con 1.5 km, BRI3 a Z4 con 2.6 km y BRI4 a Z5 con 4.8 km.

Además se contrastan Dijkstra y Bellman-Ford contra Floyd en grafos pequeños,
Kruskal y Prim contra enumeración de árboles y el húngaro contra permutaciones.
Hall se verifica en las 512 relaciones posibles de tres incidentes y tres
recursos. Son oráculos de prueba; Floyd no se presenta como módulo del proyecto.

Las pruebas de Tk ejecutan los callbacks de los ocho algoritmos, el cambio de
calle y errores legibles. La interfaz también se abrió y se observó el trazado
de una ruta. Estas verificaciones no reemplazan la demostración de todo el
equipo después de integrar las tareas pendientes.

## Complejidad y mediciones

Complejidad_Braulio.md contiene las cotas temporal y espacial, con explicaciones
de hasta seis renglones por algoritmo. Mediciones.json guarda tiempos locales
con distintos tamaños y scripts/benchmark.py permite repetirlos. Se distinguen
las mediciones del peor caso teórico; Hall no se propone para una ciudad grande.

## Interpretación y propuestas

Cerrar una conexión puede aumentar la distancia de respuesta aunque el destino
siga siendo alcanzable. El tipo de servicio importa tanto como la distancia:
una brigada cercana no sustituye otra especialidad. Hall ayuda a explicar por
qué varios incidentes compiten por muy pocos recursos compatibles.

La mejora inmediata del escenario es contar con un segundo recurso de inundación:
BRI4 es un punto de dependencia para Z5. Para una aplicación real habría que
incorporar tránsito, velocidades, turnos, prioridades y calles de un sentido.
También convendría reemplazar la enumeración de Hall por un enfoque de pareo
para atender muchas zonas. Estas mejoras no se presentan como implementadas.

## Conclusiones del avance

Los algoritmos ya se relacionan dentro de un mismo escenario y producen rutas,
una propuesta de red y una asignación con restricciones. Los ejemplos muestran
por qué la conectividad no garantiza cobertura de servicios y por qué un pareo
perfecto no equivale a cubrir solo los incidentes. El cierre del sistema requiere
integrar y probar los módulos de Karol y preparar juntos la defensa.

## Fuentes del proyecto

- Proyecto_17nov26.docx, actividad y rúbrica proporcionadas por el profesor.
- Resumen_Braulio.docx, reparto de tareas proporcionado por el equipo.
- docs/Planeacion.md y código inicial de develop, autoría registrada en Git.
- data/ciudad.json y data/costos_dirigidos.json, escenarios simulados del equipo.

No se usaron datos geográficos externos ni bibliotecas que resolvieran los
algoritmos. La bibliografía académica del curso deberá completarse con las
fuentes que ambos utilicen para preparar la defensa.
