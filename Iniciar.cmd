@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    echo Primero prepara el entorno siguiendo docs\Ejecucion.md.
    pause
    exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" -m src.gui
