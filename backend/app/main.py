# Aplicació principal FastAPI. Registra rutes i inicialitza la base de dades.

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from . import dades
from .rutes import projectes

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicialitza les taules SQLite en arrencar
dades.crear_taules()

app.include_router(projectes.router)

# Serve static publicat files (Pàgina Oberta)
PUBLICAT_FOLDER = Path(__file__).resolve().parent.parent.parent / "dades" / "projectes"

# Mount publicat folders dynamically when accessed
# Individual publicat dirs are served via /p/{project_id}/


@app.get("/")
def health_check():
    return {"status": "ok"}
