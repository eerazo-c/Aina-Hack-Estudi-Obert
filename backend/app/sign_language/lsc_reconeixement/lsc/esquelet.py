"""Dibuixar un signe gravat (files de 150 valors) com un esquelet: cap, espatlles, braços i mans.

Les files estan normalitzades respecte a les espatlles (centre a (0, 0), amplada 1), així
que l'esquelet es pot dibuixar a qualsevol requadre i a qualsevol mida. Es dibuixa en
mirall, com la càmera: la mà dreta de qui signa queda a la dreta de la pantalla.
"""
import cv2
import numpy as np

from . import config

# Parells de punts de la mà que s'uneixen amb una línia (numeració de MediaPipe Hand)
CONNEXIONS_MA = [
    (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11),
    (11, 12), (9, 13), (13, 14), (14, 15), (15, 16), (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
]
# Braços: espatlla - colze - canell (numeració de MediaPipe Pose)
BRACOS = [(11, 13), (13, 15), (12, 14), (14, 16)]
AMPLADA_VISIBLE = 4.2   # quantes amplades d'espatlla hi caben, d'ample, al requadre
ALTURA_TRONC = 1.3      # les línies del tronc, cap avall des de les espatlles


def punt_cos(fila, numero_pose):
    """(x, y) d'un punt del cos (numeració de MediaPipe Pose) dins de la fila."""
    inici = config.INICI_COS + config.PUNTS_COS.index(numero_pose) * config.COORDENADES
    return fila[inici], fila[inici + 1]


def punts_ma(fila, inici):
    """Els 21 punts (x, y) d'una mà, o None si no es veu."""
    ma = fila[inici:inici + config.MIDA_MA].reshape(config.PUNTS_PER_MA, config.COORDENADES)
    return ma[:, :2] if np.any(ma) else None


class Requadre:
    """Converteix coordenades normalitzades (espatlles) en píxels d'un requadre, en mirall."""

    def __init__(self, x0, y0, x1, y1, amplada=AMPLADA_VISIBLE):
        """amplada: quantes amplades d'espatlla hi caben d'ample (més petit = esquelet més gran)."""
        self.escala = (x1 - x0) / amplada
        self.centre = ((x0 + x1) / 2, y0 + (y1 - y0) * 0.42)

    def __call__(self, x, y):
        return int(self.centre[0] - x * self.escala), int(self.centre[1] + y * self.escala)


def dibuixar(imatge, fila, requadre, color, gruix=2, cos=True):
    """Dibuixa l'esquelet d'un fotograma. cos=False: només les mans."""
    a = requadre
    if cos and np.any(fila[config.INICI_COS:]):
        nas = a(*punt_cos(fila, 0))
        esq, dre = a(*punt_cos(fila, 11)), a(*punt_cos(fila, 12))
        cv2.circle(imatge, nas, int(0.3 * a.escala), color, gruix, cv2.LINE_AA)
        cv2.line(imatge, esq, dre, color, gruix, cv2.LINE_AA)
        for espatlla in (esq, dre):
            cv2.line(imatge, espatlla, (espatlla[0], int(espatlla[1] + ALTURA_TRONC * a.escala)), color, gruix,
                     cv2.LINE_AA)
        for p, q in BRACOS:
            cv2.line(imatge, a(*punt_cos(fila, p)), a(*punt_cos(fila, q)), color, gruix, cv2.LINE_AA)
    for inici in (config.INICI_MA_DRETA, config.INICI_MA_ESQUERRA):
        ma = punts_ma(fila, inici)
        if ma is None:
            continue
        punts = [a(x, y) for x, y in ma]
        for p, q in CONNEXIONS_MA:
            cv2.line(imatge, punts[p], punts[q], color, max(1, gruix - 1), cv2.LINE_AA)


def dibuixar_recorregut(imatge, files, requadre, color):
    """El camí que fa cada canell durant tot el signe (línia fina)."""
    for inici in (config.INICI_MA_DRETA, config.INICI_MA_ESQUERRA):
        cami = [requadre(f[inici], f[inici + 1]) for f in files if np.any(f[inici:inici + config.MIDA_MA])]
        if len(cami) > 1:
            cv2.polylines(imatge, [np.array(cami, np.int32)], False, color, 1, cv2.LINE_AA)


def fotograma_animat(files, ara, per_segon=15):
    """Quin fotograma toca ara si el signe es reprodueix en bucle."""
    return files[int(ara * per_segon) % len(files)]
