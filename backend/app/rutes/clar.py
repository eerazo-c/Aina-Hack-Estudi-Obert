# Ruta POST /api/clar: reescriu un text en llenguatge clar per al mode Escriu.
# És independent del projecte perquè la pantalla «Fes-ho més clar» passa abans
# que el projecte existeixi.

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.processos.llenguatge_clar import MAXIM_CARACTERS, clarificar

enrutador = APIRouter(prefix="/api/clar", tags=["clar"])


class PeticioClar(BaseModel):
    """Text que la persona vol veure reescrit en llenguatge clar."""

    text: str = Field(..., min_length=1)


@enrutador.post("")
def obtenir_clar(peticio: PeticioClar) -> dict:
    """Retorna el text en frases curtes o un error en català si el model falla."""
    text = peticio.text.strip()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El text no pot estar buit.",
        )
    if len(text) > MAXIM_CARACTERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "El text és massa llarg per fer-lo més clar "
                f"(màxim {MAXIM_CARACTERS} caràcters)."
            ),
        )

    try:
        return {"frases": clarificar(text)}
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error
