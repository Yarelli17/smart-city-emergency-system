# Cómo ejecutar la parte de Braulio

Se necesita Python 3.11 o posterior con Tkinter. Los algoritmos utilizan la
biblioteca estándar; pytest se usa para las pruebas. No se requieren librerías
de grafos ni servicios externos.

Desde PowerShell, dentro del repositorio:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

También se puede ejecutar `Preparar.ps1` para preparar el entorno y correr las
pruebas. No hace falta activar el entorno virtual.

El trabajo de esta entrega local está en `desarrollo-braulio`, creada desde
`develop`. Los commits se separan por tarea. No se modifica `main` ni se hace
merge a `develop` durante este desarrollo.

## Abrir la interfaz

Haz doble clic en Iniciar.cmd, o ejecuta:

```powershell
.\.venv\Scripts\python.exe -m src.gui
```

El botón Cargar ciudad acepta data/ciudad.json y data/costos_dirigidos.json.
En el primero, prueba Dijkstra de E1 a Z1: la ruta E1 → H1 → Z1 mide 3.1 km.
Para infraestructura elige Kruskal o Prim: ambos producen costo 50.
Para recursos elige Asignación: cubre cinco incidentes con 14.5 km en total.

En Bellman-Ford, carga costos_dirigidos.json y consulta E1 a H1: el costo es 5.
Dijkstra rechaza ese escenario porque incluye un peso negativo.

## Ejecutar el flujo sin ventana

```powershell
.\.venv\Scripts\python.exe -m src.main
.\.venv\Scripts\python.exe -m src.main --data data/costos_dirigidos.json
.\.venv\Scripts\python.exe -m src.main --gui
```

Esta entrada imprime un análisis completo en JSON. El menú interactivo de
consola sigue asignado a Karol.

## Comparar al cambiar una calle

1. Calcula E1 → Z1 con Dijkstra y anota los 3.1 km.
2. Selecciona E1 y H1; pulsa Cerrar calle.
3. Selecciona E1 y Z1 y vuelve a calcular: la distancia cambia a 3.3 km.
4. Pulsa Restaurar escenario para recuperar las 29 calles y la ruta original.

Los cambios son de sesión: no reescriben el JSON original. Para modificarlo
permanentemente, edita el archivo, guárdalo y cárgalo de nuevo.

## Escenarios sin solución

- Si retiras BRI4 del turno usando disponible=false en una copia del JSON,
  no queda recurso que atienda inundación. Hall muestra el incidente Z5 como testigo.
- Si un destino está aislado, la ruta se presenta como inexistente.
- Si la infraestructura queda separada, se informa un bosque de varias componentes.
- Un ciclo negativo alcanzable hace que Bellman-Ford informe que no hay costo mínimo.
- La asignación no entrega un plan parcial como si cubriera todos los incidentes.

Las pruebas automáticas incluyen estos casos. Ejecuta pytest desde la raíz del
repositorio para que las pruebas originales de los datos encuentren sus archivos.
