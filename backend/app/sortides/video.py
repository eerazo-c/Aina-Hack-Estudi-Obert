# Crema els subtítols (VTT) dins del vídeo original amb ffmpeg. És la sortida
# `video` de F06: el vídeo publicat ja porta els subtítols incorporats.

import shutil
import subprocess
from pathlib import Path

NOM_COMANDA = "ffmpeg"
TEMPS_MAXIM_S = 300


def tenim_ffmpeg() -> bool:
    """True si el servidor té ffmpeg (el Dockerfile l'instal·la)."""
    return shutil.which(NOM_COMANDA) is not None


def cremar_subtitols(ruta_video, ruta_subtitols, ruta_sortida) -> Path:
    """Escriu `ruta_sortida` amb els subtítols cremats. Llança ValueError en català.

    Els subtítols es passen com a nom relatiu i ffmpeg s'executa a la seva carpeta:
    així s'evita haver d'escapar els caràcters especials del filtre.
    """
    if not tenim_ffmpeg():
        raise ValueError("Falta ffmpeg al servidor: no podem cremar els subtítols al vídeo.")

    ruta_video = Path(ruta_video)
    ruta_subtitols = Path(ruta_subtitols)
    ruta_sortida = Path(ruta_sortida)
    if not ruta_video.is_file():
        raise ValueError("No s'ha trobat el vídeo original per cremar-hi els subtítols.")
    if not ruta_subtitols.is_file():
        raise ValueError("No s'ha trobat el fitxer de subtítols per cremar al vídeo.")

    ruta_sortida.parent.mkdir(parents=True, exist_ok=True)
    comanda = [
        NOM_COMANDA,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(ruta_video.resolve()),
        "-vf",
        f"subtitles={ruta_subtitols.name}",
        "-c:a",
        "copy",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(ruta_sortida.resolve()),
    ]

    try:
        resultat = subprocess.run(
            comanda,
            cwd=str(ruta_subtitols.parent),
            capture_output=True,
            text=True,
            timeout=TEMPS_MAXIM_S,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ValueError(f"No s'ha pogut cremar els subtítols: {error}") from error

    if resultat.returncode != 0:
        ultima_linia = (resultat.stderr or "").strip().splitlines()[-1:]
        detall = ultima_linia[0] if ultima_linia else "ffmpeg ha fallat."
        raise ValueError(f"No s'ha pogut cremar els subtítols al vídeo. {detall}")

    return ruta_sortida
