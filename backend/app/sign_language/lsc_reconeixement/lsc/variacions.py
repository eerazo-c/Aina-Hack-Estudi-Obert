"""Variacions automàtiques d'una gravació per fer l'àlbum més gran sense gravar més.

Cada variació simula una diferència real entre persones o gravacions:
mida del cos, posició, inclinació i ritme. Totes treballen sobre un signe ja
preparat (32 fotogrames x 150 valors).

A part hi ha el mirall: el signe com el faria una persona amb l'altra mà dominant.
Les preses de persones esquerranes s'emmirallen soles en fer l'àlbum (album.py),
perquè també serveixin per reconèixer persones dretanes.
"""
import numpy as np

from . import config

# Columnes de cada coordenada dins de la fila (x, y, z, x, y, z, ...)
COLUMNES_X = np.arange(0, config.MIDA_FOTOGRAMA, config.COORDENADES)
COLUMNES_Y = COLUMNES_X + 1


def _valors_detectats(signe):
    """Màscara dels valors que no són 0 (una mà no detectada ha de continuar a 0)."""
    return signe != 0


def escalar(signe, factor):
    """Fa la persona més gran (factor > 1) o més petita (factor < 1)."""
    return signe * factor


def desplacar(signe, dx, dy):
    """Mou tots els punts una mica (com si signés més a la dreta, més amunt...)."""
    resultat = signe.copy()
    detectats = _valors_detectats(signe)
    resultat[:, COLUMNES_X] += dx * detectats[:, COLUMNES_X]
    resultat[:, COLUMNES_Y] += dy * detectats[:, COLUMNES_Y]
    return resultat


def rotar(signe, graus):
    """Gira els punts al voltant del centre de les espatlles (persona o càmera inclinada)."""
    angle = np.radians(graus)
    cos_a, sin_a = np.cos(angle), np.sin(angle)
    x, y = signe[:, COLUMNES_X], signe[:, COLUMNES_Y]
    resultat = signe.copy()
    resultat[:, COLUMNES_X] = cos_a * x - sin_a * y
    resultat[:, COLUMNES_Y] = sin_a * x + cos_a * y
    return resultat


# Parells de punts del cos (posicions dins de config.PUNTS_COS) que s'intercanvien
# en el mirall: espatlles (11, 12), colzes (13, 14) i canells (15, 16)
PARELLS_COS = [(config.PUNTS_COS.index(a), config.PUNTS_COS.index(b)) for a, b in ((11, 12), (13, 14), (15, 16))]


def mirall(signe):
    """El mateix signe fet amb l'altra mà: s'intercanvien les mans i es reflecteix la x.

    Els punts ja estan centrats a les espatlles, així que reflectir és canviar el signe de x.
    També s'intercanvien els punts del costat esquerre i dret del cos.
    """
    resultat = np.array(signe, np.float32, copy=True)
    dreta = slice(config.INICI_MA_DRETA, config.INICI_MA_DRETA + config.MIDA_MA)
    esquerra = slice(config.INICI_MA_ESQUERRA, config.INICI_MA_ESQUERRA + config.MIDA_MA)
    resultat[..., dreta], resultat[..., esquerra] = signe[..., esquerra], signe[..., dreta]
    for a, b in PARELLS_COS:
        columna_a = config.INICI_COS + a * config.COORDENADES
        columna_b = config.INICI_COS + b * config.COORDENADES
        tros_a = slice(columna_a, columna_a + config.COORDENADES)
        tros_b = slice(columna_b, columna_b + config.COORDENADES)
        resultat[..., tros_a], resultat[..., tros_b] = signe[..., tros_b], signe[..., tros_a]
    resultat[..., COLUMNES_X] *= -1  # 0 continua sent 0: una mà que no es veu no apareix
    return resultat


def quins_mirall(persones, esquerrans):
    """Màscara de les preses que cal emmirallar: les de persones esquerranes (o totes, si
    config.VARIACIO_MIRALL)."""
    persones = np.asarray(persones)
    if config.VARIACIO_MIRALL:
        return np.ones(len(persones), bool)
    return np.isin(persones, list(esquerrans))


def afegir_mirall(exemples, glosses, quins):
    """Afegeix una còpia emmirallada dels exemples marcats a `quins` (màscara de True/False).

    Retorna (exemples, glosses, posicions originals de cada exemple nou), per saber de qui és cada còpia.
    """
    quins = np.flatnonzero(quins)
    if len(quins) == 0:
        return exemples, glosses, quins
    return (np.concatenate([exemples, mirall(exemples[quins])]),
            np.concatenate([glosses, glosses[quins]]), quins)


def canviar_ritme(signe, intensitat, generador=None):
    """Fa una part del signe més ràpida i una altra més lenta, sense canviar-ne la durada.

    intensitat 0 = sense canvis; 0,15 = fins a un 15 % de diferència de velocitat.
    """
    g = generador or np.random.default_rng()
    n = len(signe)
    t = np.linspace(0, 1, n)
    # Corba suau que avança o endarrereix el temps al mig del signe
    t_nou = t + intensitat * np.sin(np.pi * t) * g.uniform(-1, 1)
    t_nou = np.clip(t_nou, 0, 1) * (n - 1)
    columnes = [np.interp(t_nou, np.arange(n), signe[:, c]) for c in range(signe.shape[1])]
    return np.stack(columnes, axis=1)


def variacio_aleatoria(signe, generador=None):
    """Aplica una combinació aleatòria de totes les variacions dins dels límits de config."""
    g = generador or np.random.default_rng()
    resultat = escalar(signe, 1 + g.uniform(-config.VARIACIO_ESCALA, config.VARIACIO_ESCALA))
    resultat = rotar(resultat, g.uniform(-config.VARIACIO_ROTACIO_GRAUS, config.VARIACIO_ROTACIO_GRAUS))
    resultat = desplacar(resultat,
                         g.uniform(-config.VARIACIO_DESPLACAMENT, config.VARIACIO_DESPLACAMENT),
                         g.uniform(-config.VARIACIO_DESPLACAMENT, config.VARIACIO_DESPLACAMENT))
    resultat = canviar_ritme(resultat, config.VARIACIO_RITME, g)
    return resultat.astype(np.float32)


def ampliar_album(exemples, glosses, variacions_per_exemple, llavor=0):
    """Afegeix `variacions_per_exemple` còpies variades de cada exemple.

    Retorna (exemples, glosses) amb els originals primer i les variacions després.
    La llavor fixa fa que el resultat sigui sempre el mateix (reproduïble).
    """
    if variacions_per_exemple <= 0:
        return exemples, glosses
    g = np.random.default_rng(llavor)
    nous = [variacio_aleatoria(ex, g) for ex in exemples for _ in range(variacions_per_exemple)]
    glosses_noves = np.repeat(glosses, variacions_per_exemple)
    return np.concatenate([exemples, np.array(nous)]), np.concatenate([glosses, glosses_noves])
