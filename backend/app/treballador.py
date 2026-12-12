# Cua de tasques amb Redis/RQ i treballador en segon pla per processar projectes.

import json
import logging
import os

from redis import Redis
from rq import Queue

from app.dades import Projecte, SessioLocal, inicialitzar_bd
from app.processos.transcripcio import transcriure_audio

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

        if not projecte.ruta_fitxer:
            raise ValueError("El projecte no té cap fitxer d'àudio o vídeo associat.")

        glossari = json.loads(projecte.glossari_json) if projecte.glossari_json else None
        resultat = transcriure_audio(projecte.ruta_fitxer, glossari=glossari)
        projecte.resultat_json = json.dumps(resultat, ensure_ascii=False)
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
