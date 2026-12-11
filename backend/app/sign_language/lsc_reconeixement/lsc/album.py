"""Àlbum en memòria: tots els exemples gravats, que es poden anar ampliant en directe.

És el que fa servir l'estudi per gravar i provar sense passar per entrenar.py:
cada presa nova s'hi afegeix al moment i el classificador es refà sol.
"""
from pathlib import Path

import numpy as np

from . import config
from .classificador import Classificador, carregar_carpeta, preparar
from .variacions import afegir_mirall, ampliar_album, quins_mirall


class Album:
    """Exemples preparats (32 x 150) amb la glosa i la persona de cadascun."""

    def __init__(self, exemples=None, glosses=None, persones=None, esquerrans=()):
        """esquerrans: identificadors de les persones amb la mà esquerra dominant (s'emmirallen)."""
        buit = np.zeros((0, config.LLARGADA_SIGNE, config.MIDA_FOTOGRAMA), np.float32)
        self.exemples = buit if exemples is None or len(exemples) == 0 else np.asarray(exemples)
        self.glosses = np.asarray(glosses if glosses is not None else [], dtype=str)
        self.persones = np.asarray(persones if persones is not None else [], dtype=str)
        self.esquerrans = set(esquerrans)
        self._classificadors = {}  # memòria cau: variacions -> Classificador

    @classmethod
    def des_de_carpeta(cls, carpeta, esquerrans=()):
        """Llegeix carpeta/<GLOSA>/<persona>_<n>.np[yz]. Si la carpeta no existeix, l'àlbum queda buit."""
        if not Path(carpeta).is_dir():
            return cls(esquerrans=esquerrans)
        return cls(*carregar_carpeta(carpeta), esquerrans=esquerrans)

    @classmethod
    def des_de_magatzem(cls, magatzem):
        """L'àlbum amb totes les preses del magatzem (dades/punts), sabent qui és esquerrà."""
        esquerrans = [p.id for p in magatzem.persones() if p.ma_dominant == "esquerra"]
        return cls.des_de_carpeta(magatzem.punts, esquerrans)

    def amb_mirall(self, exemples=None, glosses=None, persones=None):
        """Exemples, glosses i persones amb les còpies emmirallades afegides al final.

        S'emmirallen les preses de les persones esquerranes (o totes, si config.VARIACIO_MIRALL).
        Per defecte, de tot l'àlbum; també es pot passar una part (per a l'avaluació).
        """
        exemples = self.exemples if exemples is None else exemples
        glosses = self.glosses if glosses is None else glosses
        persones = self.persones if persones is None else persones
        exemples, glosses, originals = afegir_mirall(exemples, glosses, quins_mirall(persones, self.esquerrans))
        return exemples, glosses, np.concatenate([persones, persones[originals]])

    def __len__(self):
        return len(self.exemples)

    def afegir(self, punts, glosa, persona):
        """Afegeix una gravació (fotogrames, 150). Retorna la posició on ha quedat."""
        self.exemples = np.concatenate([self.exemples, preparar(punts)[None].astype(self.exemples.dtype)])
        self.glosses = np.append(self.glosses, glosa)
        self.persones = np.append(self.persones, persona)
        self._classificadors.clear()
        return len(self) - 1

    def treure(self, posicio):
        """Treu l'exemple d'aquesta posició (per exemple, una presa esborrada)."""
        self.exemples = np.delete(self.exemples, posicio, axis=0)
        self.glosses = np.delete(self.glosses, posicio)
        self.persones = np.delete(self.persones, posicio)
        self._classificadors.clear()

    def treure_ultima(self, glosa, persona):
        """Treu l'últim exemple d'aquest signe i persona (si n'hi ha). Retorna si n'ha tret algun."""
        posicions = np.flatnonzero((self.glosses == glosa) & (self.persones == persona))
        if len(posicions) == 0:
            return False
        self.treure(posicions[-1])
        return True

    def netejar_classificadors(self):
        """Oblida els classificadors calculats (per exemple, si han canviat els pesos)."""
        self._classificadors.clear()

    def classificador(self, variacions=0):
        """Classificador amb tots els exemples (i còpies variades). Es reaprofita si no hi ha canvis."""
        if variacions not in self._classificadors:
            exemples, glosses, persones = self.amb_mirall()
            # Les persones són les dels originals (i els miralls): les variacions van al final
            self._classificadors[variacions] = Classificador(*ampliar_album(exemples, glosses, variacions), persones)
        return self._classificadors[variacions]
