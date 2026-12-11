"""Presa de referència d'un signe i nota d'una presa nova (forma, ubicació i moviment).

Referència: de totes les preses d'un signe, la «més típica» (el medoide): la que té la
distància DTW mitjana més petita a les altres. Amb una sola presa, és aquella; amb cap,
no n'hi ha. Serveix per ensenyar l'esquelet abans de gravar i per comparar-hi cada presa.

Nota: una presa nova es compara amb la referència grup per grup (els de
caracteristiques.py). Cada distància es mira respecte a com de lluny són de la referència
les altres preses del mateix signe (percentils):
    fins al percentil PERCENTIL_MOLT_BE           -> «Molt bé»
    fins al percentil PERCENTIL_BE x MARGE_BE     -> «Bé»
    més enllà                                     -> «Diferent»
I en global (els tres grups junts), si passa del percentil 90 x MARGE_MOLT_DIFERENT,
la presa és «molt diferent» i es pregunta si es vol repetir.
Amb menys de MINIM_PRESES_NOTA preses no hi ha prou per comparar i no es posa nota.
"""
from dataclasses import dataclass

import numpy as np

from . import caracteristiques, config
from .classificador import distancia_dtw, preparar

NOMS_GRUPS = ("Forma", "Ubicació", "Moviment")
NIVELLS = ("Molt bé", "Bé", "Diferent")


@dataclass
class Nota:
    """Resultat de comparar una presa amb la referència."""
    grups: dict          # {"Forma": "Molt bé", "Ubicació": "Bé", "Moviment": "Diferent"}
    molt_diferent: bool  # en global, és molt diferent de les altres preses


def _per_grup(preparats):
    """Les característiques de cada grup per separat: [forma, ubicació, moviment]."""
    return [grup(np.asarray(preparats, np.float32)) for grup in caracteristiques.GRUPS]


def _nivell(distancia, distancies_altres):
    if distancia <= np.percentile(distancies_altres, config.PERCENTIL_MOLT_BE):
        return NIVELLS[0]
    if distancia <= np.percentile(distancies_altres, config.PERCENTIL_BE) * config.MARGE_BE:
        return NIVELLS[1]
    return NIVELLS[2]


def index_medoide(globals_):
    """Índex de la presa amb la distància DTW mitjana més petita a les altres."""
    n = len(globals_)
    if n <= 2:
        return 0  # amb una o dues preses, qualsevol (la primera)
    distancies = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            distancies[i, j] = distancies[j, i] = distancia_dtw(globals_[i], globals_[j])
    return int(np.argmin(distancies.sum(axis=1)))


class Referencia:
    """La presa de referència d'un signe i el que cal per posar nota a una presa nova."""

    def __init__(self, preses):
        """preses: llista de punts (fotogrames, 150) del mateix signe. Ha de tenir-ne almenys una."""
        preses = list(preses)[:config.MAXIM_PRESES_REFERENCIA]
        self.preparats = np.array([preparar(p) for p in preses], np.float32)
        self.escala = caracteristiques.escales(self.preparats)
        self.globals = caracteristiques.calcular(self.preparats, self.escala)
        self.grups = _per_grup(self.preparats)
        self.index = index_medoide(self.globals)
        # Com de lluny són les altres preses de la referència (global i per grup)
        altres = [i for i in range(len(preses)) if i != self.index]
        self.distancies_global = [distancia_dtw(self.globals[i], self.globals[self.index]) for i in altres]
        self.distancies_grups = [[distancia_dtw(g[i], g[self.index]) for i in altres] for g in self.grups]

    @property
    def punts(self):
        """La referència, preparada (LLARGADA_SIGNE fotogrames, 150): per dibuixar-la."""
        return self.preparats[self.index]

    @property
    def pot_posar_nota(self):
        return len(self.preparats) >= config.MINIM_PRESES_NOTA

    def nota(self, punts):
        """La Nota d'una presa nova (punts sense preparar), o None si no hi ha prou preses."""
        if not self.pot_posar_nota:
            return None
        preparat = preparar(punts)[None]
        grups = {}
        for nom, grup, referencia, altres in zip(NOMS_GRUPS, _per_grup(preparat), self.grups,
                                                 self.distancies_grups):
            grups[nom] = _nivell(distancia_dtw(grup[0], referencia[self.index]), altres)
        global_ = distancia_dtw(caracteristiques.calcular(preparat, self.escala)[0], self.globals[self.index])
        llindar = np.percentile(self.distancies_global, config.PERCENTIL_BE) * config.MARGE_MOLT_DIFERENT
        return Nota(grups, bool(global_ > llindar))


def referencia(preses):
    """La Referencia d'aquestes preses, o None si no n'hi ha cap."""
    preses = [p for p in preses if len(p)]
    return Referencia(preses) if preses else None
