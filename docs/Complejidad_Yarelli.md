# Complejidad de los algoritmos de Karol

V es el número de vértices y E el de aristas. Las cotas corresponden al
código, no solamente a la versión teórica del algoritmo.

## Componentes conexas
Tiempo O(V + E); espacio O(V).
Se recorre cada vértice no visitado con un BFS que comparte el conjunto de
visitados entre llamadas. Cada vértice y cada arista se procesan una sola
vez en total, sin importar cuántas componentes existan.

## Componentes fuertemente conexas (Kosaraju)
Tiempo O(V + E); espacio O(V + E).
Un DFS iterativo calcula el orden de finalización; luego se recorre el
grafo reverso en ese orden descendente. Construir el reverso también
cuesta O(V + E), igual que cada recorrido.

## Verificación de árbol
Tiempo O(V + E); espacio O(V).
Una pasada detecta lazos y aristas paralelas; otra (BFS con control de
"padre") verifica conexión y ausencia de ciclos. E = V − 1 se revisa como
atajo, pero nunca sustituye la verificación real de conexión/ciclos.
