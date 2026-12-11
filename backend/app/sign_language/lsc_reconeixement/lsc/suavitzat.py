"""Mans més estables a la pantalla: suavitzat dels punts i memòria curta quan es perden.

MediaPipe fa que els punts tremolin una mica i, de tant en tant, perd una mà uns
fotogrames. Per dibuixar-les:
  - cada punt es suavitza amb una mitjana exponencial (SUAVITZAT_MANS: 0 = gens, 0,9 = molt);
  - si una mà es perd, es manté on era fins a MAXIM_FOTOGRAMES_PERDUDA fotogrames,
    cada cop més tènue.
Només afecta el dibuix: els punts que es desen són els de MediaPipe, sense tocar,
perquè siguin iguals que els que s'extreuen d'un vídeo per reconèixer-lo.
"""
from dataclasses import dataclass

import numpy as np

from . import config

DISTANCIA_MAXIMA = 0.15  # una mà nova a menys d'això (en part de la imatge) és la mateixa d'abans


@dataclass(eq=False)  # cada mà és ella mateixa: no es comparen els punts (són matrius)
class MaSeguida:
    punts: np.ndarray   # (21, 2) en coordenades de la imatge (0-1)
    perduda: int = 0    # fotogrames seguits sense veure-la

    @property
    def opacitat(self):
        """1 si es veu; baixa a poc a poc mentre està perduda."""
        return max(0.0, 1.0 - self.perduda / (config.MAXIM_FOTOGRAMES_PERDUDA + 1))


class SuavitzadorMans:

    def __init__(self, suavitzat=None, maxim_perduda=None):
        self.suavitzat = config.SUAVITZAT_MANS if suavitzat is None else suavitzat
        self.maxim_perduda = config.MAXIM_FOTOGRAMES_PERDUDA if maxim_perduda is None else maxim_perduda
        self.mans = []

    def actualitzar(self, mans_detectades):
        """mans_detectades: llista de matrius (21, 2). Retorna les MaSeguida per dibuixar."""
        noves = [np.asarray(m, np.float32) for m in mans_detectades]
        lliures = list(self.mans)
        resultat = []
        for punts in noves:
            # La mà seguida més propera (pel canell), si és prou a prop, és la mateixa
            propera = min(lliures, key=lambda m: np.linalg.norm(m.punts[0] - punts[0]), default=None)
            if propera is not None and np.linalg.norm(propera.punts[0] - punts[0]) < DISTANCIA_MAXIMA:
                lliures.remove(propera)
                propera.punts = self.suavitzat * propera.punts + (1 - self.suavitzat) * punts
                propera.perduda = 0
                resultat.append(propera)
            else:
                resultat.append(MaSeguida(punts))
        for perduda in lliures:  # no s'han vist en aquest fotograma
            perduda.perduda += 1
            if perduda.perduda <= self.maxim_perduda:
                resultat.append(perduda)
        self.mans = resultat
        return resultat
