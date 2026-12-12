# Processament d'àudio o vídeo parlat (Parla) cap a segments de text.
# Ara retorna segments fixos de prova ("Pa de pagès") fins que s'hi connecti el pipeline real.

import json
from pathlib import Path

RUTA_PROVA_PA_DE_PAGES = Path(__file__).resolve().parent / "pa_de_pages.json"


def obtenir_segments_prova() -> list[dict]:
    """Llegeix i retorna els segments fixos de demostració per a Pa de pagès."""
    with RUTA_PROVA_PA_DE_PAGES.open("r", encoding="utf-8") as fitxer:
        return json.load(fitxer)


def processar_parla(ruta_fitxer: str | None = None) -> list[dict]:
    """Genera els segments d'un fitxer en mode Parla (stub inicial sense crides a models)."""
    return obtenir_segments_prova()
