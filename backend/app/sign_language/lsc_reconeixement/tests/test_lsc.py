"""Proves automàtiques amb dades sintètiques (no cal càmera ni vídeos reals).

Ús (des de la carpeta del projecte):  python -m pytest tests
"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config
from lsc.classificador import Classificador, carregar_carpeta, distancia_dtw, preparar
from lsc.segmentacio import Y_CANELL_DRET, segmentar
from lsc.variacions import ampliar_album, rotar
from sintetics import GLOSSES, signe_sintetic

# --- Segmentació ---

def sequencia_mans(trams):
    """trams: llista de (fotogrames, aixecades?). Retorna (punts, visibles)."""
    files = []
    for fotogrames, aixecades in trams:
        for _ in range(fotogrames):
            fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
            fila[Y_CANELL_DRET] = 0.5 if aixecades else 2.5
            files.append(fila)
    return np.array(files), np.ones(len(files), bool)


def test_segmentar_troba_els_dos_signes():
    punts, visibles = sequencia_mans([(20, False), (30, True), (20, False), (25, True), (10, False)])
    assert segmentar(punts, visibles, fps=30) == [(20, 50), (70, 95)]


def test_segmentar_ignora_moviments_curts():
    punts, visibles = sequencia_mans([(20, False), (3, True), (30, False)])
    assert segmentar(punts, visibles, fps=30) == []


# --- Preparar i DTW ---

@pytest.mark.parametrize("fotogrames", [10, 32, 77])
def test_preparar_dona_sempre_32_fotogrames(fotogrames):
    assert preparar(signe_sintetic("SI", fotogrames)).shape == (config.LLARGADA_SIGNE, config.MIDA_FOTOGRAMA)


def test_dtw_amb_si_mateix_es_zero():
    signe = preparar(signe_sintetic("AIGUA", 40))
    assert distancia_dtw(signe, signe) == pytest.approx(0)


def test_mateix_signe_mes_rapid_queda_mes_a_prop_que_un_altre():
    lent = preparar(signe_sintetic("COTXE", 45, repeticio=1))
    rapid = preparar(signe_sintetic("COTXE", 25, repeticio=2))
    altre = preparar(signe_sintetic("LLIBRE", 45, repeticio=1))
    assert distancia_dtw(lent, rapid) < distancia_dtw(lent, altre)


# --- Classificador ---

def test_reconeix_una_persona_nova(carpeta_album):
    classificador = Classificador.des_de_carpeta(carpeta_album)
    proves = [(glosa, signe_sintetic(glosa, 35, persona=9, repeticio=r)) for glosa in GLOSSES for r in range(4)]
    encerts = sum(classificador.top(punts)[0][0] == glosa for glosa, punts in proves)
    assert encerts / len(proves) >= 0.9


def test_top_dona_3_candidats_que_sumen_1(carpeta_album):
    resultat = Classificador.des_de_carpeta(carpeta_album).top(signe_sintetic("NO", 30, persona=5))
    assert len(resultat) == 3
    assert len({glosa for glosa, _ in resultat}) == 3
    assert sum(confianca for _, confianca in resultat) == pytest.approx(1, abs=0.02)


def test_desar_i_carregar_dona_el_mateix(carpeta_album, tmp_path):
    original = Classificador.des_de_carpeta(carpeta_album)
    ruta = tmp_path / "model.npz"
    original.desar(ruta)
    carregat = Classificador.carregar(ruta)
    signe = signe_sintetic("LLIBRE", 33, persona=4)
    assert carregat.top(signe) == original.top(signe)


# --- Variacions ---

def test_ampliar_album_multiplica_per_4_amb_3_variacions(carpeta_album):
    exemples, glosses, _ = carregar_carpeta(carpeta_album)
    nous_exemples, noves_glosses = ampliar_album(exemples, glosses, 3)
    assert len(nous_exemples) == len(noves_glosses) == 4 * len(exemples)
    assert sorted(noves_glosses[len(glosses):]) == sorted(np.repeat(glosses, 3))


def test_variacions_no_inventen_una_ma_que_no_hi_es():
    # Aquest signe només té la mà dreta: l'esquerra ha de quedar a 0
    signe = preparar(signe_sintetic("SI", 40))
    ma_esquerra = slice(config.INICI_MA_ESQUERRA, config.INICI_MA_ESQUERRA + config.MIDA_MA)
    assert not signe[:, ma_esquerra].any()
    variats, _ = ampliar_album(signe[None], np.array(["SI"]), 5)
    assert not variats[:, :, ma_esquerra].any()


def test_rotar_360_graus_no_canvia_res():
    signe = preparar(signe_sintetic("NO", 30))
    np.testing.assert_allclose(rotar(signe, 360), signe, atol=1e-5)


# --- Mirall (persones esquerranes) ---

def test_mirall_intercanvia_les_mans_i_reflecteix():
    from lsc.variacions import mirall
    signe = preparar(signe_sintetic("SI", 30))
    emmirallat = mirall(signe)
    dreta = slice(config.INICI_MA_DRETA, config.INICI_MA_DRETA + config.MIDA_MA)
    esquerra = slice(config.INICI_MA_ESQUERRA, config.INICI_MA_ESQUERRA + config.MIDA_MA)
    assert not emmirallat[:, dreta].any()  # la dreta no es veia: ara és l'esquerra la que no es veu
    assert np.allclose(emmirallat[:, esquerra][:, 0::3], -signe[:, dreta][:, 0::3])  # x reflectida
    assert np.allclose(emmirallat[:, esquerra][:, 1::3], signe[:, dreta][:, 1::3])   # y igual
    assert np.allclose(mirall(emmirallat), signe)  # dos miralls = l'original


def test_les_preses_d_esquerrans_s_emmirallen(carpeta_album, monkeypatch):
    from lsc.album import Album
    from lsc.variacions import mirall
    album = Album.des_de_carpeta(carpeta_album, esquerrans=["p0"])
    exemples, glosses, persones = album.amb_mirall()
    assert len(exemples) == len(album) + (album.persones == "p0").sum()
    # Un dretà que fa SI es reconeix amb el mirall d'una presa esquerrana
    nomes_esquerra = Album(album.exemples[album.persones == "p0"], album.glosses[album.persones == "p0"],
                           album.persones[album.persones == "p0"], esquerrans=["p0"])
    nomes_esquerra.exemples = np.array([mirall(e) for e in nomes_esquerra.exemples])  # gravades amb l'esquerra
    assert nomes_esquerra.classificador().top(signe_sintetic("COTXE", 30, persona=5))[0][0] == "COTXE"
    monkeypatch.setattr(config, "VARIACIO_MIRALL", True)
    assert len(Album.des_de_carpeta(carpeta_album).amb_mirall()[0]) == 2 * len(album)


def test_album_des_del_magatzem_sap_qui_es_esquerra(tmp_path):
    from lsc.album import Album
    from lsc.emmagatzematge import Magatzem
    magatzem = Magatzem(tmp_path)
    magatzem.afegir_persona("Anna", "esquerra")
    magatzem.afegir_persona("Jon", "dreta")
    magatzem.desar_presa("SI", "anna", signe_sintetic("SI", 30))
    album = Album.des_de_magatzem(magatzem)
    assert album.esquerrans == {"anna"} and len(album.classificador().exemples) == 2


# --- Segmentació amb la velocitat de les mans ---

def sequencia_amb_moviment(trams):
    """trams: llista de (fotogrames, «avall» | «quietes» | «mou»). Mans aixecades si no és «avall»."""
    files, x = [], 0.0
    for fotogrames, tipus in trams:
        for _ in range(fotogrames):
            fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
            if tipus == "mou":
                x += 0.05  # 1,5 amplades d'espatlla per segon a 30 fps
            fila[0], fila[Y_CANELL_DRET] = x, 2.5 if tipus == "avall" else 0.5
            files.append(fila)
    return np.array(files), np.ones(len(files), bool)


def test_velocitat_canells():
    from lsc.segmentacio import velocitat_canells
    a, b = np.zeros(config.MIDA_FOTOGRAMA), np.zeros(config.MIDA_FOTOGRAMA)
    a[0], a[1], b[0], b[1] = 0.1, 0.5, 0.2, 0.5
    assert abs(velocitat_canells(a, b, 30) - 3.0) < 1e-6
    assert velocitat_canells(None, b, 30) is None
    assert velocitat_canells(np.zeros(config.MIDA_FOTOGRAMA), b, 30) is None  # abans no es veia


def test_mans_aixecades_pero_quietes_no_comencen_cap_signe():
    # Mans damunt la taula (per sobre de la línia) sense moure's: no és cap signe.
    # Quan es comencen a moure, sí; i s'acaba en baixar-les.
    punts, visibles = sequencia_amb_moviment([(60, "quietes"), (30, "mou"), (20, "avall")])
    assert segmentar(punts, visibles, fps=30) == [(60, 90)]


def test_el_signe_s_acaba_si_les_mans_s_aturen_amunt():
    punts, visibles = sequencia_amb_moviment([(20, "avall"), (30, "mou"), (60, "quietes")])
    assert segmentar(punts, visibles, fps=30) == [(20, 50)]  # s'acaba on s'han aturat


def test_una_aturada_curta_no_talla_el_signe():
    punts, visibles = sequencia_amb_moviment([(20, "avall"), (15, "mou"), (20, "quietes"), (15, "mou"), (20, "avall")])
    assert segmentar(punts, visibles, fps=30) == [(20, 70)]
