# Cua de tasques amb Redis/RQ i treballador en segon pla per processar projectes.
# El treballador tria el processador pel mode del projecte (Parla o Signa).

import os

from redis import Redis
from rq import Queue

from app.dades import Projecte, SessioLocal, desar_segments, inicialitzar_bd
from app.processos.parla import processar_parla
from app.processos.signa import processar_signa

URL_REDIS_PER_DEFECTE = "redis://redis:6379/0"

# Un processador per mode d'entrada: el fitxer puja i en surten segments.
PROCESSADORS = {
    "parla": processar_parla,
    "signa": processar_signa,
}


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

        processador = PROCESSADORS.get(projecte.mode)
        if processador is None:
            raise ValueError(f"El mode «{projecte.mode}» encara no es pot processar.")

        segments = processador(projecte.ruta_fitxer)
        desar_segments(bd, projecte.id, segments)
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
