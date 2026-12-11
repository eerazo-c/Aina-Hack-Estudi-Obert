"""Pas 3: decidir quin signe és comparant-lo amb les gravacions de referència.

Com funciona (k veïns més propers amb DTW):
  - L'"àlbum" són totes les gravacions de cada signe (no hi ha entrenament).
  - Per reconèixer un signe nou, el comparem amb cada gravació de l'àlbum.
  - No es comparen els punts tal qual, sinó tres característiques de cada mà:
    forma, ubicació i moviment (vegeu caracteristiques.py).
  - La comparació fa servir DTW (Dynamic Time Warping): alinea els dos gestos
    encara que un sigui més ràpid que l'altre i suma com de diferents són.
  - Els signes amb la distància més petita són els més probables.

El DTW és lent, així que primer es fa un filtre ràpid (distància directa,
sense alinear) i només es compara amb DTW contra els CANDIDATS_PREFILTRE
exemples més semblants.

«No ho sé»: si fins i tot el signe més semblant és lluny, el signe segurament no
és de la llista. El llindar es calcula amb l'àlbum mateix: per a cada presa, la
distància a la presa més semblant del mateix signe d'una altra persona; el llindar
és el percentil PERCENTIL_NO_HO_SE d'aquestes distàncies per MARGE_NO_HO_SE.
Es desa amb el model.
"""
from pathlib import Path

import numpy as np

from . import caracteristiques, config
from .variacions import ampliar_album


def preparar(punts):
    """Deixa un signe a punt per comparar: (fotogrames, 150) -> (32, 150).

    1. Retalla els fotogrames del principi i del final on no hi ha cap mà.
    2. Si una mà desapareix uns fotogrames, hi repeteix l'última posició coneguda.
    3. Redimensiona el signe a LLARGADA_SIGNE fotogrames.
    """
    punts = np.array(punts, np.float32)

    # 1. Retallar extrems sense mans
    zona_mans = slice(0, config.INICI_COS)
    amb_mans = np.flatnonzero(np.abs(punts[:, zona_mans]).sum(axis=1) > 0)
    if len(amb_mans) > 0:
        punts = punts[amb_mans[0]:amb_mans[-1] + 1]

    # 2. Omplir forats de cada mà
    for inici in (config.INICI_MA_DRETA, config.INICI_MA_ESQUERRA):
        ma = slice(inici, inici + config.MIDA_MA)
        for t in range(1, len(punts)):
            if not punts[t, ma].any():
                punts[t, ma] = punts[t - 1, ma]

    # 3. Redimensionar en el temps (interpolació lineal de cada columna)
    temps_original = np.arange(len(punts))
    temps_nou = np.linspace(0, len(punts) - 1, config.LLARGADA_SIGNE)
    columnes = [np.interp(temps_nou, temps_original, punts[:, c]) for c in range(punts.shape[1])]
    return np.stack(columnes, axis=1)


def distancia_dtw(a, b, banda=None):
    """Distància DTW entre dos signes (preparats o ja en característiques).

    Com més petita, més s'assemblen.

    cost[i, j] = cost mínim d'alinear els primers i fotogrames d'`a` amb els
    primers j de `b`. La banda limita quant es pot avançar un respecte a l'altre.
    """
    banda = config.BANDA_DTW if banda is None else banda  # es llegeix ara: l'ajust la pot canviar
    n = len(a)
    diferencia = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)  # fotograma contra fotograma
    cost = np.full((n + 1, n + 1), np.inf)
    cost[0, 0] = 0
    for i in range(1, n + 1):
        for j in range(max(1, i - banda), min(n, i + banda) + 1):
            millor_cami = min(cost[i - 1, j], cost[i, j - 1], cost[i - 1, j - 1])
            cost[i, j] = diferencia[i - 1, j - 1] + millor_cami
    return cost[n, n]


class Classificador:
    """Àlbum de signes de referència i cerca dels més semblants."""

    def __init__(self, exemples, glosses, persones=None, llindar=None):
        """persones: la persona de cada un dels PRIMERS exemples (els originals, abans de les
        còpies variades). Serveix per calcular el llindar del «no ho sé»; és opcional.
        llindar: el del «no ho sé», si ja se sap (en carregar un model)."""
        self.exemples = np.asarray(exemples)  # (n, 32, 150), ja preparats
        self.glosses = np.asarray(glosses)    # (n,), la glosa de cada exemple
        self.persones = None if persones is None else np.asarray(persones)
        self._llindar = llindar
        # Normalització per grup (config.NORMALITZAR_GRUPS): la dispersió de cada grup a l'àlbum
        self.escala = caracteristiques.escales(self.exemples) if config.NORMALITZAR_GRUPS and len(self.exemples) else None
        # El que es compara de veritat: forma, ubicació i moviment (n, 32, característiques)
        self.caracteristiques = caracteristiques.calcular(self.exemples, self.escala)

    # --- Crear, desar i carregar ---

    @classmethod
    def des_de_carpeta(cls, carpeta, variacions=0):
        """Llegeix carpeta/<GLOSA>/<persona>_<n>.npy (la sortida d'eines/extreure.py).

        variacions: quantes còpies variades s'afegeixen de cada gravació (vegeu variacions.py).
        """
        exemples, glosses, _ = carregar_carpeta(carpeta)
        return cls(*ampliar_album(exemples, glosses, variacions))

    def desar(self, ruta):
        np.savez(ruta, exemples=self.exemples, glosses=self.glosses, llindar=self.llindar)

    @classmethod
    def carregar(cls, ruta):
        dades = np.load(ruta)
        llindar = float(dades["llindar"]) if "llindar" in dades.files else None  # els models antics no en tenen
        return cls(dades["exemples"], dades["glosses"], llindar=llindar)

    # --- «No ho sé» ---

    @property
    def llindar(self):
        """Distància a partir de la qual el signe no es reconeix (infinit si no es pot calcular)."""
        if self._llindar is None:
            self._llindar = self._calcular_llindar()
        return self._llindar

    def no_reconegut(self, distancia):
        return distancia > self.llindar

    def _calcular_llindar(self):
        originals = len(self.persones) if self.persones is not None else len(self.exemples)
        persones = self.persones if self.persones is not None else np.zeros(originals, int)
        glosses = self.glosses[:originals]
        triats = np.random.default_rng(0).permutation(originals)[:config.MOSTRES_LLINDAR]
        distancies = []
        for i in triats:
            mateix_signe = (glosses == glosses[i]) & (np.arange(originals) != i)
            altres_persones = mateix_signe & (persones != persones[i])
            veins = np.flatnonzero(altres_persones if altres_persones.any() else mateix_signe)
            if len(veins) == 0:
                continue
            # Els 3 més semblants amb la distància ràpida i, d'aquests, el millor amb DTW
            directa = np.linalg.norm(self.caracteristiques[veins] - self.caracteristiques[i], axis=2).sum(axis=1)
            distancies.append(min(distancia_dtw(self.caracteristiques[i], self.caracteristiques[j])
                                  for j in veins[np.argsort(directa)[:3]]))
        if len(distancies) < 2:
            return float("inf")
        return float(np.percentile(distancies, config.PERCENTIL_NO_HO_SE) * config.MARGE_NO_HO_SE)

    # --- Reconèixer ---

    def top(self, punts, k=3):
        """Retorna els k signes més probables: [("PA", 0.81), ("FORN", 0.10), ...].

        La confiança (0-1) és relativa als candidats: indica com destaca el primer
        respecte als altres, no una probabilitat absoluta.
        """
        return self.classificar(punts, k)[0]

    def classificar(self, punts, k=3):
        """Com top(), però retorna també la distància del més semblant: (top, distància).

        Amb la distància es pot saber si és un «no ho sé»: no_reconegut(distància).
        """
        signe = punts if len(punts) == config.LLARGADA_SIGNE else preparar(punts)
        signe = caracteristiques.calcular(signe, self.escala)

        # 1. Filtre ràpid: distància directa fotograma a fotograma contra tot l'àlbum
        distancia_directa = np.linalg.norm(self.caracteristiques - signe, axis=2).sum(axis=1)
        candidats_rapids = np.argsort(distancia_directa)[:config.CANDIDATS_PREFILTRE]

        # 2. DTW (precís però lent) només amb els candidats
        distancies = {i: distancia_dtw(signe, self.caracteristiques[i]) for i in candidats_rapids}

        # Ens quedem amb la millor distància de cada glosa
        millor_per_glosa = {}
        for i in sorted(distancies, key=distancies.get):
            millor_per_glosa.setdefault(str(self.glosses[i]), distancies[i])
        candidats = sorted(millor_per_glosa, key=millor_per_glosa.get)[:k]

        # Convertim distàncies en confiances que sumen 1 (menys distància = més confiança)
        d = np.array([millor_per_glosa[g] for g in candidats])
        pesos = np.exp(-(d - d.min()) / (d.std() + 1e-6))
        confiances = pesos / pesos.sum()
        return [(g, round(float(c), 2)) for g, c in zip(candidats, confiances)], float(d.min())


def carregar_carpeta(carpeta):
    """Retorna (exemples preparats, glosses, persones) de carpeta/<GLOSA>/<persona>_<n>.npz.

    També llegeix els .npy antics (només punts, sense metadades).
    Se salten les preses marcades com a dubtoses: no s'aprèn de signes tallats.
    """
    from .emmagatzematge import es_dubtosa, llegir_punts  # aquí dins per no carregar OpenCV si no cal

    exemples, glosses, persones = [], [], []
    for fitxer in sorted(Path(carpeta).glob("*/*.np[yz]")):
        if es_dubtosa(fitxer):
            continue
        exemples.append(preparar(llegir_punts(fitxer)))
        glosses.append(fitxer.parent.name)              # la carpeta és la glosa
        persones.append(fitxer.stem.rsplit("_", 1)[0])  # "isra_03" -> "isra"
    return np.array(exemples), np.array(glosses), np.array(persones)
