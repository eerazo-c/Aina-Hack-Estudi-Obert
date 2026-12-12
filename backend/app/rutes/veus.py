# Ruta GET /api/veus: les veus de Matxa que el producte ofereix per variant.

from fastapi import APIRouter

from app.sortides.veu import llista_veus

enrutador = APIRouter(prefix="/api/veus", tags=["veus"])


@enrutador.get("")
def obtenir_veus() -> list[dict]:
    """Retorna les veus disponibles amb variant i mostra (contracte de l'API)."""
    return llista_veus()
