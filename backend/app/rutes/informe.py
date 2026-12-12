# Rutes de l'informe d'accessibilitat: consulta dels indicadors i «Arregla-ho».

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dades import Projecte, obtenir_bd
from app.informe import arregla_indicador, informe

enrutador = APIRouter(prefix="/api/projectes", tags=["informe"])


def _projecte_o_404(bd: Session, projecte_id: str) -> Projecte:
    projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
    if projecte is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No s'ha trobat el projecte sol·licitat.",
        )
    return projecte


@enrutador.get("/{projecte_id}/informe")
def obtenir_informe(projecte_id: str, bd: Session = Depends(obtenir_bd)):
    """Retorna els indicadors d'accessibilitat calculats del projecte."""
    _projecte_o_404(bd, projecte_id)
    return informe(bd, projecte_id)


@enrutador.post("/{projecte_id}/informe/{indicador}/arregla")
def arreglar(
    projecte_id: str,
    indicador: str,
    variant: str | None = None,
    veu: str | None = None,
    bd: Session = Depends(obtenir_bd),
):
    """Aplica l'arranjament automàtic de l'indicador (genera la sortida que falta)."""
    projecte = _projecte_o_404(bd, projecte_id)
    try:
        return arregla_indicador(bd, projecte, indicador, variant, veu)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
