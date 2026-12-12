# Genera les sortides publicades d'un projecte (subtítols, vídeo, pàgina i QR)
# i les registra a la taula `sortides`. El que encara no està connectat (veu de
# Matxa, lectura fàcil d'Aina, vídeo amb subtítols cremats) es retorna com a
# pendent: no fa fallar la publicació i la pàgina es genera igualment.

import os
import shutil
from pathlib import Path

from app.clients import matxa
from app.dades import desar_sortida, directori_publicat
from app.processos.video import es_video
from app.sortides.lectura_facil import NOM_AUDIO as NOM_LECTURA_AUDIO
from app.sortides.lectura_facil import genera_lectura_facil
from app.sortides.pagina_oberta import genera_pagina_oberta
from app.sortides.subtitols import genera_srt, genera_vtt
from app.sortides.veu import NOM_FITXER as NOM_VEU
from app.sortides.veu import genera_veu
from app.sortides.video import cremar_subtitols

# URL on es publica: la fa servir el QR i l'enllaç de la pàgina.
URL_PUBLICA = os.getenv("URL_PUBLICA", "http://localhost:8000")

# Sortides que accepta el contracte de POST /publica.
TIPUS_PERMESOS = ("srt", "vtt", "video", "audio", "lectura_facil")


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

    # Vídeo (F06): si es demana, es cremen els subtítols a dins. Si no es pot
    # (sense ffmpeg o sense vídeo), es copia l'original perquè la Pàgina Oberta
    # el pugui reproduir amb la pista de subtítols al costat.
    #
    # Només els fitxers que són vídeo de debò: un MP3 o un WebM d'àudio no s'ha
    # de servir mai com a `video/mp4`, perquè el reproductor de la pàgina fallaria.
    nom_video = None
    pendents = []
    te_video_original = (
        bool(projecte.ruta_fitxer)
        and Path(projecte.ruta_fitxer).is_file()
        and es_video(projecte.ruta_fitxer)
    )
    if te_video_original:
        if "video" in tipus:
            try:
                ruta_vtt = carpeta / "subtitols.vtt"
                if not ruta_vtt.is_file():
                    ruta_vtt.write_text(genera_vtt(segments), encoding="utf-8")
                ruta_video = cremar_subtitols(projecte.ruta_fitxer, ruta_vtt, carpeta / "video.mp4")
                desar_sortida(bd, projecte.id, "video", ruta_video, variant, veu)
                generades.append("video")
            except ValueError as error:
                print(f"No s'ha pogut cremar els subtítols al vídeo: {error}")
                pendents.append("video")
                shutil.copyfile(projecte.ruta_fitxer, carpeta / "video.mp4")
        else:
            shutil.copyfile(projecte.ruta_fitxer, carpeta / "video.mp4")
        nom_video = "video.mp4"
    elif "video" in tipus:
        pendents.append("video")

    # Veu (F07): es genera amb Matxa si el servei està configurat; si no, queda pendent.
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

    # Lectura fàcil (F09): el text en frases curtes i, si hi ha veu, el seu àudio.
    frases_facils = None
    nom_lectura_audio = None
    if "lectura_facil" in tipus:
        try:
            ruta, frases_facils = genera_lectura_facil(segments, carpeta)
            desar_sortida(bd, projecte.id, "lectura_facil", ruta, variant, veu)
            generades.append("lectura_facil")
            if matxa.esta_configurat():
                try:
                    audio_facil = genera_veu([{"text": frase} for frase in frases_facils], carpeta,
                                             variant, veu, nom_fitxer=NOM_LECTURA_AUDIO)
                    nom_lectura_audio = audio_facil.name
                except ValueError as error:
                    print(f"No s'ha pogut generar l'àudio de la lectura fàcil: {error}")
        except ValueError as error:
            print(f"No s'ha pogut fer la lectura fàcil: {error}")
            pendents.append("lectura_facil")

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
        lectura_facil=frases_facils,
        lectura_facil_audio=nom_lectura_audio,
    )
    desar_sortida(bd, projecte.id, "pagina_oberta", ruta_index, variant, veu)
    generades.append("pagina_oberta")

    return generades, pendents
