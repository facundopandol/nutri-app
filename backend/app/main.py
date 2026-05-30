from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import foods, goal, meals, suggestions
from app.config import settings
from app.db.session import init_db
from app.api.routes import auth

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Nutri App API", lifespan=lifespan)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(foods.router, prefix="/api")
app.include_router(goal.router, prefix="/api")
app.include_router(meals.router, prefix="/api")
app.include_router(suggestions.router, prefix="/api")
app.include_router(auth.router, prefix="/api")

@app.get("/api/health")
def health():
    return {"status": "ok"}
