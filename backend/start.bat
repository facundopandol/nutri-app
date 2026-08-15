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

if not exist ".env" (
  copy /Y ".env.example" ".env" >nul
  .venv\Scripts\python.exe -c "import secrets, pathlib; p=pathlib.Path('.env'); p.write_text(p.read_text(encoding='utf-8').replace('CHANGE_ME_GENERATE_A_LONG_RANDOM_SECRET', secrets.token_urlsafe(48)), encoding='utf-8')"
  echo Se creo backend\.env con un SECRET_KEY nuevo. No lo subas a GitHub.
)

echo Iniciando backend en http://localhost:8000
.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000