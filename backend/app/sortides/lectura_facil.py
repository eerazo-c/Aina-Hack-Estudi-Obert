# Versió de lectura fàcil: el mateix text en frases curtes, una idea per frase.
# Es demana a l'API d'Aina (model generatiu en català); si no respon o no fa cas,
# es talla el text de manera determinista: la publicació no ha de fallar per això.

import re
from pathlib import Path

from app.clients import aina

MAXIM_PARAULES = 12
NOM_FITXER = "lectura_facil.txt"
NOM_AUDIO = "lectura_facil.mp3"

INSTRUCCIO = (
    "Reescriu aquest text en llenguatge clar per a lectura fàcil. "
    "Frases de com a màxim 12 paraules, una idea per frase, paraules senzilles, "
    "sense sigles ni incisos. Retorna només les frases, una per línia, sense numerar."
)


def frases_curtes(text: str, maxim: int = MAXIM_PARAULES) -> list[str]:
    """Tall determinista en frases curtes (quan el model no ajuda)."""
    text = " ".join((text or "").split())
    if not text:
        return []
    trossos = []
    for frase in re.split(r"(?<=[.!?;:])\s+", text):
        paraules = frase.split()
        if len(paraules) <= maxim:
            if frase.strip():
                trossos.append(frase.strip())
            continue
        # Massa llarga: es talla per les comes i, si cal, per paraules.
        tros = ""
        for part in re.split(r"(?<=,)\s+", frase):
            candidat = f"{tros} {part}".strip()
            if len(candidat.split()) > maxim and tros:
                trossos.append(tros.strip())
                tros = part.strip()
            else:
                tros = candidat
        if tros:
            trossos.append(tros.strip())
    return [tros for tros in trossos if tros]


def _neteja_linies(resposta: str) -> list[str]:
    """Treu numeració, guions i línies buides de la resposta del model."""
    frases = []
    for linia in (resposta or "").splitlines():
        net = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", linia).strip()
        if net:
            frases.append(net)
    return frases


def genera_lectura_facil(segments, carpeta) -> tuple[Path, list[str]]:
    """Escriu `lectura_facil.txt` i retorna (ruta, frases)."""
    text = " ".join((segment.get("text") or "").strip() for segment in segments).strip()
    if not text:
        raise ValueError("No hi ha text als segments per fer la lectura fàcil.")

    frases = None
    try:
        resposta = aina.chat([{"role": "user", "content": f"{INSTRUCCIO}\n\n{text}"}])
        frases = _neteja_linies(resposta)
        if not frases:
            print("La lectura fàcil: el model ha tornat buit; es talla el text directament.")
    except ValueError as error:
        print(f"La lectura fàcil: {error} Es talla el text directament.")
        frases = None
    if not frases:
        frases = frases_curtes(text)

    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / NOM_FITXER
    ruta.write_text("\n".join(frases) + "\n", encoding="utf-8")
    return ruta, frases
