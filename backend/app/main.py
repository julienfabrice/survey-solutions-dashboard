from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.models import interview  # noqa: F401 -- necessaire pour enregistrer les tables
from app.routers import data, surveys, sync

app = FastAPI(title="Survey Solutions Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cree les tables MySQL au demarrage si elles n'existent pas encore
Base.metadata.create_all(bind=engine)

app.include_router(surveys.router)
app.include_router(data.router)
app.include_router(sync.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
