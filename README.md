# Nutri App

Aplicación web para registrar proteína diaria y recibir sugerencias de alimentos.

## Stack

- **Frontend:** React + Vite
- **Backend:** FastAPI (Python 3.13)
- **Base de datos:** SQLite

## Variables de entorno

Están en `backend/.env` (no se sube a Git). Copiá `backend/.env.example` o usá `start.bat`, que crea `.env` con un `SECRET_KEY` nuevo si no existe.

- `SECRET_KEY` — obligatorio (JWT).
- `USDA_API_KEY` — opcional (por defecto `DEMO_KEY`).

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