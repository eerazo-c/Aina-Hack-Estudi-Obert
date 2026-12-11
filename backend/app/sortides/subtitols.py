# Generació de fitxers de subtítols (SRT i VTT) a partir dels segments.
# Stub per a la demo: genera fitxers funcionals amb els segments del projecte.

from pathlib import Path


def generar_srt(projecte_id: str, segments: list[dict]) -> str:
    """
    Genera un fitxer SRT amb els segments i el retorna com a string.
    Guarda el fitxer a dades/projectes/{id}/publicat/ subtitols.srt.
    """
    from .. import dades

    carpeta = dades.carpeta_projecte(projecte_id) / "publicat"
    carpeta.mkdir(parents=True, exist_ok=True)

    llines: list[str] = []
    for num, seg in enumerate(segments, start=1):
        inici = _temps_format(seg["inici"])
        fi = _temps_format(seg["fi"])
        llines.append(f"{num}\n{inici} --> {fi}\n{seg['text']}\n")

    contingut = "\n".join(llines)
    ruta_fitxer = carpeta / "subtitols.srt"
    ruta_fitxer.write_text(contingut, encoding="utf-8")

    dades.registrar_sortida(projecte_id, "srt", None, None, str(ruta_fitxer))
    return contingut


def generar_vtt(projecte_id: str, segments: list[dict]) -> str:
    """
    Genera un fitxer WebVTT amb els segments.
    Guarda el fitxer a dades/projectes/{id}/publicat/ subtitols.vtt.
    """
    from .. import dades

    carpeta = dades.carpeta_projecte(projecte_id) / "publicat"
    carpeta.mkdir(parents=True, exist_ok=True)

    llines = ["WEBVTT", ""]
    for num, seg in enumerate(segments, start=1):
        inici = _temps_format(seg["inici"])
        fi = _temps_format(seg["fi"])
        llines.append(f"{num}\n{inici} --> {fi}\n{seg['text']}\n")

    contingut = "\n".join(llines)
    ruta_fitxer = carpeta / "subtitols.vtt"
    ruta_fitxer.write_text(contingut, encoding="utf-8")

    dades.registrar_sortida(projecte_id, "vtt", None, None, str(ruta_fitxer))
    return contingut


def _temps_format(segons: float) -> str:
    """Converteix segons a format HH:MM:SS,mmm."""
    h = int(segons // 3600)
    m = int((segons % 3600) // 60)
    s = int(segons % 60)
    ms = int((segons * 1000) % 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"