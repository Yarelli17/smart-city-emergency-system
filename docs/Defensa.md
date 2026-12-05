# Guía para ensayar la defensa

El ensayo es individual y sin notas. Esta guía sirve para prepararse; no cuenta
como haber hecho la defensa ni reemplaza que ambos estudien todos los módulos.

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

## Ejercicio manual de asignación
Resolver la matriz [[4,1,3],[2,0,5],[3,2,2]]. La solución de costo 5 usa las
columnas 1, 0 y 2 para las filas 0, 1 y 2. Elegir el mínimo de cada fila repetiría
una columna; el algoritmo evita esa duplicación.

## Antes de la revisión
Cada quien debe ejecutar el proyecto sin ayuda, cambiar un dato y explicar su
efecto. Revisar también los algoritmos que programó la otra persona y reconocer
los casos que todavía no estén integrados. Karol completará aquí ejemplos de
componentes, SCC, árbol y pareo máximo cuando los desarrolle.

La actividad señala defensa el 10 de diciembre, de 7:00 a 10:30. El documento
menciona tanto 30 minutos por integrante como 30 por equipo en apartados
distintos; conviene confirmar esa duración con el profesor.
