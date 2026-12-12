# Cua de tasques amb Redis/RQ i treballador en segon pla per processar projectes.
# El treballador tria el processador pel mode: Parla amb Whisper, Signa amb el
# motor LSC i Escriu a partir del text. També genera les sortides quan es publica.

import json
import logging
import os

from redis import Redis
from rq import Queue

from app.dades import (
    Projecte,
    Segment,
    SessioLocal,
    desar_segments,
    inicialitzar_bd,
    segment_a_diccionari,
)
from app.processos.escriu import processar_escriu
from app.processos.signa import processar_signa
from app.processos.transcripcio import transcriure_audio
from app.sortides import publica_projecte

registre = logging.getLogger(__name__)

URL_REDIS_PER_DEFECTE = "redis://redis:6379/0"


def obtenir_url_redis() -> str:
    """Retorna l'URL de connexió a Redis configurat per entorn."""
    return os.getenv("REDIS_URL", URL_REDIS_PER_DEFECTE)


def obtenir_connexio_redis() -> Redis:
    """Obre una connexió amb el servidor Redis."""
    return Redis.from_url(obtenir_url_redis())


def obtenir_cua() -> Queue:
    """Retorna la cua per defecte d'RQ connectada a Redis."""
    return Queue(connection=obtenir_connexio_redis())


def processar_projecte(projecte_id: str) -> None:
    """Processa un projecte en segon pla i en desa els segments resultants a SQLite."""
    inicialitzar_bd()
    bd = SessioLocal()
    try:
        projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
        if projecte is None:
            raise ValueError(f"No s'ha trobat el projecte {projecte_id}")

        projecte.estat = "processant"
        projecte.missatge_error = None
        bd.commit()

        if projecte.mode == "signa":
            segments = processar_signa(projecte.ruta_fitxer)
        elif projecte.mode == "parla":
            if not projecte.ruta_fitxer:
                raise ValueError("El projecte no té cap fitxer d'àudio o vídeo associat.")
            glossari = json.loads(projecte.glossari_json) if projecte.glossari_json else None
            segments = transcriure_audio(projecte.ruta_fitxer, glossari=glossari)["segments"]
        elif projecte.mode == "escriu":
            segments = processar_escriu(projecte.ruta_fitxer)
        else:
            raise ValueError(f"El mode «{projecte.mode}» encara no es pot processar.")

        desar_segments(bd, projecte.id, segments)
        projecte.estat = "llest"
        bd.commit()
    except Exception as error:
        registre.exception("Error processant el projecte %s", projecte_id)
        bd.rollback()
        projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
        if projecte is not None:
            projecte.estat = "error"
            projecte.missatge_error = f"Error en processar el projecte: {error}"
            bd.commit()
        raise
    finally:
        bd.close()


def publicar_projecte(projecte_id: str, tipus: list[str], variant: str | None = None,
                      veu: str | None = None) -> None:
    """Genera les sortides demanades i la Pàgina Oberta del projecte en segon pla."""
    inicialitzar_bd()
    bd = SessioLocal()
    try:
        projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
        if projecte is None:
            raise ValueError(f"No s'ha trobat el projecte {projecte_id}")

        projecte.estat = "publicant"
        projecte.missatge_error = None
        bd.commit()

        segments = [
            segment_a_diccionari(segment)
            for segment in bd.query(Segment)
            .filter(Segment.projecte_id == projecte_id)
            .order_by(Segment.ordre)
            .all()
        ]
        generades, pendents = publica_projecte(bd, projecte, segments, tipus, variant, veu)
        if pendents:
            print(f"Sortides encara no connectades: {', '.join(pendents)}")
        print(f"Publicat {projecte_id}: {', '.join(generades)}")

        projecte.estat = "publicat"
        bd.commit()
    except Exception as error:
        bd.rollback()
        projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
        if projecte is not None:
            projecte.estat = "error"
            projecte.missatge_error = f"Error en publicar el projecte: {error}"
            bd.commit()
        raise
    finally:
        bd.close()
