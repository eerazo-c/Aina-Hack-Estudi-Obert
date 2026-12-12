# Genera les sortides publicades d'un projecte (subtítols, vídeo, pàgina i QR)
# i les registra a la taula `sortides`. El que encara no està connectat (veu de
# Matxa, lectura fàcil d'Aina, vídeo amb subtítols cremats) es retorna com a
# pendent: no fa fallar la publicació i la pàgina es genera igualment.

import os
import shutil
from pathlib import Path

from app.clients import matxa
from app.dades import desar_sortida, directori_publicat
from app.sortides.pagina_oberta import genera_pagina_oberta
from app.sortides.subtitols import genera_srt, genera_vtt
from app.sortides.veu import NOM_FITXER as NOM_VEU
from app.sortides.veu import genera_veu

# URL on es publica: la fa servir el QR i l'enllaç de la pàgina.
URL_PUBLICA = os.getenv("URL_PUBLICA", "http://localhost:8000")

# Sortides que accepta el contracte de POST /publica.
TIPUS_PERMESOS = ("srt", "vtt", "video", "audio", "lectura_facil")

# Sortides que ja sabem generar (video cremat, veu i lectura fàcil, més endavant).
TIPUS_GENERATS = ("srt", "vtt")


def url_pagina_oberta(projecte_id: str) -> str:
    """URL pública de la Pàgina Oberta del projecte."""
    return f"{URL_PUBLICA.rstrip('/')}/p/{projecte_id}"


def publica_projecte(bd, projecte, segments, tipus, variant=None, veu=None):
    """Genera les sortides demanades i la Pàgina Oberta.

    Retorna (generades, pendents): què s'ha escrit de veritat i què encara no
    està connectat.
    """
    carpeta = directori_publicat(projecte.id)
    carpeta.mkdir(parents=True, exist_ok=True)
    generades, pendents = [], []

    if "srt" in tipus:
        ruta = carpeta / "subtitols.srt"
        ruta.write_text(genera_srt(segments), encoding="utf-8")
        desar_sortida(bd, projecte.id, "srt", ruta, variant)
        generades.append("srt")

    if "vtt" in tipus:
        ruta = carpeta / "subtitols.vtt"
        ruta.write_text(genera_vtt(segments), encoding="utf-8")
        desar_sortida(bd, projecte.id, "vtt", ruta, variant)
        generades.append("vtt")

    # El vídeo original es copia a la carpeta pública perquè la pàgina el pugui
    # reproduir amb la pista de subtítols al costat.
    nom_video = None
    if projecte.ruta_fitxer and Path(projecte.ruta_fitxer).is_file():
        shutil.copyfile(projecte.ruta_fitxer, carpeta / "video.mp4")
        nom_video = "video.mp4"

    # Veu (F07): es genera amb Matxa si el servei està configurat; si no, queda pendent.
    pendents = [sortida for sortida in ("video", "lectura_facil") if sortida in tipus]
    nom_veu = None
    if "audio" in tipus:
        if matxa.esta_configurat():
            try:
                ruta = genera_veu(segments, carpeta, variant, veu)
                desar_sortida(bd, projecte.id, "audio", ruta, variant, veu)
                generades.append("audio")
                nom_veu = NOM_VEU
            except ValueError as error:
                print(f"No s'ha pogut generar la veu: {error}")
                pendents.append("audio")
        else:
            pendents.append("audio")

    ruta_index = genera_pagina_oberta(
        carpeta,
        projecte.titol,
        segments,
        url_pagina_oberta(projecte.id),
        variant=variant,
        veu=veu,
        video=nom_video,
        subtitols="subtitols.vtt" if "vtt" in generades else None,
        audio=nom_veu,
    )
    desar_sortida(bd, projecte.id, "pagina_oberta", ruta_index, variant, veu)
    generades.append("pagina_oberta")

    return generades, pendents
