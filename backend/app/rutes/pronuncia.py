# Ruta POST /api/pronuncia: com ha de llegir la veu cada frase (números, dates…).
# És independent del projecte perquè l'editor de frases encara no l'ha creat.

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.processos.llenguatge_clar import MAXIM_CARACTERS
from app.processos.pronuncia import MAXIM_FRASES, pronunciar

enrutador = APIRouter(prefix="/api/pronuncia", tags=["pronuncia"])


class PeticioPronuncia(BaseModel):
    """Frases que es volen sentir llegides en veu alta."""

    frases: list[str] = Field(..., min_length=1, max_length=MAXIM_FRASES)


@enrutador.post("")
def obtenir_pronuncia(peticio: PeticioPronuncia) -> dict:
    """Retorna una versió per llegir en veu alta de cada frase o un error en català."""
    frases = [(frase or "").strip() for frase in peticio.frases]
    frases = [frase for frase in frases if frase]
    if not frases:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hi ha cap frase per pronunciar.",
        )
    if sum(len(frase) for frase in frases) > MAXIM_CARACTERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El text és massa llarg (màxim {MAXIM_CARACTERS} caràcters).",
        )

    try:
        return {"frases": pronunciar(frases)}
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error
