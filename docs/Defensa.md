# Guía para ensayar la defensa

Para el ensayo, cada integrante debe explicar el sistema sin notas y ejecutar
los ejemplos de esta guía.

## Recorrido de demostración
1. Abrir Iniciar.cmd y explicar qué representan vértices, aristas y pesos.
2. Calcular E1 → Z1 con Dijkstra y sumar 1.8 + 1.3 = 3.1 km.
3. Cerrar E1 → H1 y recalcular E1 → Z1: ahora son 3.3 km.
4. Restaurar el escenario y comparar Kruskal con Prim: costo 50.
5. Ejecutar Asignación y revisar que ningún recurso atienda dos incidentes.
6. Ejecutar Hall y Pareo perfecto. Explicar la diferencia entre cinco incidentes
   cubiertos y siete recursos también saturados.
7. Cargar costos_dirigidos.json: mostrar por qué Dijkstra lo rechaza y
   Bellman-Ford encuentra costo 5 de E1 a H1.
8. En el mismo escenario, ejecutar Componentes: son 4 SCC de un solo vértice
   (es un DAG, sin ciclos). Mostrar que desde E1 se alcanza todo, pero su
   componente fuerte es solo {E1}: los enlaces son de un solo sentido.
9. Volver a ciudad.json y ejecutar Componentes (una sola componente, 15
   vértices) y Árbol (no lo es: sobran calles para ser conexo y acíclico).
10. Ejecutar Pareo máximo: cardinalidad 5, igual cobertura que la asignación
    húngara, pero sin considerar costo. Señalar el ejemplo de camino
    incrementable que muestra el programa (reasigna una pareja existente).

## Ejemplos de Karol

### Componentes conexas y SCC
- Grafo no dirigido A-B, B-C, X-Y (dos sectores): `connected_components` da
  dos componentes, {A,B,C} y {X,Y}, y un vértice aislado queda solo en la suya.
- Grafo dirigido con ciclo A→B→C→A: una sola SCC {A,B,C}.
- Dos SCC {A,B} y {C,D} unidas por un enlace de un solo sentido B→C: siguen
  siendo dos SCC, no se mezclan aunque A pueda "llegar" hasta D.

### Verificación de árbol
- Cadena A-B-C-D: sí es árbol (V=4, E=3, conexo y sin ciclos).
- Contraejemplo de por qué no basta contar aristas: un ciclo A-B-C-A (V=3,
  E=3) más un vértice aislado D da V=4, E=3=V-1 — el mismo conteo que una
  cadena de 4 vértices — pero no es árbol porque no es conexo ni acíclico.
- Un lazo o una arista paralela tampoco son árbol, aunque el conteo "salga".

### Pareo máximo por caminos incrementables
- Con A-X, A-Y, B-X: un pareo maximal ingenuo (sin reasignar) elige A-X
  primero y deja a B sin pareja (cardinalidad 1). El pareo máximo real
  reasigna: A-Y y B-X (cardinalidad 2). El camino incrementable que lo logra
  es B→X→A→Y: alterna una arista libre, una pareja existente, y otra libre.
- En la ciudad: pareo máximo cubre los 5 incidentes y deja AMB2 y AMB3 sin
  usar — mismo resultado de cobertura que el húngaro de Braulio, aunque el
  pareo máximo no sabe nada de distancias.

### Menú de consola
- Mostrar que una opción o un identificador inválido no cierra el programa:
  se vuelve a pedir, o se cancela escribiendo "menu" para regresar.
- Las mismas 11 operaciones de la interfaz gráfica están disponibles aquí,
  reutilizando load_city y analyze_city sin duplicar lógica.

## Preguntas que debemos poder contestar
- ¿Por qué el heap de Dijkstra puede contener un mismo vértice varias veces?
- ¿Por qué Bellman-Ford usa V − 1 rondas y una ronda extra?
- ¿Qué pasa con un ciclo negativo al que no se puede llegar desde el origen?
- ¿Qué hace union find para evitar un ciclo en Kruskal?
- ¿Por qué puede haber varios MST de igual costo?
- ¿Qué significa que el resultado sea un bosque?
- ¿Qué relación hay entre un ciclo impar y la imposibilidad de usar dos colores?
- ¿Qué subconjunto incumple Hall si BRI4 está fuera de servicio?
- ¿En qué se diferencian un pareo maximal, uno máximo y uno perfecto?
- ¿Por qué minimizar costos no significa simplemente elegir el menor de cada fila?
- ¿Cómo se representan una asignación prohibida y un destino inaccesible?
- ¿Por qué las coordenadas del dibujo no se usan como distancia?
- ¿Cuál es la limitación de comprobar Hall por subconjuntos?
- ¿Por qué Kosaraju necesita el grafo reverso y el orden de finalización?
- ¿Por qué un vértice puede "alcanzar" a otro sin estar en su misma SCC?
- ¿Por qué E = V − 1 no basta para decidir si un grafo es árbol?
- ¿Qué hace un camino incrementable y por qué "alterna"?
- ¿En qué se diferencian un pareo maximal y uno máximo? ¿Y máximo de perfecto?
- ¿Por qué el pareo máximo de Karol puede coincidir en cobertura con la
  asignación húngara de Braulio aunque no calculen lo mismo?

## Ejercicio manual de asignación
Resolver la matriz [[4,1,3],[2,0,5],[3,2,2]]. La solución de costo 5 usa las
columnas 1, 0 y 2 para las filas 0, 1 y 2. Elegir el mínimo de cada fila repetiría
una columna; el algoritmo evita esa duplicación.

## Antes de la revisión
Cada quien debe ejecutar el proyecto sin ayuda, cambiar un dato y explicar su
efecto. Revisar también los algoritmos que programó la otra persona: todos los
módulos (de ambos integrantes) ya están integrados y probados en `desarrollo-yarelli`.

La actividad señala defensa el 10 de diciembre, de 7:00 a 10:30. El documento
menciona tanto 30 minutos por integrante como 30 por equipo en apartados
distintos; conviene confirmar esa duración con el profesor.
