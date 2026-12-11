# Rutes de l'API per crear projectes, pujar fitxers i consultar estat i segments.

from datetime import datetime
import json
from pathlib import Path
import shutil
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.dades import DIRECTORI_PUJADES, Projecte, obtenir_bd
from app.processos.parla import obtenir_segments_prova
from app.treballador import obtenir_cua, processar_projecte

enrutador = APIRouter(prefix="/api/projectes", tags=["projectes"])

MISSATGES_ESTAT = {
    "creat": (0, 2, "Projecte creat, pendent de fitxer"),
    "encuat": (0, 2, "En cua per processar"),
    "processant": (1, 2, "Processant el fitxer"),
    "llest": (2, 2, "Processament completat"),
}


class PeticioCrearProjecte(BaseModel):
    """Dades d'entrada per crear un projecte nou."""

    titol: str = Field(..., min_length=1)
    mode: Literal["parla", "signa", "escriu"] = "parla"


class RespostaProjecte(BaseModel):
    """Representació d'un projecte retornada per l'API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    titol: str
    mode: str
    estat: str
    ruta_fitxer: str | None = None
    creat_el: datetime


class RespostaPujada(BaseModel):
    """Resposta en encuar el processament d'un fitxer."""

    estat: str


class RespostaEstat(BaseModel):
    """Estat actual del processament d'un projecte."""

    estat: str
    pas: int
    total_passos: int
    missatge: str


def _obtenir_projecte_o_404(bd: Session, projecte_id: str) -> Projecte:
    """Cerca un projecte per identificador o llança un error 404 en català."""
    projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
    if projecte is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No s'ha trobat el projecte sol·licitat.",
        )
    return projecte


@enrutador.post("", response_model=RespostaProjecte, status_code=status.HTTP_201_CREATED)
def crear_projecte(
    peticio: PeticioCrearProjecte,
    bd: Session = Depends(obtenir_bd),
):
    """Crea un nou projecte a SQLite amb estat inicial 'creat'."""
    titol_net = peticio.titol.strip()
    if not titol_net:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El títol del projecte no pot estar buit.",
        )

    projecte = Projecte(titol=titol_net, mode=peticio.mode, estat="creat")
    bd.add(projecte)
    bd.commit()
    bd.refresh(projecte)
    return projecte


@enrutador.post(
    "/{projecte_id}/fitxer",
    response_model=RespostaPujada,
    status_code=status.HTTP_202_ACCEPTED,
)
def pujar_fitxer(
    projecte_id: str,
    fitxer: UploadFile = File(...),
    bd: Session = Depends(obtenir_bd),
):
    """Desa el fitxer pujat al volum persistent i n'encua el processament a RQ."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)

    nom_segur = Path(fitxer.filename or "").name or "fitxer.bin"
    directori_projecte = DIRECTORI_PUJADES / projecte_id
    directori_projecte.mkdir(parents=True, exist_ok=True)
    ruta_desti = directori_projecte / nom_segur

    try:
        with ruta_desti.open("wb") as sortida:
            shutil.copyfileobj(fitxer.file, sortida)
    finally:
        fitxer.file.close()

    projecte.ruta_fitxer = str(ruta_desti)
    projecte.estat = "encuat"
    projecte.missatge_error = None
    bd.commit()

    try:
        cua = obtenir_cua()
        cua.enqueue(processar_projecte, projecte.id)
    except Exception as error:
        projecte.estat = "error"
        projecte.missatge_error = "No s'ha pogut encuar el projecte a Redis."
        bd.commit()
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No s'ha pogut encuar el processament del fitxer.",
        ) from error

    return RespostaPujada(estat=projecte.estat)


@enrutador.get("/{projecte_id}/estat", response_model=RespostaEstat)
def obtenir_estat(
    projecte_id: str,
    bd: Session = Depends(obtenir_bd),
):
    """Retorna l'estat actual del projecte des de SQLite."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)

    if projecte.estat == "error":
        return RespostaEstat(
            estat="error",
            pas=0,
            total_passos=2,
            missatge=projecte.missatge_error or "Error en processar el projecte.",
        )

    pas, total_passos, missatge = MISSATGES_ESTAT.get(
        projecte.estat,
        (0, 2, "Estat desconegut."),
    )
    return RespostaEstat(
        estat=projecte.estat,
        pas=pas,
        total_passos=total_passos,
        missatge=missatge,
    )


@enrutador.get("/{projecte_id}/segments")
def obtenir_segments(
    projecte_id: str,
    bd: Session = Depends(obtenir_bd),
):
    """Retorna els segments processats si ja estan llestos o les dades de prova mentre tant."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)

    if projecte.estat == "llest" and projecte.resultat_json:
        return json.loads(projecte.resultat_json)

    return obtenir_segments_prova()
