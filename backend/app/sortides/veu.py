# Genera la veu del projecte amb Matxa a partir del text dels segments.
# La variant triada decideix la veu: si el servei en té per a aquella variant
# (MATXA_VEU_BALEAR, MATXA_VEU_VALENCIA…) s'usa aquell; si no, la veu per defecte.

import os
from pathlib import Path

from app.clients import matxa

NOM_FITXER = "veu.mp3"

# Matxa té 8 veus (0-7) repartides entre els quatre dialectes. L'ordre no és públic:
# aquestes són les que fa servir el projecte per defecte i es poden canviar per entorn
# amb MATXA_VEU_CENTRAL, MATXA_VEU_BALEAR, MATXA_VEU_NORD_OCCIDENTAL i MATXA_VEU_VALENCIA.
# (Per triar-les, `python -m app.clients.matxa --mostra-veus /app/data` i escoltar.)
VEUS_PER_VARIANT = {
    "central": "0",
    "balear": "2",
    "nord-occidental": "4",
    "valencia": "6",
}


NOMS_VARIANT = {
    "central": "Central",
    "balear": "Balear",
    "nord-occidental": "Nord-occidental",
    "valencia": "Valencià",
}


def _veu_per_variant(variant: str | None, veu: str | None = None) -> str | None:
    """Veu concreta per a una variant del català (o la que arriba, o la per defecte)."""
    if veu:
        return veu
    if not variant:
        return None
    nom = variant.upper().replace("-", "_")
    propia = os.getenv(f"MATXA_VEU_{nom}", "").strip()
    return propia or VEUS_PER_VARIANT.get(variant)


def llista_veus() -> list[dict]:
    """Veus que ofereix el producte, una per variant, amb el format de GET /api/veus.

    `mostra_url` queda buit mentre no hi hagi mostres gravades: el selector del
    frontend no les necessita per triar.
    """
    veus = []
    for variant in VEUS_PER_VARIANT:
        identificador = _veu_per_variant(variant)
        veus.append(
            {
                "id": identificador,
                "nom": f"Veu {identificador} · {NOMS_VARIANT[variant]}",
                "variant": variant,
                "mostra_url": None,
            }
        )
    return veus


def text_per_llegir(segments) -> str:
    """Uneix el text que ha de llegir la veu: `text_veu` si hi és, si no `text`."""
    trossos = []
    for segment in segments:
        tros = (segment.get("text_veu") or segment.get("text") or "").strip()
        if tros:
            trossos.append(tros)
    return " ".join(trossos)


def genera_veu(segments, carpeta, variant: str | None = None, veu: str | None = None,
               nom_fitxer: str = NOM_FITXER) -> Path:
    """Escriu l'àudio a `carpeta` i el retorna. Llança ValueError si no es pot."""
    text = text_per_llegir(segments)
    if not text:
        raise ValueError("No hi ha text als segments per generar la veu.")

    audio = matxa.sintetitza(text, _veu_per_variant(variant, veu), variant)
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / nom_fitxer
    ruta.write_bytes(audio)
    return ruta
