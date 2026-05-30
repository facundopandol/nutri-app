@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Creando entorno virtual...
  python -m venv .venv
  if errorlevel 1 (
    echo ERROR: Python no encontrado. Instalalo desde https://python.org
    pause
    exit /b 1
  )
  echo Instalando dependencias...
  .venv\Scripts\python.exe -m pip install -r requirements.txt
) else (
  .venv\Scripts\python.exe -m pip install -r requirements.txt -q
)

echo Iniciando backend en http://localhost:8000
.venv\Scripts\uvicorn.exe app.main:app --reload
