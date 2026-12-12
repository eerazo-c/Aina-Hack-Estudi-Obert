# Genera la veu del projecte amb Matxa a partir del text dels segments.
# La variant triada decideix la veu: si el servei en té per a aquella variant
# (MATXA_VEU_BALEAR, MATXA_VEU_VALENCIA…) s'usa aquell; si no, la veu per defecte.

import os
from pathlib import Path

from app.clients import matxa

NOM_FITXER = "veu.mp3"


def _veu_per_variant(variant: str | None, veu: str | None = None) -> str | None:
    """Veu concreta per a una variant del català (o la que arriba, o la per defecte)."""
    if veu:
        return veu
    if variant:
        nom = variant.upper().replace("-", "_")
        return os.getenv(f"MATXA_VEU_{nom}", "").strip() or None
    return None


def text_per_llegir(segments) -> str:
    """Uneix el text dels segments en un sol paràgraf per a la síntesi."""
    trossos = [(segment.get("text") or "").strip() for segment in segments]
    return " ".join(tros for tros in trossos if tros)


def genera_veu(segments, carpeta, variant: str | None = None, veu: str | None = None) -> Path:
    """Escriu `veu.mp3` a `carpeta` i el retorna. Llança ValueError si no es pot."""
    text = text_per_llegir(segments)
    if not text:
        raise ValueError("No hi ha text als segments per generar la veu.")

    audio = matxa.sintetitza(text, _veu_per_variant(variant, veu), variant)
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / NOM_FITXER
    ruta.write_bytes(audio)
    return ruta
