"""Proves de les característiques (forma, ubicació i moviment de cada mà)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import caracteristiques, config
from lsc.classificador import preparar
from sintetics import signe_sintetic

MA_DRETA = slice(config.INICI_MA_DRETA, config.INICI_MA_DRETA + config.MIDA_MA)
MA_ESQUERRA = slice(config.INICI_MA_ESQUERRA, config.INICI_MA_ESQUERRA + config.MIDA_MA)


def moure_ma_dreta(signe, escala, desplacament):
    """La mateixa mà més gran o més petita i en un altre lloc (la forma no canvia)."""
    resultat = signe.copy()
    ma = resultat[:, MA_DRETA].reshape(len(signe), config.PUNTS_PER_MA, config.COORDENADES)
    resultat[:, MA_DRETA] = (ma * escala + desplacament).reshape(len(signe), -1)
    return resultat


def test_mides():
    signe = preparar(signe_sintetic("SI", 40))
    assert caracteristiques.calcular(signe).shape == (config.LLARGADA_SIGNE, caracteristiques.MIDA_CARACTERISTIQUES)
    assert caracteristiques.forma(signe).shape[-1] == caracteristiques.MIDA_FORMA
    assert caracteristiques.ubicacio(signe).shape[-1] == caracteristiques.MIDA_UBICACIO
    assert caracteristiques.moviment(signe).shape[-1] == caracteristiques.MIDA_MOVIMENT


def test_funciona_amb_molts_signes_alhora():
    signes = np.stack([preparar(signe_sintetic(g, 30)) for g in ("SI", "NO", "AIGUA")])
    junts = caracteristiques.calcular(signes)
    assert junts.shape == (3, config.LLARGADA_SIGNE, caracteristiques.MIDA_CARACTERISTIQUES)
    np.testing.assert_allclose(junts[1], caracteristiques.calcular(signes[1]), atol=1e-5)


@pytest.mark.parametrize("escala, desplacament", [(1.0, [0.3, -0.2, 0.0]), (1.7, [0, 0, 0]), (0.6, [-0.4, 0.5, 0.1])])
def test_la_forma_no_depen_de_la_posicio_ni_de_la_mida(escala, desplacament):
    signe = preparar(signe_sintetic("COTXE", 35))
    mogut = moure_ma_dreta(signe, escala, np.array(desplacament))
    np.testing.assert_allclose(caracteristiques.forma(mogut), caracteristiques.forma(signe), atol=1e-4)


def test_la_ubicacio_si_que_canvia_si_la_ma_es_mou():
    signe = preparar(signe_sintetic("COTXE", 35))
    mogut = moure_ma_dreta(signe, 1.0, np.array([0.3, -0.2, 0.0]))
    assert not np.allclose(caracteristiques.ubicacio(mogut), caracteristiques.ubicacio(signe))


def test_una_ma_que_no_es_veu_queda_a_zero():
    signe = preparar(signe_sintetic("SI", 40))  # els signes sintètics només tenen la mà dreta
    assert not signe[:, MA_ESQUERRA].any()
    meitat = caracteristiques.MIDA_FORMA // 2
    assert not caracteristiques.forma(signe)[:, meitat:].any()
    assert not caracteristiques.ubicacio(signe)[:, 6:].any()
    assert not caracteristiques.moviment(signe)[:, 3:].any()


def test_signe_quiet_no_te_moviment():
    quiet = np.repeat(preparar(signe_sintetic("NO", 30))[:1], config.LLARGADA_SIGNE, axis=0)
    assert not caracteristiques.moviment(quiet).any()


def test_els_pesos_es_poden_canviar(monkeypatch):
    signe = preparar(signe_sintetic("LLIBRE", 30))
    monkeypatch.setattr(config, "PES_MOVIMENT", 0.0)
    resultat = caracteristiques.calcular(signe)
    assert not resultat[:, -caracteristiques.MIDA_MOVIMENT:].any()
    assert resultat[:, :caracteristiques.MIDA_FORMA].any()


def test_normalitzacio_per_grup_iguala_la_dispersio():
    signes = np.array([preparar(signe_sintetic(g, 30, p)) for g in ["SI", "NO", "AIGUA"] for p in range(3)])
    escala = caracteristiques.escales(signes)
    assert len(escala) == 3 and all(e > 0 for e in escala)
    assert escala[2] < escala[0]  # el moviment té valors molts més petits que la forma
    normalitzades = caracteristiques.calcular(signes, escala)
    mides = (caracteristiques.MIDA_FORMA, caracteristiques.MIDA_UBICACIO, caracteristiques.MIDA_MOVIMENT)
    inici = 0
    for mida in mides:
        grup = normalitzades[..., inici:inici + mida]
        assert abs(grup[grup != 0].std() - 1.0) < 1e-3  # amb pes 1, dispersió 1
        inici += mida


def test_normalitzacio_deixa_a_zero_la_ma_que_no_es_veu():
    signe = preparar(signe_sintetic("SI", 30))
    escala = caracteristiques.escales(signe[None])
    resultat = caracteristiques.calcular(signe, escala)
    esquerra = caracteristiques.forma(signe)[:, caracteristiques.MIDA_FORMA // 2:]
    assert not esquerra.any() and not resultat[:, caracteristiques.MIDA_FORMA // 2:caracteristiques.MIDA_FORMA].any()


def test_el_classificador_normalitza_i_encerta(carpeta_album, monkeypatch):
    from lsc.classificador import Classificador
    for normalitzar in (False, True):
        monkeypatch.setattr(config, "NORMALITZAR_GRUPS", normalitzar)
        classificador = Classificador.des_de_carpeta(carpeta_album)
        assert (classificador.escala is not None) == normalitzar
        assert classificador.top(signe_sintetic("AIGUA", 33, persona=9))[0][0] == "AIGUA"
