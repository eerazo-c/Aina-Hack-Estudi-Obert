# Serveix la Pàgina Oberta publicada (HTML estàtic) i els fitxers que reprodueix.
# No genera res: només llegeix el que va deixar el treballador a la carpeta pública.

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse, HTMLResponse

from app.dades import directori_publicat

enrutador = APIRouter(tags=["pagina"])

# Només se serveixen aquests noms: evita sortir de la carpeta del projecte.
FITXERS_PERMESOS = {
    "index.html",
    "subtitols.vtt",
    "subtitols.srt",
    "video.mp4",
    "veu.mp3",
    "lectura_facil.txt",
    "lectura_facil.mp3",
    "qr.svg",
}

TIPUS_MIME = {
    ".html": "text/html; charset=utf-8",
    ".vtt": "text/vtt; charset=utf-8",
    ".srt": "application/x-subrip; charset=utf-8",
    ".mp4": "video/mp4",
    ".mp3": "audio/mpeg",
    ".svg": "image/svg+xml",
    ".txt": "text/plain; charset=utf-8",
}

PAGINA_NO_PUBLICADA = """<!doctype html>
<html lang="ca">
<head><meta charset="utf-8"><title>Pàgina no publicada</title></head>
<body style="font-family: system-ui, sans-serif; margin: 2rem; line-height: 1.6;">
<h1>Aquesta pàgina encara no s'ha publicat</h1>
<p>Qui l'ha creada ha de prémer «Publica» al projecte perquè aparegui aquí.</p>
</body>
</html>
"""


@enrutador.get("/p/{projecte_id}", response_class=HTMLResponse)
def obte_pagina_oberta(projecte_id: str):
    """Retorna la Pàgina Oberta del projecte, o un 404 en català si no s'ha publicat."""
    ruta = directori_publicat(projecte_id) / "index.html"
    if not ruta.is_file():
        return HTMLResponse(status_code=status.HTTP_404_NOT_FOUND, content=PAGINA_NO_PUBLICADA)
    return FileResponse(ruta, media_type=TIPUS_MIME[".html"])


@enrutador.get("/p/{projecte_id}/{nom_fitxer}")
def obte_fitxer_publicat(projecte_id: str, nom_fitxer: str):
    """Retorna un fitxer de la pàgina publicada (subtítols, vídeo o QR)."""
    if nom_fitxer not in FITXERS_PERMESOS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aquest fitxer no forma part de la pàgina publicada.",
        )
    ruta = directori_publicat(projecte_id) / nom_fitxer
    if not ruta.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aquest fitxer no forma part de la pàgina publicada.",
        )
    return FileResponse(ruta, media_type=TIPUS_MIME.get(ruta.suffix, "application/octet-stream"))
