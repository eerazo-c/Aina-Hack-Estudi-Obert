# Rutes per a la gestió de projectes: crear, processar, segments i publicar.

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/projectes", tags=["projectes"])


class CreaProjecte(BaseModel):
    mode: str = Field(..., pattern="parla|signa|escriu")
    titol: str


class EditarSegment(BaseModel):
    text: str | None = None
    inici: float | None = None
    fi: float | None = None


class SigneTriar(BaseModel):
    triat: str


class PublicaSortides(BaseModel):
    sortides: list[str] = Field(..., min_length=1)
    variant: str | None = None
    veu: str | None = None


@router.post("", status_code=201)
def crea_projecte(dades: CreaProjecte):
    """Crea un projecte nou amb mode i títol."""
    import uuid
    from .. import dades as db

    id_projecte = uuid.uuid4().hex[:12]
    projecte = db.crear_projecte(id_projecte, dades.mode, dades.titol)
    if projecte is None:
        raise HTTPException(status_code=500, detail="No s'ha pogut crear el projecte.")
    return _projecte_to_dict(projecte)


@router.post("/{id_projecte}/fitxer")
def puja_fitxer(id_projecte: str, dades_req: dict):
    """Rep un fitxer. Per a la demo, processa amb el stub de parla."""
    from .. import processos, dades as db

    projecte = db.obtenir_projecte(id_projecte)
    if projecte is None:
        raise HTTPException(status_code=404, detail="Projecte no trobat.")

    db.actualitzar_projecte_estat(id_projecte, "processant")

    if projecte["mode"] == "parla":
        segments = processos.parla.processar_parla(id_projecte)
        db.actualitzar_projecte_estat(id_projecte, "llest")
        return {"estat": "llest", "passos": len(segments), "total_passos": len(segments)}

    db.actualitzar_projecte_estat(id_projecte, "llest")
    return {"estat": "llest", "passos": 0, "total_passos": 0}


@router.get("/{id_projecte}/estat")
def obtien_estat(id_projecte: str):
    """Retorna l'estat actual del projecte."""
    from .. import dades as db

    projecte = db.obtenir_projecte(id_projecte)
    if projecte is None:
        raise HTTPException(status_code=404, detail="Projecte no trobat.")
    return {"estat": projecte["estat"], "pas": 0, "total_passos": 1}


@router.get("/{id_projecte}/segments")
def obtien_segments(id_projecte: str):
    """Retorna els segments d'un projecte amb les seves signes."""
    from .. import dades as db

    if db.obtenir_projecte(id_projecte) is None:
        raise HTTPException(status_code=404, detail="Projecte no trobat.")

    segments = db.obtenir_segments(id_projecte)
    resultat = []
    for seg in segments:
        item = dict(seg)
        item["signes"] = db.obtenir_signes(seg["id"])
        resultat.append(item)
    return resultat


@router.patch("/{id_projecte}/segments/{id_segment}")
def edita_segment(id_projecte: str, id_segment: int, dades: EditarSegment):
    """Actualitza un segment (text, inici, fi)."""
    from .. import dades as db

    if db.obtenir_projecte(id_projecte) is None:
        raise HTTPException(status_code=404, detail="Projecte no trobat.")

    segment = db.obtenir_segment(id_segment)
    if segment is None:
        raise HTTPException(status_code=404, detail="Segment no trobat.")

    camps_actualitzables = {k: v for k, v in dades.model_dump().items() if v is not None and k in ("text", "inici", "fi")}

    if not camps_actualitzables:
        return dict(segment)

    resultat = db.actualitzar_segment(id_segment, **camps_actualitzables)
    return dict(resultat)


@router.patch("/{id_projecte}/signes/{id_signe}")
def edita_signe(id_projecte: str, id_signe: int, dades: SigneTriar):
    """Actualitza una signe amb la glosa triada."""
    from .. import dades as db

    if db.obtenir_projecte(id_projecte) is None:
        raise HTTPException(status_code=404, detail="Projecte no trobat.")

    resultat = db.actualitzar_signe(id_signe, dades.triat)
    if resultat is None:
        raise HTTPException(status_code=404, detail="Signe no trobat.")
    return dict(resultat)


@router.post("/{id_projecte}/publica")
def publica_projecte(id_projecte: str, body: PublicaSortides):
    """Publica el projecte generant les sortides sol·licitades."""
    from .. import dades as db
    from ..sortides import subtitols

    if db.obtenir_projecte(id_projecte) is None:
        raise HTTPException(status_code=404, detail="Projecte no trobat.")

    segments = db.obtenir_segments(id_projecte)

    for tipus in body.sortides:
        try:
            if tipus == "srt":
                subtitols.generar_srt(id_projecte, segments)
            elif tipus == "vtt":
                subtitols.generar_vtt(id_projecte, segments)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    db.actualitzar_projecte_estat(id_projecte, "publicat")
    return {"estat": "processant", "total_sortides": len(body.sortides)}


@router.get("/{id_projecte}/informe")
def obtien_informe(id_projecte: str):
    """Retorna l'informe de qualitat del projecte."""
    return []


@router.post("/{id_projecte}/informe/{indicador}/arregla")
def arregla_informe(id_projecte: str, indicador: str):
    """Intenta arreglar un indicador de l'informe."""
    return {"indicador": indicador, "arreglat": False, "motiu": "No implementat encara."}


def _projecte_to_dict(projecte):
    return {
        "id": projecte["id"],
        "mode": projecte["mode"],
        "titol": projecte["titol"],
        "creat_el": projecte["creat_el"],
        "estat": projecte["estat"],
        "ruta_origen": projecte["ruta_origen"],
    }