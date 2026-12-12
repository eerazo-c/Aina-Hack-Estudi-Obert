# Llenguatge clar (mode Escriu): reescriu un text en frases curtes amb el model
# de text de l'API d'Aina. El prompt és aquí perquè `clients/aina.py` només fa la
# crida HTTP i no ha de saber res del producte.

import json
import re

from app.clients import aina

MAXIM_CARACTERS = 6000

INSTRUCCIONS = (
    "Ets un editor de llenguatge clar en català. Reescriu el text de l'usuari "
    "amb frases curtes (màxim 12 paraules), una idea per frase, veu activa i "
    "sense paraules tècniques innecessàries. No inventis informació ni canviïs "
    "el sentit. Retorna només un objecte JSON amb aquesta forma: "
    '{"frases": ["primera frase", "segona frase"]}'
)


def _extreure_frases(resposta: str) -> list[str]:
    """Extreu les frases de la resposta del model, en JSON o en línies numerades."""
    net = (resposta or "").strip()
    if not net:
        return []

    # Els models de l'API de vegades embolcallen el JSON en un bloc de codi.
    net = re.sub(r"^```[a-zA-Z]*\s*", "", net)
    net = re.sub(r"\s*```$", "", net).strip()

    try:
        dades = json.loads(net)
    except json.JSONDecodeError:
        dades = None

    if isinstance(dades, dict):
        dades = dades.get("frases") or dades.get("sentences")
    if isinstance(dades, list):
        return [str(frase).strip() for frase in dades if str(frase).strip()]

    frases = []
    for linia in net.splitlines():
        # Treu pics i numeració («1.», «-», «•») de les llistes del model.
        linia = re.sub(r"^\s*(?:[-•*]|\d+[.)])\s*", "", linia).strip()
        if linia:
            frases.append(linia)
    return frases


def clarificar(text: str) -> list[str]:
    """Retorna el text en frases curtes. Llança ValueError si el model falla."""
    text = (text or "").strip()
    if not text:
        raise ValueError("No hi ha text per fer més clar.")
    if len(text) > MAXIM_CARACTERS:
        raise ValueError(
            f"El text és massa llarg per fer-lo més clar (màxim {MAXIM_CARACTERS} caràcters)."
        )

    resposta = aina.chat(
        [
            {"role": "system", "content": INSTRUCCIONS},
            {"role": "user", "content": text},
        ]
    )
    frases = _extreure_frases(resposta)
    if not frases:
        raise ValueError("El model no ha tornat cap frase que es pugui llegir.")
    return frases
