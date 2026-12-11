# Aplicació principal FastAPI. Registra rutes i inicialitza la base de dades.

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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
@app.get("/")
def health_check():
    return {"status": "ok"}
