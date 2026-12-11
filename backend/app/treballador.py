# Cua de tasques amb Redis/RQ i treballador en segon pla per processar projectes.

import json
import os
import time

from redis import Redis
from rq import Queue

from app.dades import Projecte, SessioLocal, inicialitzar_bd
from app.processos.parla import processar_parla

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

        # Simulació de processament mentre s'integra el pipeline real d'AINA.
        time.sleep(3)

        segments = processar_parla(projecte.ruta_fitxer)
        projecte.resultat_json = json.dumps(segments, ensure_ascii=False)
        projecte.estat = "llest"
        bd.commit()
    except Exception as error:
        bd.rollback()
        projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
        if projecte is not None:
            projecte.estat = "error"
            projecte.missatge_error = f"Error en processar el projecte: {error}"
            bd.commit()
        raise
    finally:
        bd.close()
