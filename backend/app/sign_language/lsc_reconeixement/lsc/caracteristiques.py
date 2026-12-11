"""Característiques per comparar signes: forma, ubicació i moviment de cada mà.

Es calculen a partir dels 150 valors de cada fotograma, que no canvien: els .npy
gravats i els models desats continuen sent els mateixos. Hi ha tres grups:

  forma     com està la mà (dits oberts, tancats...), sense importar on és ni com
            és de gran: punts relatius al canell i dividits per la mida de la mà.
  ubicació  on és la mà: el canell respecte al nas i respecte al centre de les espatlles.
  moviment  cap on va la mà: com es mou el canell d'un fotograma al següent.

Cada grup es multiplica pel seu pes (PES_FORMA, PES_UBICACIO, PES_MOVIMENT de
config.py) i així es pot decidir quant compta cada cosa en la comparació (DTW).
Una mà que no es veu continua a 0 a tots els grups.

Normalització per grup: els tres grups tenen valors de mides molt diferents (el
moviment és molt petit). Amb escales() es mesura la dispersió de cada grup a
l'àlbum i calcular(..., escales) divideix cada grup per la seva: així els tres
grups compten igual amb pes 1 i els pesos són comparables entre si. Només es
divideix (no es resta la mitjana): restar la mateixa mitjana a tots dos signes no
canvia la distància, i així una mà que no es veu continua a 0.

Totes les funcions accepten un signe (fotogrames, 150) o molts (n, fotogrames, 150).
"""
import numpy as np

from . import config

PUNT_CANELL = 0
PUNT_BASE_COR = 9  # base del dit del cor: la distància canell-base del cor és la "mida de la mà"
COLUMNA_NAS = config.INICI_COS + config.PUNTS_COS.index(0) * config.COORDENADES

MIDA_FORMA = 2 * (config.PUNTS_PER_MA - 1) * config.COORDENADES  # 2 mans x 20 punts x 3 = 120
MIDA_UBICACIO = 2 * 2 * config.COORDENADES                       # 2 mans x (nas, espatlles) x 3 = 12
MIDA_MOVIMENT = 2 * config.COORDENADES                           # 2 mans x 3 = 6
MIDA_CARACTERISTIQUES = MIDA_FORMA + MIDA_UBICACIO + MIDA_MOVIMENT


def _mans(signes):
    """Separa les dues mans: (..., fotogrames, 2, 21, 3). La dreta és la 0 i l'esquerra la 1."""
    mans = signes[..., config.INICI_MA_DRETA:config.INICI_COS]
    return mans.reshape(signes.shape[:-1] + (2, config.PUNTS_PER_MA, config.COORDENADES))


def _detectades(mans):
    """(..., fotogrames, 2): True on la mà es veu (una mà no detectada té tots els valors a 0)."""
    return np.any(mans != 0, axis=(-1, -2))


def _aplanar(valors, signes):
    """Torna a posar els valors en una fila per fotograma: (..., fotogrames, n)."""
    return valors.reshape(signes.shape[:-1] + (-1,))


def forma(signes):
    """Forma de cada mà: punts relatius al canell, dividits per la mida de la mà."""
    mans = _mans(signes)
    canell = mans[..., PUNT_CANELL:PUNT_CANELL + 1, :]
    mida = np.linalg.norm(mans[..., PUNT_BASE_COR, :] - mans[..., PUNT_CANELL, :], axis=-1)
    relatius = (mans[..., 1:, :] - canell) / np.maximum(mida, 1e-6)[..., None, None]
    relatius = relatius * _detectades(mans)[..., None, None]
    return _aplanar(relatius, signes)


def ubicacio(signes):
    """Posició de cada canell respecte al nas i respecte al centre de les espatlles."""
    mans = _mans(signes)
    canells = mans[..., PUNT_CANELL, :]                                     # (..., fotogrames, 2, 3)
    nas = signes[..., COLUMNA_NAS:COLUMNA_NAS + config.COORDENADES][..., None, :]
    # Els 150 valors ja tenen el centre de les espatlles a (0, 0), així que el canell
    # tal com està ja és la posició respecte a les espatlles.
    posicions = np.concatenate([canells - nas, canells], axis=-1)
    return _aplanar(posicions * _detectades(mans)[..., None], signes)


def moviment(signes):
    """Velocitat de cada canell: diferència amb el fotograma anterior (0 al primer)."""
    mans = _mans(signes)
    canells = mans[..., PUNT_CANELL, :]
    detectades = _detectades(mans)
    velocitat = np.zeros_like(canells)
    velocitat[..., 1:, :, :] = canells[..., 1:, :, :] - canells[..., :-1, :, :]
    # Si la mà apareix o desapareix, el salt no és un moviment de veritat
    valida = detectades[..., 1:, :] & detectades[..., :-1, :]
    velocitat[..., 1:, :, :] *= valida[..., None]
    return _aplanar(velocitat, signes)


GRUPS = (forma, ubicacio, moviment)


def escales(signes):
    """Dispersió (desviació típica) de cada grup a l'àlbum, només amb els valors detectats.

    Retorna una tupla de 3 valors (forma, ubicació, moviment). Si un grup no té cap
    valor, la seva escala és 1 (no es toca).
    """
    signes = np.asarray(signes, np.float32)
    resultat = []
    for grup in GRUPS:
        valors = grup(signes)
        valors = valors[valors != 0]
        resultat.append(float(valors.std()) if valors.size and valors.std() > 1e-9 else 1.0)
    return tuple(resultat)


def calcular(signes, escala=None):
    """Totes les característiques amb el seu pes: (..., fotogrames, MIDA_CARACTERISTIQUES).

    escala: el resultat d'escales() per normalitzar cada grup, o None per no fer-ho.
    """
    signes = np.asarray(signes, np.float32)
    escala = escala or (1.0, 1.0, 1.0)
    pesos = (config.PES_FORMA, config.PES_UBICACIO, config.PES_MOVIMENT)
    return np.concatenate([pes / e * grup(signes) for grup, pes, e in zip(GRUPS, pesos, escala)],
                          axis=-1).astype(np.float32)
