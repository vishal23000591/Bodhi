from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import ensure_indexes
from app.routes import documents, mastery, practice, teachback, tutor

app = FastAPI(title="Bodhi API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(tutor.router)
app.include_router(teachback.router)
app.include_router(practice.router)
app.include_router(mastery.router)


@app.on_event("startup")
def on_startup():
    ensure_indexes()


@app.get("/health")
def health():
    return {"status": "ok", "service": "bodhi-backend"}
