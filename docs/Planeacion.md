# Planeación del Proyecto

## Sistema Inteligente de Movilidad y Atención de Emergencias Urbanas

**Materia:** Estructuras de Datos
**Integrantes:** Braulio Alcantara Romo · Karol Yarelli Bernal Esquivel
**Tecnologías:** Python 3.11+, pytest, Tkinter o Pygame (interfaz), Git y GitHub
**Fecha de inicio:** 2026-12-01
**Fecha de entrega:** 2026-12-06

---

## 1. Definición del problema

Una ciudad necesita responder mejor a emergencias (accidentes, incendios, urgencias médicas y desastres). Actualmente se desconocen las rutas más convenientes, los tiempos de traslado son elevados, existen zonas con poca conectividad y las ambulancias y brigadas están mal distribuidas.

**Solución propuesta:** modelar la ciudad como un **grafo**, donde los vértices representan ubicaciones (hospitales, estaciones, zonas) y las aristas representan calles con un peso (distancia, tiempo o costo). Sobre ese grafo se aplican algoritmos para analizar conectividad, calcular rutas, proponer infraestructura y asignar recursos.

## 2. Objetivos

**Objetivo general:** desarrollar un sistema que modele una ciudad mediante grafos y utilice algoritmos del curso para mejorar la atención de emergencias.

**Objetivos específicos:**
1. Representar el grafo con matriz de adyacencia, lista de adyacencia y matriz de incidencia.
2. Analizar la conectividad con BFS, DFS, componentes conexas y componentes fuertemente conexas (SCC).
3. Calcular rutas de menor costo (Dijkstra y Bellman-Ford), justificando la elección según los pesos de las aristas.
4. Verificar si una red es un árbol y proponer una red de menor costo (Kruskal y Prim).
5. Asignar recursos a zonas mediante grafos bipartitos, pareos y algoritmo húngaro.
6. Documentar la complejidad y los casos de prueba de cada algoritmo.

## 3. Módulos del sistema

| #   | Módulo             | Archivo                       | Contenido                                                      |
|-----|--------------------|-------------------------------|----------------------------------------------------------------|
| M1  | Núcleo del grafo   | `src/graph.py`                | Clase `Graph`, 3 representaciones, carga desde JSON            |
| M2  | Datos de la ciudad | `data/ciudad.json`            | 15+ vértices, 25+ aristas, estaciones, hospitales, incidentes  |
| M3  | Recorridos         | `src/traversal.py`            | BFS, DFS, alcanzabilidad desde una estación                    |
| M4  | Conectividad       | `src/connectivity.py`         | Componentes conexas, SCC (Kosaraju o Tarjan)                   |
| M5  | Caminos cortos     | `src/shortest_path.py`        | Dijkstra, Bellman-Ford                                         |
| M6  | Árboles            | `src/tree.py`, `src/mst.py`   | Verificación de árbol, Kruskal, Prim                           |
| M7  | Bipartito y pareos | `src/bipartite.py`, `src/matching.py` | 2-coloreo, pareo máximo, caminos incrementables        |
| M8  | Asignación         | `src/assignment.py`           | Teorema de Hall, pareo perfecto, algoritmo húngaro             |
| M9  | Interfaz           | `src/cli.py`, `src/gui.py`    | Menú de consola y, después, interfaz gráfica                   |
| M10 | Integración        | `src/main.py`                 | Flujo completo de análisis de la ciudad                        |

## 4. Algoritmos a implementar

- **Recorridos:** BFS y DFS.
- **Conectividad:** componentes conexas y SCC (Kosaraju o Tarjan).
- **Caminos cortos:** Dijkstra y Bellman-Ford.
- **Árboles:** verificación de árbol, Kruskal y Prim.
- **Asignación:** 2-coloreo (grafo bipartito), pareo máximo, teorema de Hall y algoritmo húngaro.

Opcionales, si el tiempo lo permite: Hopcroft-Karp y Floyd-Warshall.

---

## 5. Flujo de trabajo en Git

### 5.1 Estructura de ramas

```
main      ← versiones estables: estructura inicial y entrega final
 └─ develop   ← integración de todo el trabajo
      ├─ Task/Task1_graph-representaciones
      ├─ Task/Task2_dijkstra
      └─ ...     ← una rama por tarea (nace de develop y regresa a develop)
```

- **`main`:** solo contiene versiones estables. Está protegida: los cambios entran únicamente por Pull Request.
- **`develop`:** rama de integración. Nace de `main`.
- **`task/*`:** una rama por tarea. Nace de `develop` y se fusiona de vuelta mediante Pull Request, con revisión del otro integrante.
- Al finalizar el proyecto se fusiona `develop` en `main`.

**Acuerdo de trabajo del equipo:**
1. Todo el desarrollo ocurre sobre `develop`: ahí se integra el trabajo de ambos integrantes y `main` no se modifica hasta la entrega.
2. Cada tarea se trabaja en su propia rama `task/*`.
3. Al terminar, se abre un Pull Request de la rama de la tarea hacia `develop`.
4. El otro integrante revisa el Pull Request y, una vez aprobado, se hace el merge.
5. No se hacen commits directos en `develop` ni en `main`.

### 5.2 Configuración inicial del repositorio

El repositorio se crea en GitHub (privado) con `README.md`, `.gitignore` de Python y licencia. Los dos integrantes se agregan como colaboradores (*Settings → Collaborators*).

Se clona **fuera de carpetas sincronizadas con OneDrive**, ya que la sincronización puede corromper la carpeta `.git`:

```powershell
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
```

Estructura inicial (Git no guarda carpetas vacías, por lo que se usa un archivo `.gitkeep`):

```powershell
mkdir src, tests, data, docs
New-Item src\.gitkeep, tests\.gitkeep, data\.gitkeep, docs\.gitkeep -ItemType File
New-Item requirements.txt -ItemType File
git add .
git commit -m "chore: estructura inicial del proyecto"
git push origin main
```

Creación de `develop`:

```powershell
git switch -c develop
git push -u origin develop
```

Por último, en GitHub: *Settings → Branches* → regla de protección para `main` (exigir Pull Request antes de fusionar).

### 5.3 Ciclo de trabajo de cada tarea

```powershell
git switch develop
git pull
git switch -c task/dijkstra

# ... desarrollo ...
git add src/shortest_path.py tests/test_shortest_path.py
git commit -m "feat: implementa Dijkstra con heapq"
git push -u origin task/dijkstra
```

En GitHub se abre un **Pull Request** `task/Task1_dijkstra → develop`. El otro integrante lo revisa y lo fusiona. Después:

```powershell
git switch develop
git pull
git branch -d task/dijkstra
```

Si `develop` avanzó durante el desarrollo de la tarea, antes del Pull Request se actualiza la rama: `git switch task/<nombre>` y `git merge develop`, resolviendo los conflictos si los hay.

### 5.4 Fusión final a `main`

1. Verificar que `develop` esté estable: las pruebas (`pytest`) pasan y la demostración funciona.
2. En GitHub, Pull Request `develop → main` usando **"Create a merge commit"** (no "Squash"), para conservar todo el historial de commits.
3. Etiquetar la entrega:

```powershell
git switch main
git pull
git tag -a v1.0 -m "Entrega final"
git push --tags
```

### 5.5 Convención de commits

| Prefijo     | Uso                                   | Ejemplo                                    |
|-------------|---------------------------------------|--------------------------------------------|
| `Task/`     | Funcionalidad nueva                   | `Task/ agrega matriz de incidencia a Graph` |
| `fix/`      | Corrección de error                   | `fix/ corrige ciclo infinito en DFS`       |
| `test/`     | Pruebas                               | `test/ casos límite de Dijkstra`           |
| `docs/`     | Documentación                         | `docs/ complejidad de Kruskal`             |
| `refactor/` | Reestructura sin cambiar comportamiento | `refactor/ separa lectura de JSON`       |
| `chore/`    | Configuración                         | `chore/ agrega requirements.txt`           |

Los commits deben ser pequeños y frecuentes, y cada integrante registra los suyos.

---

## 6. Tareas y ramas

**Responsables:** K = Karol, B = Braulio. Ambos deben conocer el funcionamiento de todos los algoritmos, independientemente de quién los implemente.
**Tamaño estimado:** S ≈ 1–2 h · M ≈ 3–5 h · L ≈ 6 h o más.

### Fase 0 · Preparación

| ID  | Tarea                                                   | Rama                   | Resp. | Tam. | Depende de |
|-----|---------------------------------------------------------|------------------------|-------|------|------------|
| T0  | Estructura del repo, README base, `.gitignore`, `develop` | `main` (commit inicial) | K     | S    | —          |
| T0b | Entorno Python, `pytest`, `requirements.txt`            | `task/entorno`         | B     | S    | T0         |

### Fase 1 · Base

| ID | Tarea                                                                                                                                  | Rama                          | Resp. | Tam. | Depende de |
|----|----------------------------------------------------------------------------------------------------------------------------------------|-------------------------------|-------|------|------------|
| T1 | Clase `Graph`: vértices y aristas, dirigido y ponderado, carga desde JSON                                                              | `Task/Task1_graph-base`             | K     | M    | T0         |
| T2 | Matriz de adyacencia, lista de adyacencia y matriz de incidencia (con impresión)                                                       | `Task/Task2_graph-representaciones` | K     | M    | T1         |
| T3 | Datos de la ciudad: ≥15 vértices, ≥25 aristas, 3 estaciones, 3 hospitales, 5 incidentes, recursos con capacidades; documentar el origen | `Task/Task3_datos-ciudad`           | B     | M    | T0         |

### Fase 2 · Algoritmos

| ID  | Tarea                                                              | Rama                        | Resp. | Tam. | Depende de |
|-----|--------------------------------------------------------------------|-----------------------------|-------|------|------------|
| T4  | BFS y DFS (y alcanzabilidad desde una estación)                    | `Task/Task4_bfs-dfs`              | K     | M    | T2         |
| T5  | Componentes conexas (no dirigido) y SCC (Kosaraju o Tarjan)       | `Task/Task5_componentes`          | K     | L    | T4         |
| T6  | Verificar si es árbol (conexo, sin ciclos, n-1 aristas)           | `Task/Task6_verificar-arbol`      | K     | S    | T4         |
| T7  | Dijkstra (ruta ambulancia → incidente)                             | `Task/Task7_dijkstra`             | B     | M    | T2, T3     |
| T8  | Bellman-Ford y justificación de cuándo usar cada algoritmo         | `Task/Task8_bellman-ford`         | B     | M    | T7         |
| T9  | Kruskal y Prim (red de menor costo entre instalaciones)            | `Task/Task9_mst`                  | B     | L    | T2, T3     |
| T10 | Grafo bipartito (2-coloreo con BFS)                                | `Task/Task10_bipartito`            | B     | S    | T4         |
| T11 | Pareo máximo con caminos incrementables; vértices saturados        | `Task/Task11_pareo-maximo`         | K     | L    | T10        |
| T12 | Teorema de Hall, pareo perfecto y algoritmo húngaro                | `Task/Task12_asignacion-hungaro`   | B     | L    | T11        |

### Fase 3 · Integración e interfaz

| ID  | Tarea                                                                               | Rama                | Resp. | Tam. | Depende de |
|-----|-------------------------------------------------------------------------------------|---------------------|-------|------|------------|
| T13 | Interfaz de consola (cargar datos, elegir algoritmo, ver resultado)                 | `Task/Task13_cli`          | K     | M    | T4         |
| T14 | Flujo integral (conectividad → rutas → red → asignación) y modificación de datos    | `Task/Task14_integracion`  | K+B   | M    | T4–T12     |
| T15 | Interfaz gráfica sencilla (dibujar el grafo, resaltar rutas)                        | `Task/Task15_gui`          | B     | L    | T13        |

### Fase 4 · Pruebas y documentación

| ID  | Tarea                                                                                                          | Rama                       | Resp.      | Tam. |
|-----|----------------------------------------------------------------------------------------------------------------|----------------------------|------------|------|
| T16 | Pruebas por algoritmo: caso simple, del problema, límite y sin solución (en `tests/`)                          | en cada `task/*`           | cada quien | M    |
| T17 | Análisis Big-O de cada algoritmo (máx. 6 renglones) y comparación con grafos de distintos tamaños              | `task/docs-complejidad`    | cada quien | M    |
| T18 | Documento final (portada, objetivos, modelado, datos, resultados, interpretación, mejoras, conclusiones, bibliografía) | `task/docs-documentacion-final` | K+B   | L    |
| T19 | README final (instalación, ejecución, ejemplos)                                                                | `task/docs-readme`         | K          | S    |
| T20 | Ensayo de defensa: cada integrante explica todos los algoritmos sin apoyo de notas                             | —                          | K+B        | M    |
| T21 | Fusión `develop → main` y etiqueta `v1.0`                                                                      | —                          | K          | S    |

### Orden de dependencias

```
T0 → T1 → T2 ──┬→ T4 → T5, T6, T10 → T11 → T12
        T3 ────┴→ T7 → T8
                   T9
        T13 → T14 → T15 → T16–T21
```

---

## 7. Cronograma

| Semana | Objetivo                          | Tareas              |
|--------|-----------------------------------|---------------------|
| 1      | Base lista                        | T0, T0b, T1, T2, T3 |
| 1      | Recorridos, conectividad y rutas  | T4, T5, T6, T7, T8  |
| 1      | Árboles y asignación              | T9, T10, T11, T12   |
| 1      | Integración e interfaz            | T13, T14, T15       |
| 1      | Pruebas, documentación y ensayo   | T16–T21             |

Las fechas límite de cada tarea se registran en la tabla de seguimiento (sección 9).

## 8. Recursos tecnológicos

- Python 3.11+ y `pytest`; interfaz con Tkinter (incluido en Python) o Pygame.
- Git y GitHub (repositorio privado, 2 colaboradores). VS Code como editor.
- Datos en formato JSON, simulados con características realistas; se documenta cómo fueron generados.
- No se utilizan librerías de grafos (por ejemplo `networkx`): los algoritmos se implementan desde cero.

## 9. Seguimiento de avances

Estados: ⬜ pendiente · 🟨 en curso · ✅ listo (fusionado en `develop`).

| ID  | Responsable | Fecha límite | Estado       | PR / notas |
|-----|-------------|--------------|--------------|------------|
| T0  |     K       |              | ✅ listooooo |            |
| T0b |     K       |              | ✅ listooooo |            |
| T1  |     K       |              | ✅ listooooo |            |
| T2  |     K       |              | ✅ listooooo |            |
| T3  |     K       |              | ✅ listooooo |            |
| T4  |     K       |              | ✅ listooooo |            |
| T5  |             |              | ⬜ pendiente |            |
| T6  |             |              | ⬜ pendiente |            |
| T7  |             |              | ⬜ pendiente |            |
| T8  |             |              | ⬜ pendiente |            |
| T9  |             |              | ⬜ pendiente |            |
| T10 |             |              | ⬜ pendiente |            |
| T11 |             |              | ⬜ pendiente |            |
| T12 |             |              | ⬜ pendiente |            |
| T13 |             |              | ⬜ pendiente |            |
| T14 |             |              | ⬜ pendiente |            |
| T15 |             |              | ⬜ pendiente |            |


## 10. Riesgos

| Riesgo                                              | Mitigación                                                    |
|-----------------------------------------------------|---------------------------------------------------------------|
| Un integrante conoce solo su parte del sistema      | Cada Pull Request lo revisa el otro integrante; ensayo de defensa (T20) |
| Conflictos de fusión                                | Ramas pequeñas y `git pull` en `develop` antes de iniciar cada tarea |
| La interfaz consume demasiado tiempo                | Consola primero (T13); interfaz gráfica solo si el tiempo lo permite |
| Pérdida o corrupción del repositorio por OneDrive   | Mantener el repositorio fuera de carpetas sincronizadas       |
