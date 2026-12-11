"""Proves de l'avaluació global i de l'ajust automàtic de pesos."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import ajust, config
from lsc.album import Album
from lsc.avaluacio import avaluar


def test_combinacions():
    totes = ajust.combinacions({"PES_FORMA": [1, 2], "PES_MOVIMENT": [3, 4, 5]})
    assert len(totes) == 6 and {"PES_FORMA": 2, "PES_MOVIMENT": 5} in totes
    assert len(ajust.combinacions()) == 27


def test_amb_parametres_els_torna_com_eren():
    abans = config.PES_FORMA
    with ajust.amb_parametres(PES_FORMA=123.0):
        assert config.PES_FORMA == 123.0
    assert config.PES_FORMA == abans


def test_avaluacio_global_i_signes_confosos(carpeta_album):
    album = Album.des_de_carpeta(carpeta_album)
    resultat = avaluar(album.exemples, album.glosses, album.persones)
    assert 0.9 <= resultat.top1 <= resultat.top3 <= 1
    assert resultat.signes_confosos() == [real for (real, _), _ in resultat.confusions.most_common(5)]


def test_ajustar_retorna_la_millor_primer(carpeta_album):
    album = Album.des_de_carpeta(carpeta_album)
    crides = []
    resultats = ajust.ajustar(album.exemples, album.glosses, album.persones,
                              {"PES_FORMA": [0.5, 1.0], "BANDA_DTW": [3]}, lambda f, t: crides.append((f, t)))
    assert len(resultats) == 2 and crides[-1] == (2, 2)
    assert resultats[0].top1 >= resultats[1].top1
    assert set(resultats[0].parametres) == {"PES_FORMA", "BANDA_DTW"}


def test_ajustar_amb_una_sola_persona_no_fa_res(carpeta_album):
    album = Album.des_de_carpeta(carpeta_album)
    sola = album.persones == "p0"
    assert ajust.ajustar(album.exemples[sola], album.glosses[sola], album.persones[sola]) == []


def test_desar_parametres(tmp_path):
    abans = ajust.parametres_actuals()
    try:
        ajust.desar_parametres({"PES_FORMA": 0.75, "NO_EXISTEIX": 1}, tmp_path)
        assert json.loads((tmp_path / config.FITXER_AJUST).read_text())["PES_FORMA"] == 0.75
        assert config.PES_FORMA == 0.75 and not hasattr(config, "NO_EXISTEIX")
    finally:
        for nom, valor in abans.items():
            setattr(config, nom, valor)
