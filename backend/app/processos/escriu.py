# Mode Escriu: el text de la persona es parteix en frases i es converteix en
# segments amb temps, com si fos una locució. És determinista: no crida models.

import re
from pathlib import Path

# Ritme de lectura còmode per calcular la durada de cada frase.
CARACTERS_PER_SEGON = 15.0
MINIM_SEGONS_PER_FRASE = 1.2
MAXIM_CARACTERS_PER_FRASE = 160


def _talla_frase_llarga(frase: str, maxim: int = MAXIM_CARACTERS_PER_FRASE) -> list[str]:
    """Parteix una frase massa llarga per espais sense deixar cap tros buit."""
    if len(frase) <= maxim:
        return [frase]

    trossos, resta = [], frase
    while len(resta) > maxim:
        tall = resta.rfind(" ", 0, maxim)
        if tall <= 0:
            tall = maxim
        trossos.append(resta[:tall].strip())
        resta = resta[tall:].strip()
    if resta:
        trossos.append(resta)
    return [tros for tros in trossos if tros]


def dividir_en_frases(text: str) -> list[str]:
    """Parteix el text per punt, interrogació, exclamació o salt de línia."""
    net = re.sub(r"[ \t]+", " ", (text or "")).strip()
    if not net:
        return []

    frases = []
    for tros in re.split(r"(?<=[.!?…])\s+|\n+", net):
        tros = tros.strip()
        if tros:
            frases.extend(_talla_frase_llarga(tros))
    return frases


def segments_del_text(text: str) -> list[dict]:
    """Converteix el text en segments amb ordre, inici, fi i dubte a null."""
    segments = []
    inici = 0.0
    for ordre, frase in enumerate(dividir_en_frases(text), start=1):
        durada = max(len(frase) / CARACTERS_PER_SEGON, MINIM_SEGONS_PER_FRASE)
        fi = round(inici + durada, 2)
        segments.append(
            {
                "id": ordre,
                "ordre": ordre,
                "inici": round(inici, 2),
                "fi": fi,
                "text": frase,
                "dubte": None,
                "editat": False,
            }
        )
        inici = fi
    return segments


def processar_escriu(ruta_fitxer: str | None = None) -> list[dict]:
    """Llegeix el text desat del projecte i en retorna els segments."""
    if not ruta_fitxer:
        raise ValueError("El projecte no té cap text per processar.")
    ruta = Path(ruta_fitxer)
    if not ruta.is_file():
        raise ValueError("No s'ha trobat el text del projecte al disc.")
    return segments_del_text(ruta.read_text(encoding="utf-8"))
