# Nutri App

Aplicación web para registrar proteína diaria y recibir sugerencias de alimentos.

## Stack

- **Frontend:** React + Vite
- **Backend:** FastAPI (Python 3.13)
- **Base de datos:** SQLite

## Backend (Windows — forma más fácil)

Doble clic en `backend\start.bat` o en la terminal:

```bat
cd backend
start.bat
```

## Backend (manual)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

> **Nota:** `backend` solo no es un comando. Tenés que usar `cd backend` primero.
> Si `activate` o `uvicorn` no se encuentran, usá `start.bat` (no hace falta activar el venv).

API: http://localhost:8000  
Docs: http://localhost:8000/docs

## Frontend (Windows — forma más fácil)

Doble clic en `frontend\start.bat` o:

```bat
cd frontend
start.bat
```

## Frontend (manual)

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

El proxy de Vite redirige `/api` al backend en el puerto 8000.

## Git

El repositorio Git vive **solo** en esta carpeta (`nutri-app`). Cursor está configurado para no usar repos de carpetas padre.

```bash
git status
git add .
git commit -m "tu mensaje"
```

## Catálogo de alimentos

Los alimentos se guardan en la base de datos con **proteína por 100 g**, referenciando [USDA FoodData Central](https://fdc.nal.usda.gov/). Al registrar una comida, el usuario elige el alimento e ingresa cuántos gramos comió; la app calcula la proteína automáticamente.

Opcional: configurá `USDA_API_KEY` en `backend/.env` (por defecto usa `DEMO_KEY`).

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/foods?q=` | Catálogo de alimentos (proteína / 100 g) |
| POST | `/api/foods/calculate` | Calcular proteína según gramos |
| GET | `/api/foods/search/usda?q=` | Buscar en USDA FoodData Central |
| POST | `/api/foods/import` | Importar alimento desde USDA |
| GET | `/api/goal` | Objetivo diario |
| PUT | `/api/goal` | Configurar objetivo |
| GET | `/api/meals?date=` | Comidas del día |
| POST | `/api/meals` | Registrar comida |
| PUT | `/api/meals/{id}` | Editar comida |
| DELETE | `/api/meals/{id}` | Eliminar comida |
| GET | `/api/meals/summary?date=` | Resumen consumido/restante |
| GET | `/api/suggestions?date=` | Sugerencias de alimentos |
