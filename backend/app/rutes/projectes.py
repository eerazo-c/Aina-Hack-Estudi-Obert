# Rutes de l'API per crear projectes, pujar fitxers i consultar estat i segments.

from datetime import datetime
import json
from pathlib import Path
import re
import shutil
from typing import Literal
import unicodedata

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.dades import DIRECTORI_PUJADES, Projecte, obtenir_bd
from app.processos.parla import obtenir_segments_prova
from app.processos.transcripcio import aplicar_glossari
from app.sortides.subtitols import generar_srt, generar_vtt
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

    titol: str | None = Field(default=None, min_length=1)
    nom: str | None = Field(default=None, min_length=1)
    mode: Literal["parla", "signa", "escriu"] = "parla"
    glossari: dict[str, str] | None = None


class PeticioGlossari(BaseModel):
    """Dades d'entrada per actualitzar el glossari d'un projecte."""

    glossari: dict[str, str]


class PeticioEditarSegment(BaseModel):
    """Camps editables d'un segment de transcripció."""

    text: str | None = None
    inici: float | None = Field(default=None, ge=0)
    fi: float | None = Field(default=None, ge=0)


class RespostaProjecte(BaseModel):
    """Representació d'un projecte retornada per l'API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    titol: str
    mode: str
    estat: str
    ruta_fitxer: str | None = None
    glossari: dict[str, str] | None = None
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
    titol_net = (peticio.titol or peticio.nom or "").strip()
    if not titol_net:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El títol del projecte no pot estar buit.",
        )

    glossari_json = (
        json.dumps(peticio.glossari, ensure_ascii=False)
        if peticio.glossari is not None
        else None
    )
    projecte = Projecte(
        titol=titol_net,
        mode=peticio.mode,
        estat="creat",
        glossari_json=glossari_json,
    )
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


@enrutador.put("/{projecte_id}/glossari")
def actualitzar_glossari(
    projecte_id: str,
    peticio: PeticioGlossari,
    bd: Session = Depends(obtenir_bd),
):
    """Actualitza el glossari del projecte i el reaplica als segments ja transcrits."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)
    projecte.glossari_json = json.dumps(peticio.glossari, ensure_ascii=False)

    segments_actualitzats = 0
    if projecte.resultat_json:
        resultat = json.loads(projecte.resultat_json)
        segments = resultat.get("segments", []) if isinstance(resultat, dict) else resultat
        for segment in segments:
            if isinstance(segment, dict) and "text" in segment:
                segment["text"] = aplicar_glossari(segment["text"], peticio.glossari)
                segments_actualitzats += 1
        projecte.resultat_json = json.dumps(resultat, ensure_ascii=False)

    bd.commit()
    return {
        "glossari": peticio.glossari,
        "segments_actualitzats": segments_actualitzats,
    }


@enrutador.get("/{projecte_id}/segments")
def obtenir_segments(
    projecte_id: str,
    bd: Session = Depends(obtenir_bd),
):
    """Retorna els segments processats si ja estan llestos o les dades de prova mentre tant."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)

    if projecte.estat == "llest" and projecte.resultat_json:
        resultat = json.loads(projecte.resultat_json)
        if isinstance(resultat, dict) and "segments" in resultat:
            return resultat["segments"]
        return resultat

    return []


@enrutador.get("/{projecte_id}/audio")
def obtenir_audio(projecte_id: str, bd: Session = Depends(obtenir_bd)):
    """Serveix l'àudio original perquè es pugui reproduir al navegador."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)
    if not projecte.ruta_fitxer or not Path(projecte.ruta_fitxer).is_file():
        raise HTTPException(status_code=404, detail="No s'ha trobat l'àudio del projecte.")
    return FileResponse(
        projecte.ruta_fitxer,
        filename=Path(projecte.ruta_fitxer).name,
        content_disposition_type="inline",
    )


@enrutador.patch("/{projecte_id}/segments/{segment_id}")
def editar_segment(
    projecte_id: str,
    segment_id: int,
    peticio: PeticioEditarSegment,
    bd: Session = Depends(obtenir_bd),
):
    """Desa els canvis d'un segment dins del resultat persistent del projecte."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)
    if projecte.estat != "llest" or not projecte.resultat_json:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El projecte encara no té segments editables.",
        )

    camps = peticio.model_dump(exclude_unset=True)
    if not camps:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Indica com a mínim un camp per actualitzar.",
        )

    resultat = json.loads(projecte.resultat_json)
    segments = resultat.get("segments", []) if isinstance(resultat, dict) else resultat
    segment = next(
        (element for element in segments if str(element.get("id")) == str(segment_id)),
        None,
    )
    if segment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No s'ha trobat el segment sol·licitat.",
        )

    segment.update(camps)
    segment["editat"] = True
    segment["dubte"] = None
    projecte.resultat_json = json.dumps(resultat, ensure_ascii=False)
    bd.commit()
    return segment


def _sanititzar_nom_fitxer(titol: str) -> str:
    """Converteix el títol d'un projecte en un nom de fitxer segur sense accents."""
    sense_accents = (
        unicodedata.normalize("NFKD", titol or "")
        .encode("ascii", "ignore")
        .decode("ascii")
    )
    net = re.sub(r"[^a-zA-Z0-9_-]+", "_", sense_accents).strip("_").lower()
    return net or "subtitols"


def _exportar_subtitols(
    projecte_id: str,
    format_sortida: Literal["srt", "vtt"],
    bd: Session,
) -> Response:
    """Genera la resposta descarregable SRT o VTT per a un projecte completat."""
    projecte = _obtenir_projecte_o_404(bd, projecte_id)
    if projecte.estat != "llest" or not projecte.resultat_json:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El projecte encara no té una transcripció disponible per exportar.",
        )

    resultat = json.loads(projecte.resultat_json)
    if format_sortida == "srt":
        contingut = generar_srt(resultat)
        tipus_media = "application/x-subrip; charset=utf-8"
    else:
        contingut = generar_vtt(resultat)
        tipus_media = "text/vtt; charset=utf-8"

    nom_fitxer = f"{_sanititzar_nom_fitxer(projecte.titol)}.{format_sortida}"
    return Response(
        content=contingut.encode("utf-8"),
        media_type=tipus_media,
        headers={"Content-Disposition": f'attachment; filename="{nom_fitxer}"'},
    )


@enrutador.get("/{projecte_id}/exportar/srt")
def exportar_srt(
    projecte_id: str,
    bd: Session = Depends(obtenir_bd),
):
    """Exporta els subtítols d'un projecte en format SRT."""
    return _exportar_subtitols(projecte_id, "srt", bd)


@enrutador.get("/{projecte_id}/exportar/vtt")
def exportar_vtt(
    projecte_id: str,
    bd: Session = Depends(obtenir_bd),
):
    """Exporta els subtítols d'un projecte en format WebVTT."""
    return _exportar_subtitols(projecte_id, "vtt", bd)
