@echo off
cd /d "%~dp0"
set "PY=02_Microservicios\catalogo\.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Falta el entorno Python de Catalogo. Abre catalogo en VS Code y crea .venv.
  pause
  exit /b 1
)
"%PY%" iniciar_servicios.py
pause
