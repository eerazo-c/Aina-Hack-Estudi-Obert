"""Proves del «no ho sé»: un signe que no s'assembla a cap de l'àlbum surt com a «?»."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config, reconeixement
from lsc.album import Album
from lsc.classificador import Classificador
from sintetics import signe_sintetic


def signe_estrany():
    """Un moviment que no és cap dels signes de l'àlbum (la mà fa salts a l'atzar)."""
    g = np.random.default_rng(99)
    punts = np.zeros((30, config.MIDA_FOTOGRAMA), np.float32)
    punts[:, :config.MIDA_MA] = g.uniform(-3, 3, (30, config.MIDA_MA))
    punts[:, config.INICI_COS:] = 0.1
    return punts


def test_el_llindar_reconeix_els_signes_coneguts_i_no_els_estranys(carpeta_album):
    classificador = Album.des_de_carpeta(carpeta_album).classificador()
    assert np.isfinite(classificador.llindar)
    _, distancia = classificador.classificar(signe_sintetic("AIGUA", 33, persona=9))
    assert not classificador.no_reconegut(distancia)
    _, distancia = classificador.classificar(signe_estrany())
    assert classificador.no_reconegut(distancia)


def test_sense_prou_dades_no_hi_ha_llindar():
    classificador = Classificador(np.array([signe_sintetic("SI", 32)]), np.array(["SI"]))
    assert classificador.llindar == float("inf")


def test_el_llindar_es_desa_amb_el_model(carpeta_album, tmp_path):
    classificador = Album.des_de_carpeta(carpeta_album).classificador()
    classificador.desar(tmp_path / "model.npz")
    assert Classificador.carregar(tmp_path / "model.npz").llindar == classificador.llindar
    # Un model antic (sense llindar) es continua podent carregar: el calcula amb els seus exemples
    np.savez(tmp_path / "antic.npz", exemples=classificador.exemples, glosses=classificador.glosses)
    assert np.isfinite(Classificador.carregar(tmp_path / "antic.npz").llindar)


def test_reconeixer_marca_el_signe_estrany(carpeta_album, monkeypatch):
    classificador = Album.des_de_carpeta(carpeta_album).classificador()
    repos = np.zeros((20, config.MIDA_FOTOGRAMA), np.float32)
    repos[:, 1] = 2.5  # mans avall
    punts = np.concatenate([repos, signe_sintetic("NO", 30, persona=8), repos, signe_estrany(), repos])
    punts[:, 1] = np.where(np.abs(punts).sum(axis=1) > 2.5 * 1.01, np.minimum(punts[:, 1], 1.0), punts[:, 1])
    monkeypatch.setattr(reconeixement, "extreure_punts", lambda ruta: (punts, np.ones(len(punts), bool)))
    monkeypatch.setattr(reconeixement, "fps_del_video", lambda ruta: 30)
    resultat = reconeixement.reconeixer("video.mp4", classificador)
    glosses = [s["glosa"] for s in resultat["signes"]]
    assert glosses == ["NO", "?"]
    estrany = resultat["signes"][1]
    assert estrany["revisar"] and estrany["motiu"] == "no reconegut" and len(estrany["alternatives"]) == 3
