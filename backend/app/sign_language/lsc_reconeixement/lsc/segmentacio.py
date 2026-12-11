"""Pas 2: trobar on comença i on acaba cada signe.

Regla: mentre les mans són visibles i aixecades, s'està signant. Quan baixen
(o surten del pla) durant PAUSA_ENTRE_SIGNES_S, s'ha acabat el signe.
Per això cal demanar a qui signa que abaixi les mans entre signe i signe.

També es mira la velocitat dels canells (en amplades d'espatlla per segon):
  - un signe només comença si les mans estan aixecades I es mouen
    (unes mans quietes damunt la taula, per sobre de la línia, no compten);
  - un signe també s'acaba si les mans es queden quietes TEMPS_QUIET_FINAL_S,
    encara que no baixin (el signe s'acaba on s'han aturat).

La mateixa lògica serveix per a un vídeo sencer (segmentar) i per a la càmera
en directe (SegmentadorEnDirecte, que rep els fotogrames d'un en un).
"""
import numpy as np

from . import config

# Posició de la coordenada y del canell (punt 0 de la mà) dins de la fila de 150
Y_CANELL_DRET = config.INICI_MA_DRETA + 1
Y_CANELL_ESQUERRE = config.INICI_MA_ESQUERRA + 1
X_CANELLS = (config.INICI_MA_DRETA, config.INICI_MA_ESQUERRA)


def velocitat_canells(anterior, actual, fps):
    """Velocitat del canell que es mou més (amplades d'espatlla per segon), o None si no se sap.

    Només es comparen les mans que es veuen en tots dos fotogrames (valors diferents de 0).
    """
    if anterior is None:
        return None
    velocitats = []
    for x in X_CANELLS:
        abans, ara = anterior[x:x + 2], actual[x:x + 2]
        if abans.any() and ara.any():
            velocitats.append(float(np.linalg.norm(ara - abans)) * fps)
    return max(velocitats) if velocitats else None


def mans_aixecades(fila, visible):
    """True si en aquest fotograma hi ha alguna mà visible i per sobre de la posició de repòs.

    Recordatori: en imatge, la y creix cap avall, així que "més amunt" = y més petita.
    Una mà no detectada té els valors a 0 i no compta.
    """
    if not visible:
        return False
    alcades = [fila[i] for i in (Y_CANELL_DRET, Y_CANELL_ESQUERRE) if fila[i] != 0]
    return bool(alcades) and min(alcades) < config.ALTURA_REPOS


class SegmentadorEnDirecte:
    """Rep fotogrames d'un en un i avisa quan s'acaba un signe."""

    def __init__(self, fps=30):
        self.fps = fps
        self.fotogrames_pausa = config.PAUSA_ENTRE_SIGNES_S * fps
        self.fotogrames_minims = config.DURADA_MINIMA_SIGNE_S * fps
        self.fotogrames_immobils_fi = config.TEMPS_QUIET_FINAL_S * fps
        self.numero = 0               # número del fotograma actual
        self.inici = None             # on ha començat el signe actual (None = en repòs)
        self.fotogrames_quiets = 0    # quants fotogrames seguits fa que les mans són avall
        self.fotogrames_immobils = 0  # quants fotogrames seguits fa que les mans aixecades no es mouen
        self.anterior = None          # la fila del fotograma anterior (per a la velocitat)

    @property
    def signant(self):
        return self.inici is not None

    def afegir(self, fila, visible):
        """Afegeix un fotograma. Retorna (inici, fi) si just s'ha acabat un signe; si no, None."""
        t = self.numero
        self.numero += 1
        fila = np.asarray(fila)
        velocitat = velocitat_canells(self.anterior, fila, self.fps) if visible else None
        self.anterior = fila if visible else None
        es_mou = velocitat is None or velocitat >= config.VELOCITAT_MINIMA  # sense dades: com si es mogués

        if mans_aixecades(fila, visible):
            if self.inici is None:
                if es_mou:
                    self.inici, self.fotogrames_immobils = t, 0  # comença un signe nou
                return None
            self.fotogrames_quiets = 0
            self.fotogrames_immobils = 0 if es_mou else self.fotogrames_immobils + 1
            if self.fotogrames_immobils >= self.fotogrames_immobils_fi:
                return self._tancar(t - self.fotogrames_immobils + 1)  # s'ha aturat amb les mans amunt
            return None

        if self.inici is None:
            return None  # seguim en repòs

        self.fotogrames_immobils = 0
        self.fotogrames_quiets += 1
        if self.fotogrames_quiets < self.fotogrames_pausa:
            return None  # pot ser només una pausa curta dins del mateix signe

        return self._tancar(t - self.fotogrames_quiets + 1)  # l'últim fotograma amb les mans aixecades

    def _tancar(self, fi):
        """Acaba el signe actual a `fi`. Retorna (inici, fi), o None si és massa curt."""
        inici = self.inici
        self.inici, self.fotogrames_quiets, self.fotogrames_immobils = None, 0, 0
        return (inici, fi) if fi - inici >= self.fotogrames_minims else None

    def acabar(self):
        """Tanca el signe que hi hagi a mitges en acabar el vídeo. Retorna (inici, fi) o None."""
        if self.inici is None:
            return None
        return self._tancar(self.numero - max(self.fotogrames_quiets, self.fotogrames_immobils))


def segmentar(punts, visibles, fps=30):
    """Retorna una llista de (fotograma_inici, fotograma_fi) per a cada signe d'un vídeo."""
    segmentador = SegmentadorEnDirecte(fps)
    trams = [segmentador.afegir(fila, visible) for fila, visible in zip(punts, visibles)]
    trams.append(segmentador.acabar())
    return [tram for tram in trams if tram is not None]
