"""Proves de la presa de referència (medoide) i de la nota per grups."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config, esquelet
from lsc.referencia import NIVELLS, NOMS_GRUPS, index_medoide, referencia
from sintetics import signe_sintetic


def preses(glosa, n=6, persona=0):
    return [signe_sintetic(glosa, 30 + i, persona, i) for i in range(n)]


def test_sense_preses_no_hi_ha_referencia_i_amb_una_es_aquella():
    assert referencia([]) is None
    una = signe_sintetic("SI", 30)
    ref = referencia([una])
    assert ref.index == 0 and ref.punts.shape == (config.LLARGADA_SIGNE, config.MIDA_FOTOGRAMA)
    assert not ref.pot_posar_nota and ref.nota(una) is None


def test_el_medoide_es_la_presa_del_mig():
    # Tres «preses» en una línia: la del mig és la que està més a prop de les altres
    a = np.zeros((32, 4), np.float32)
    assert index_medoide([a, a + 1, a + 2]) == 1
    assert index_medoide([a + 5, a, a + 0.1, a + 0.2]) == 2


def test_una_presa_del_mateix_signe_surt_be_i_una_d_un_altre_molt_diferent():
    ref = referencia(preses("SI"))
    assert ref.pot_posar_nota
    mateix = ref.nota(signe_sintetic("SI", 33, persona=0, repeticio=9))
    assert set(mateix.grups) == set(NOMS_GRUPS) and not mateix.molt_diferent
    assert list(mateix.grups.values()).count(NIVELLS[2]) <= 1
    altre = ref.nota(signe_sintetic("NO", 33, persona=0, repeticio=9))
    assert altre.molt_diferent and NIVELLS[2] in altre.grups.values()


def test_l_esquelet_es_dibuixa_en_mirall():
    fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
    fila[config.INICI_MA_DRETA:config.INICI_MA_DRETA + 2] = (-1.0, 0.0)  # mà dreta a x = -1 (imatge)
    requadre = esquelet.Requadre(0, 0, 420, 420)
    x, _ = requadre(-1.0, 0.0)
    assert x > 210  # en mirall queda a la dreta de la pantalla
    imatge = np.zeros((420, 420, 3), np.uint8)
    esquelet.dibuixar(imatge, signe_sintetic("SI", 30)[10], requadre, (255, 255, 255))
    assert imatge.any()
