"""Preses gravades a mà (botó Comença / Para de l'estudi): retallar i validar.

Una presa és la llista de Fotograma(s) entre «Comença» (després del compte enrere)
i «Para». Abans de desar-la:
  - es treuen els fotogrames del principi i del final amb les mans en repòs o sense mans;
  - es comprova que sigui bona (durada mínima, mans visibles, espatlles ben detectades).
"""
from types import SimpleNamespace

import numpy as np

from . import config
from .segmentacio import mans_aixecades

# On és el nas dins de la fila (y), en amplades d'espatlla respecte al centre de les espatlles
Y_NAS = config.INICI_COS + config.PUNTS_COS.index(0) * config.COORDENADES + 1


def espatlles_estranyes(fila):
    """True si el cos es veu però les espatlles no quadren (el nas queda massa lluny o massa a prop).

    Passa quan la càmera és massa a prop i les espatlles surten del quadre: MediaPipe les
    endevina malament i tots els punts queden escalats de manera estranya.
    Si no es veu el cos (tot a 0), no es pot saber i retorna False.
    """
    if not np.any(fila[config.INICI_COS:]):
        return False
    minim, maxim = config.RANG_NAS_ESPATLLES
    return not minim <= -fila[Y_NAS] <= maxim


def part_espatlles_estranyes(files):
    """Part dels fotogrames (0-1) amb les espatlles estranyes."""
    files = np.asarray(files)
    return float(np.mean([espatlles_estranyes(f) for f in files])) if len(files) else 0.0


def retallar_repos(fotogrames):
    """Treu els fotogrames del principi i del final on les mans no signen
    (no es veuen o són avall, en repòs). Així totes les preses comencen i acaben igual."""
    signant = [i for i, f in enumerate(fotogrames) if mans_aixecades(f.fila, f.hi_ha_mans)]
    if not signant:
        return []
    return fotogrames[signant[0]:signant[-1] + 1]


def motiu_descart(fotogrames, fps=config.FPS_CAMERA):
    """Per què s'ha de descartar una presa ja retallada (text curt), o None si és bona."""
    if not fotogrames:
        return "No s'ha vist cap signe"
    durada = len(fotogrames) / fps
    if durada < config.DURADA_MINIMA_PRESA_S:
        return "Massa curta"
    # Massa llarga no és motiu de descart: la gravació es talla a DURADA_MAXIMA_PRESA_S i
    # es desa com a dubtosa (vegeu Estudi._acabar)
    if np.mean([f.hi_ha_mans for f in fotogrames]) < config.MINIM_MANS_VISIBLES:
        return "No es veuen bé les mans"
    if part_espatlles_estranyes([f.fila for f in fotogrames]) > config.MAXIM_ESPATLLES_ESTRANYES:
        return "No es veuen bé les espatlles"
    return None


def qualitat(files):
    """Per a una presa ja desada (punts): None si sembla bona, o el motiu del dubte.

    És el mateix control que en gravar-la, per marcar les dubtoses a Revisa.
    """
    files = np.asarray(files)
    if len(files) == 0:
        return "Buida"
    mans = np.any(files[:, :config.INICI_COS] != 0, axis=1)
    return motiu_descart(retallar_repos([SimpleNamespace(fila=f, hi_ha_mans=m) for f, m in zip(files, mans)]))
