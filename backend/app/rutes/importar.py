# Ruta POST /api/importar: converteix un document (.txt, .docx, .odt) en text
# per al mode Escriu. El PDF queda fora fins que l'equip aprovi la dependència.

from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.processos.documents import EXTENSIONS_PERMESES, text_del_fitxer

enrutador = APIRouter(prefix="/api/importar", tags=["importar"])

MAXIM_FITXER = 5 * 1024 * 1024


@enrutador.post("")
async def importar_document(fitxer: UploadFile = File(...)) -> dict:
    """Retorna el text del document pujat o un 400 en català si no es pot llegir."""
    nom = Path(fitxer.filename or "").name
    if Path(nom).suffix.lower() not in EXTENSIONS_PERMESES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format no suportat: puja un .txt, .docx, .odt o .pdf.",
        )

    contingut = await fitxer.read()
    await fitxer.close()

    if len(contingut) > MAXIM_FITXER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El fitxer és massa gran (màxim 5 MB).",
        )
    if not contingut:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El fitxer és buit.",
        )

    try:
        return {"text": text_del_fitxer(nom, contingut)}
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
