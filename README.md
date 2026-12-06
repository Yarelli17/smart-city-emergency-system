# smart-city-emergency-system

Graph-based emergency response system for smart cities: routing, connectivity analysis, infraestructure planning and resource assignment, implemented in Python.

Proyecto de la materia Estructuras de Datos. Modela una ciudad como un grafo
(ubicaciones = vértices, calles = aristas con peso) y aplica algoritmos de
grafos implementados desde cero para analizar conectividad, calcular rutas,
proponer infraestructura y asignar recursos a incidentes.

## Integrantes

- Braulio Alcantara Romo
- Karol Yarelli Bernal Esquivel

## Instalación

Requiere Python 3.11 o posterior con Tkinter (incluido en la instalación
estándar de Windows). No se usan librerías externas de grafos.

Desde PowerShell, en la raíz del repositorio:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

O simplemente ejecuta `Preparar.ps1`, que hace los tres pasos y deja el
entorno listo (no hace falta activar el entorno virtual).

## Ejecución

**Interfaz gráfica** — doble clic en `Iniciar.cmd`, o:

```powershell
.\.venv\Scripts\python.exe -m src.gui
```

**Menú de consola** (sin ventana):

```powershell
.\.venv\Scripts\python.exe -m src.cli
```

**Análisis completo en JSON**, útil para revisar el reporte sin interfaz:

```powershell
.\.venv\Scripts\python.exe -m src.main
.\.venv\Scripts\python.exe -m src.main --data data/costos_dirigidos.json
```

## Ejemplos rápidos

Con el escenario por defecto (`data/ciudad.json`, 15 ubicaciones, 29 calles,
3 estaciones, 3 hospitales, 5 incidentes, 7 recursos):

- **Dijkstra** E1 → Z1: ruta E1 → H1 → Z1, 3.1 km. Si se cierra la calle
  E1–H1, la nueva ruta mide 3.3 km.
- **Kruskal y Prim** sobre la red de infraestructura (6 instalaciones):
  ambos dan costo total 50.
- **Asignación húngara**: cubre los 5 incidentes con 14.5 km en total; sobran
  2 recursos (no hay pareo perfecto de ambos lados, aunque sí cobertura).
- **Pareo máximo** (caminos incrementables) sobre la misma relación de
  incidentes/recursos: cardinalidad 5, coincide con la cobertura húngara.
- **Componentes conexas**: la ciudad es una sola componente con los 15
  vértices. **Verificación de árbol**: no lo es (le sobran calles para serlo).

Con `data/costos_dirigidos.json` (dirigido, con un descuento negativo):

- **Bellman-Ford** E1 → H1: costo 5. **Dijkstra** lo rechaza porque hay un
  peso negativo.

## Estructura del proyecto

```
src/      algoritmos y la aplicación (graph.py, traversal.py, connectivity.py,
          tree.py, shortest_path.py, mst.py, bipartite.py, matching.py,
          assignment.py, city.py, cli.py, gui.py, main.py)
data/     escenarios en JSON (ciudad.json, costos_dirigidos.json)
tests/    pruebas con pytest, una suite por módulo
docs/     documentación del proyecto (ver navegación abajo)
```

## Navegación de documentos

- `docs/Planeacion.md` — planeación original: objetivos, módulos, flujo de
  Git y cronograma.
- `docs/Documentacion.md` — documentación final: modelado, algoritmos de
  ambos integrantes, pruebas, complejidad, interpretación y conclusiones.
- `docs/Datos.md` — origen y significado de los datos de `data/`.
- `docs/Ejecucion.md` — instrucciones detalladas de Braulio para su parte
  (algoritmos de rutas, red y asignación) desde la interfaz.
- `docs/Complejidad_Braulio.md` y `docs/Complejidad_Yarelli.md` — cotas de
  tiempo y espacio de cada algoritmo, por integrante.
- `docs/Defensa.md` — guía de ensayo para la defensa: recorrido de
  demostración y preguntas que cada integrante debe poder contestar.
- `docs/Pendientes_Karol.docx` — reparto de las tareas pendientes al cierre
  de la parte de Braulio.
- `docs/Mediciones.json` — mediciones de tiempo de ejecución por algoritmo.

## Flujo de Git

Desarrollo sobre `develop` (que nace de `main`), con una rama por tarea o
por integrante, fusionada mediante Pull Request. `main` solo recibe la
versión estable final, etiquetada como `v1.0`. El detalle completo está en
`docs/Planeacion.md`.
