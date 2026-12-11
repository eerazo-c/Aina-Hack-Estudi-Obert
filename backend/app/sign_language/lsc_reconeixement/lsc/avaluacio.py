"""Avaluació deixant fora, per torns, cada persona.

Per a cada persona: l'àlbum són les gravacions de les ALTRES persones i es prova
de reconèixer els signes d'aquesta. Així sabem com funcionarà amb algú nou.
La fan servir eines/avaluar.py i la tecla E de l'estudi.
"""
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .classificador import Classificador
from .variacions import afegir_mirall, ampliar_album, quins_mirall


@dataclass
class ResultatPersona:
    persona: str
    top1: float   # part de signes encertats a la primera (0-1)
    top3: float   # part de signes on l'encert és entre els 3 primers (0-1)
    mostres: int


@dataclass
class Avaluacio:
    per_persona: list     # un ResultatPersona per persona
    confusions: Counter   # (signe real, el que ha entès) -> vegades

    @property
    def top1(self):
        """Encert a la primera de totes les mostres juntes (0-1)."""
        return _mitjana(self.per_persona, "top1")

    @property
    def top3(self):
        return _mitjana(self.per_persona, "top3")

    def signes_confosos(self, quants=5):
        """Els signes reals que més es confonen (per marcar-los amb ⚠ a la llista)."""
        return [real for (real, _), _ in self.confusions.most_common(quants)]

    def linies(self, confusions=5):
        """Resum en text, una línia per element (per a la terminal o la pantalla)."""
        linies = [f"sense {r.persona}: top-1 {r.top1:.0%}, top-3 {r.top3:.0%} ({r.mostres} mostres)"
                  for r in self.per_persona]
        if self.confusions:
            linies.append("Confusions mes frequents (real -> entes):")
            linies += [f"  {real} -> {proposat}: {vegades}"
                       for (real, proposat), vegades in self.confusions.most_common(confusions)]
        return linies


def _mitjana(resultats, camp):
    total = sum(r.mostres for r in resultats)
    return sum(getattr(r, camp) * r.mostres for r in resultats) / total if total else 0.0


def avaluar(exemples, glosses, persones, variacions=0, progres=None, esquerrans=()):
    """Retorna una Avaluacio, o None si no hi ha gravacions d'almenys 2 persones.

    esquerrans: persones amb la mà esquerra dominant; les seves preses de l'àlbum s'emmirallen.
    progres(fetes, total) es crida després de cada persona (per a la barra de l'app).
    """
    exemples, glosses, persones = np.asarray(exemples), np.asarray(glosses), np.asarray(persones)
    llista_persones = sorted(set(persones))
    if len(llista_persones) < 2:
        return None

    resultats, confusions = [], Counter()
    for persona in llista_persones:
        album, prova = persones != persona, persones == persona
        # El mirall i les variacions només s'afegeixen a l'àlbum, mai a les mostres de prova
        entrenament, etiquetes, _ = afegir_mirall(exemples[album], glosses[album],
                                                  quins_mirall(persones[album], esquerrans))
        classificador = Classificador(*ampliar_album(entrenament, etiquetes, variacions))

        encerts_top1 = encerts_top3 = 0
        for exemple, glosa_real in zip(exemples[prova], glosses[prova]):
            candidats = [glosa for glosa, _ in classificador.top(exemple)]
            encerts_top1 += candidats[0] == glosa_real
            encerts_top3 += glosa_real in candidats
            if candidats[0] != glosa_real:
                confusions[(str(glosa_real), candidats[0])] += 1

        total = int(prova.sum())
        resultats.append(ResultatPersona(str(persona), encerts_top1 / total, encerts_top3 / total, total))
        if progres:
            progres(len(resultats), len(llista_persones))
    return Avaluacio(resultats, confusions)


def s_assembla_a_un_altre(classificador, punts, glosa):
    """Avís immediat en desar una presa: si s'assembla més a un altre signe, retorna quin.

    Només té sentit si l'àlbum ja té exemples d'aquest signe i d'algun altre;
    si no, retorna None (no hi ha amb què comparar).
    """
    glosses = set(map(str, classificador.glosses))
    if glosa not in glosses or len(glosses) < 2:
        return None
    millor = classificador.top(punts, k=1)[0][0]
    return None if millor == glosa else millor
