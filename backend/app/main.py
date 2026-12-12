# Aplicació principal de FastAPI, configuració de CORS, gestió d'errors i registre de rutes.

from contextlib import asynccontextmanager
import os

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.dades import esborrar_pujades_antigues, inicialitzar_bd
from app.rutes.clar import enrutador as enrutador_clar
from app.rutes.importar import enrutador as enrutador_importar
from app.rutes.informe import enrutador as enrutador_informe
from app.rutes.pagina import enrutador as enrutador_pagina
from app.rutes.projectes import enrutador as enrutador_projectes
from app.rutes.pronuncia import enrutador as enrutador_pronuncia
from app.rutes.veus import enrutador as enrutador_veus
from app.sign_language.rutes import router as router_signa
from app.treballador import obtenir_connexio_redis


@asynccontextmanager
async def cicle_vida(_app: FastAPI):
    """Inicialitza la base de dades i comprova l'entorn en arrencar el servidor."""
    inicialitzar_bd()
    # Privacitat: els originals de més de 30 dies s'esborren en arrencar.
    esborrar_pujades_antigues()
    yield


app = FastAPI(title="Estudi Obert API", lifespan=cicle_vida)

origens_permesos = [
    origen.strip()
    for origen in os.getenv("CORS_ORIGEN", "http://localhost:5173").split(",")
    if origen.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origens_permesos,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(HTTPException)
async def gestionar_error_http(_peticio: Request, error: HTTPException) -> JSONResponse:
    """Formata tots els errors HTTP amb el contracte en català {"error": "..."}."""
    missatge = error.detail if isinstance(error.detail, str) else "Error en la petició."
    return JSONResponse(status_code=error.status_code, content={"error": missatge})


@app.exception_handler(RequestValidationError)
async def gestionar_error_validacio(
    _peticio: Request,
    _error: RequestValidationError,
) -> JSONResponse:
    """Retorna un 400 en català quan les dades d'entrada no compleixen l'esquema."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": "Les dades enviades no són vàlides."},
    )


app.include_router(enrutador_projectes)
app.include_router(enrutador_clar)
app.include_router(enrutador_importar)
app.include_router(enrutador_pronuncia)
app.include_router(enrutador_informe)
app.include_router(enrutador_pagina)
app.include_router(enrutador_veus)
app.include_router(router_signa)

@app.get("/")
def comprovar_salut():
    """Comprova que el servei backend i la connexió a Redis estan operatius."""
    redis_actiu = False
    try:
        redis_actiu = bool(obtenir_connexio_redis().ping())
    except Exception:
        redis_actiu = False
    return {"estat": "ok", "redis": redis_actiu}
