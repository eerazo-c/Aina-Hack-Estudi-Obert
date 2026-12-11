"""Generador de signes inventats per a les proves (no cal càmera ni vídeos reals)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config

GLOSSES = ["SI", "NO", "AIGUA", "COTXE", "LLIBRE"]


# --- Generador de signes sintètics ---

def signe_sintetic(glosa, fotogrames=32, persona=0, repeticio=0):
    """Un signe inventat: la mà dreta fa un recorregut propi de cada glosa.

    Cada persona el fa una mica més gran o més petit i desplaçat, i cada
    repetició hi afegeix soroll, com passaria amb gravacions reals.
    """
    forma = np.random.default_rng(GLOSSES.index(glosa))         # igual per a tothom
    estil = np.random.default_rng(1000 + persona)               # propi de cada persona
    soroll = np.random.default_rng(10_000 * (persona + 1) + repeticio)

    amplitud = forma.uniform(0.3, 0.8, 2)
    frequencia = forma.uniform(0.5, 2.0, 2)
    fase = forma.uniform(0, 2 * np.pi, 2)
    forma_ma = forma.uniform(-0.2, 0.2, (config.PUNTS_PER_MA, config.COORDENADES))
    escala = estil.uniform(0.95, 1.05)
    desplacament = estil.uniform(-0.05, 0.05, 2)

    t = np.linspace(0, 1, fotogrames)
    centre_x = amplitud[0] * np.sin(2 * np.pi * frequencia[0] * t + fase[0])
    centre_y = amplitud[1] * np.cos(2 * np.pi * frequencia[1] * t + fase[1]) - 0.5

    punts = np.zeros((fotogrames, config.MIDA_FOTOGRAMA), np.float32)
    for f in range(fotogrames):
        ma = forma_ma.copy()
        ma[:, 0] += centre_x[f] + desplacament[0]
        ma[:, 1] += centre_y[f] + desplacament[1]
        ma = ma * escala + soroll.normal(0, 0.02, ma.shape)
        punts[f, config.INICI_MA_DRETA:config.INICI_MA_DRETA + config.MIDA_MA] = ma.ravel()
        punts[f, config.INICI_COS:] = 0.1 + soroll.normal(0, 0.01, config.MIDA_FOTOGRAMA - config.INICI_COS)
    return punts
