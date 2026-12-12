# Rutes de l'API per crear projectes, pujar fitxers i consultar estat i segments.

from datetime import datetime
import json
from pathlib import Path
import shutil
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.dades import (
    DIRECTORI_PUJADES,
    Projecte,
    Segment,
    Signe,
    obtenir_bd,
    segment_a_diccionari,
    signe_a_diccionari,
)
from app.processos.parla import obtenir_segments_prova
from app.processos.signa import text_de_glosa
from app.processos.video import es_video, valida_video
from app.sortides import TIPUS_PERMESOS
from app.treballador import obtenir_cua, processar_projecte
from app.treballador import publicar_projecte as encuar_publicacio

enrutador = APIRouter(prefix="/api/projectes", tags=["projectes"])

MISSATGES_ESTAT = {
    "creat": (0, 2, "Projecte creat, pendent de fitxer"),
    "encuat": (0, 2, "En cua per processar"),
    "processant": (1, 2, "Processant el fitxer"),
    "llest": (2, 2, "Processament completat"),
    "publicant": (2, 3, "Publicant les sortides"),
    "publicat": (3, 3, "Projecte publicat"),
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


class PeticioActualitzarSegment(BaseModel):
    """Canvis permesos en un segment des de l'editor."""

    text: str | None = None
    inici: float | None = None
    fi: float | None = None


class PeticioTriarSigne(BaseModel):
    """Glosa triada per a un signe dubtós."""

    triat: str = Field(..., min_length=1)


class PeticioPublicar(BaseModel):
    """Sortides i veu triades per publicar el projecte."""

    sortides: list[str] = Field(default_factory=list)
    variant: str | None = None
    veu: str | None = None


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

    # El vídeo es valida abans d'encuar res: si no es pot llegir, no arriba al treballador.
    if es_video(ruta_desti):
        try:
            valida_video(ruta_desti)
        except ValueError as error:
            ruta_desti.unlink(missing_ok=True)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error),
            ) from error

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


def _segments_desats(bd: Session, projecte_id: str) -> list[dict]:
    """Retorna els segments del projecte ordenats com es veuen a l'editor."""
    segments = (
        bd.query(Segment)
        .filter(Segment.projecte_id == projecte_id)
        .order_by(Segment.ordre)
        .all()
    )
    return [segment_a_diccionari(segment) for segment in segments]


@enrutador.get("/{projecte_id}/segments")
def obtenir_segments(
    projecte_id: str,
    bd: Session = Depends(obtenir_bd),
):
    """Retorna els segments processats del projecte, amb els signes si és mode Signa."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)

    segments = _segments_desats(bd, projecte_id)
    if segments:
        return segments

    # Projectes antics: els segments es desaven sencers en un JSON del projecte.
    if projecte.resultat_json:
        return json.loads(projecte.resultat_json)

    # Mentre el mode Parla no ha acabat, l'editor ensenya les dades de prova.
    if projecte.mode == "parla" and projecte.estat != "llest":
        return obtenir_segments_prova()

    return []


@enrutador.patch("/{projecte_id}/segments/{segment_id}")
def actualitzar_segment(
    projecte_id: str,
    segment_id: int,
    peticio: PeticioActualitzarSegment,
    bd: Session = Depends(obtenir_bd),
):
    """Actualitza el text o els temps d'un segment i el marca com a editat."""
    _obtenir_projecte_o_404(bd, projecte_id)

    segment = (
        bd.query(Segment)
        .filter(Segment.id == segment_id, Segment.projecte_id == projecte_id)
        .first()
    )
    if segment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No s'ha trobat el segment sol·licitat.",
        )

    canvis = peticio.model_dump(exclude_unset=True)
    if not canvis:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hi ha cap canvi per desar al segment.",
        )

    inici = float(canvis.get("inici", segment.inici))
    fi = float(canvis.get("fi", segment.fi))
    if inici < 0 or fi < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Els temps del segment no poden ser negatius.",
        )
    if fi < inici:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El final del segment no pot anar abans de l'inici.",
        )

    if "text" in canvis:
        segment.text = (canvis["text"] or "").strip()
    segment.inici = round(inici, 2)
    segment.fi = round(fi, 2)
    # Editar a mà resol el dubte: la persona ja ha revisat el segment.
    segment.editat = 1
    segment.dubte = None

    bd.commit()
    bd.refresh(segment)
    return segment_a_diccionari(segment)


@enrutador.patch("/{projecte_id}/signes/{signe_id}")
def triar_signe(
    projecte_id: str,
    signe_id: int,
    peticio: PeticioTriarSigne,
    bd: Session = Depends(obtenir_bd),
):
    """Desa la glosa triada per a un signe dubtós i n'actualitza el text del segment."""
    _obtenir_projecte_o_404(bd, projecte_id)

    signe = (
        bd.query(Signe)
        .join(Segment, Signe.segment_id == Segment.id)
        .filter(Signe.id == signe_id, Segment.projecte_id == projecte_id)
        .first()
    )
    if signe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No s'ha trobat el signe sol·licitat.",
        )

    triat = peticio.triat.strip()
    if not triat:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cal triar una glosa per al signe.",
        )

    signe.triat = triat
    # Triar la glosa vol dir que el dubte queda resolt.
    signe.revisar = 0
    signe.motiu = None

    # El text del segment és el que sortirà als subtítols i a la Pàgina Oberta.
    segment = bd.query(Segment).filter(Segment.id == signe.segment_id).first()
    if segment is not None:
        segment.text = text_de_glosa(triat)
        segment.editat = 1
        segment.dubte = None

    bd.commit()
    bd.refresh(signe)
    return signe_a_diccionari(signe)


@enrutador.get("/{projecte_id}/video")
def obtenir_video(
    projecte_id: str,
    bd: Session = Depends(obtenir_bd),
):
    """Serveix el vídeo original del projecte (perquè l'editor el pugui reproduir)."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)
    if not projecte.ruta_fitxer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aquest projecte no té cap vídeo.",
        )
    ruta = Path(projecte.ruta_fitxer)
    if not ruta.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El vídeo del projecte ja no és al disc.",
        )
    tipus = {".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm",
             ".mkv": "video/x-matroska", ".avi": "video/x-msvideo"}.get(
        ruta.suffix.lower(), "application/octet-stream")
    return FileResponse(ruta, media_type=tipus)


@enrutador.post(
    "/{projecte_id}/publica",
    response_model=RespostaPujada,
    status_code=status.HTTP_202_ACCEPTED,
)
def publicar(
    projecte_id: str,
    peticio: PeticioPublicar,
    bd: Session = Depends(obtenir_bd),
):
    """Encuara la generació de les sortides i de la Pàgina Oberta (respon 202)."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)

    tipus = list(dict.fromkeys(peticio.sortides))
    if not tipus:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cal triar almenys una sortida per publicar.",
        )
    desconegudes = sorted(set(tipus) - set(TIPUS_PERMESOS))
    if desconegudes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sortides no vàlides: {', '.join(desconegudes)}.",
        )

    if not _segments_desats(bd, projecte_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El projecte encara no té segments per publicar.",
        )

    projecte.estat = "publicant"
    projecte.missatge_error = None
    bd.commit()

    try:
        cua = obtenir_cua()
        cua.enqueue(encuar_publicacio, projecte.id, tipus, peticio.variant, peticio.veu)
    except Exception as error:
        projecte.estat = "error"
        projecte.missatge_error = "No s'ha pogut encuar la publicació a Redis."
        bd.commit()
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No s'ha pogut encuar la publicació del projecte.",
        ) from error

    return RespostaPujada(estat="processant")

