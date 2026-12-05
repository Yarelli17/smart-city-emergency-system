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
