# Nutri App

Aplicación web para registrar proteína diaria y recibir sugerencias de alimentos.

## Stack

- **Frontend:** React + Vite
- **Backend:** FastAPI (Python 3.13)
- **Base de datos:** SQLite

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
