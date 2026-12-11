"""Ajust automàtic: busca els pesos que donen més encert amb les gravacions que hi ha.

Prova totes les combinacions de config.VALORS_AJUST (per exemple 3 x 3 x 3 = 27) i,
per a cadascuna, fa l'avaluació deixant fora cada persona. Pot trigar uns minuts.
El millor resultat es pot desar a dades/config_ajustada.json, que config.py carrega sol.
"""
import itertools
import json
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from . import config
from .avaluacio import avaluar


@dataclass
class ResultatAjust:
    parametres: dict  # {"PES_FORMA": 0.5, ...}
    top1: float
    top3: float


@contextmanager
def amb_parametres(**valors):
    """Canvia uns paràmetres de config mentre dura el bloc i després els torna com eren."""
    abans = {nom: getattr(config, nom) for nom in valors}
    for nom, valor in valors.items():
        setattr(config, nom, valor)
    try:
        yield
    finally:
        for nom, valor in abans.items():
            setattr(config, nom, valor)


def combinacions(valors=None):
    """Totes les combinacions possibles: [{"PES_FORMA": 0.25, "PES_UBICACIO": 0.5, ...}, ...]."""
    valors = valors or config.VALORS_AJUST
    noms = list(valors)
    return [dict(zip(noms, combinacio)) for combinacio in itertools.product(*valors.values())]


def ajustar(exemples, glosses, persones, valors=None, progres=None, esquerrans=()):
    """Avalua cada combinació. Retorna la llista de ResultatAjust, la millor primer.

    progres(fetes, total) es crida després de cada combinació (per a la barra de l'app).
    Retorna [] si no hi ha gravacions d'almenys 2 persones.
    """
    totes = combinacions(valors)
    resultats = []
    for numero, parametres in enumerate(totes, start=1):
        with amb_parametres(**parametres):
            avaluacio = avaluar(exemples, glosses, persones, esquerrans=esquerrans)
        if avaluacio is None:
            return []
        resultats.append(ResultatAjust(parametres, avaluacio.top1, avaluacio.top3))
        if progres:
            progres(numero, len(totes))
    return sorted(resultats, key=lambda r: (r.top1, r.top3), reverse=True)


def ruta_ajust(carpeta_dades=config.CARPETA_DADES):
    return Path(carpeta_dades) / config.FITXER_AJUST


def desar_parametres(parametres, carpeta_dades=config.CARPETA_DADES):
    """Desa els paràmetres a dades/config_ajustada.json i els aplica ja (sense reiniciar)."""
    ruta = ruta_ajust(carpeta_dades)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(parametres, indent=2) + "\n", encoding="utf-8")
    for nom, valor in parametres.items():
        if nom in config.PARAMETRES_AJUSTABLES:
            setattr(config, nom, valor)


def parametres_actuals():
    """Els valors que s'estan fent servir ara mateix."""
    return {nom: getattr(config, nom) for nom in config.PARAMETRES_AJUSTABLES}
