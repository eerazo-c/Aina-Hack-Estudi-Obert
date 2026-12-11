"""Expose l'estat i el reconeixement local de signes LSC a través de FastAPI."""
import tempfile
from pathlib import Path

import cv2
from fastapi import APIRouter, File, HTTPException, UploadFile

from .configuracio import CODI_LLENGUA, NOM_LLENGUA, RUTA_CRUES, RUTA_MODELS
from .entrenament import compta_mostres
from .prediccio import ReconeixedorLSC
from .processament import EXTENSIONS_VIDEO, carrega_vocabulari

router = APIRouter(prefix="/api/signa", tags=["signa"])


def _vocabulari_disponible():
    """Retorna el vocabulari o respon 503 amb un missatge clar si encara no hi és."""
    try:
        return carrega_vocabulari()
    except ValueError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.get("/vocabulari")
def consulta_vocabulari():
    """Retorna el vocabulari LSC configurat per consultar-lo des de Swagger o la interfície."""
    vocabulari = _vocabulari_disponible()
    return {
        "codi_llengua": CODI_LLENGUA,
        "nom_llengua": NOM_LLENGUA,
        "signes": [{"id": identificador, "text": text}
                   for identificador, text in vocabulari.items()],
    }


@router.get("/estat")
def estat_signa():
    """Informa del recompte de clips, el processament i la disponibilitat del model."""
    vocabulari = _vocabulari_disponible()
    gravacions = {etiqueta: sum(1 for ruta in (RUTA_CRUES / etiqueta).iterdir()
                                if ruta.is_file() and ruta.suffix.lower() in EXTENSIONS_VIDEO)
                  if (RUTA_CRUES / etiqueta).is_dir() else 0 for etiqueta in vocabulari}
    processades = compta_mostres(vocabulari=vocabulari)
    model_disponible = (RUTA_MODELS / "model_lsc.npz").exists() and (RUTA_MODELS / "vocabulari.json").exists()
    return {
        "codi_llengua": CODI_LLENGUA,
        "nom_llengua": NOM_LLENGUA,
        "estat": "llest" if model_disponible else "sense_model",
        "model_disponible": model_disponible,
        "gravacions_per_signe": gravacions,
        "gravacions_processades_per_signe": processades,
    }


@router.post("/prediccions")
def prediu_signe(fitxer: UploadFile = File(...)):
    """Reconeix els signes segmentats d'un vídeo pujat, sense cridar serveis LLM."""
    extensio = Path(fitxer.filename or "").suffix.lower()
    if extensio not in EXTENSIONS_VIDEO:
        raise HTTPException(status_code=400, detail="Format de vídeo no vàlid. Utilitza MP4, MOV, AVI o MKV.")
    try:
        reconeixedor = ReconeixedorLSC()
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    ruta_temporal = None
    try:
        with tempfile.NamedTemporaryFile(suffix=extensio, delete=False) as temporal:
            ruta_temporal = Path(temporal.name)
            temporal.write(fitxer.file.read())
        return reconeixedor.prediu_video(ruta_temporal)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except (OSError, RuntimeError, cv2.error) as error:
        raise HTTPException(status_code=503, detail=f"No s'ha pogut processar el vídeo localment: {error}") from error
    finally:
        if ruta_temporal:
            ruta_temporal.unlink(missing_ok=True)
        fitxer.file.close()
