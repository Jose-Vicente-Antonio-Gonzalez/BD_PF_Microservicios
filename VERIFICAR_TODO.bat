@echo off
cd /d "%~dp0"
set "PY=02_Microservicios\catalogo\.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Falta el entorno Python de Catalogo.
  pause
  exit /b 1
)
"%PY%" verificar_servicios.py
pause
