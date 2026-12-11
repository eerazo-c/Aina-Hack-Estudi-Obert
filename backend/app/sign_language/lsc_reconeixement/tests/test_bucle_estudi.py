"""Prova d'integració: el bucle sencer d'eines/estudi.py amb un vídeo, sense càmera ni finestra.

Fa el mateix camí que amb la càmera (MediaPipe, enquadrament, suavitzat, estudi, dibuix i
tecles), però les funcions de finestra d'OpenCV se substitueixen per unes de falses i el
rellotge avança 1/30 s per fotograma (així el compte enrere no fa esperar de debò).
Amb LSC_VIDEO_PROVA=ruta.mp4 es pot fer servir un vídeo de veritat (amb mans).
"""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL / "eines"))
import estudi as eina  # noqa: E402
from lsc import config  # noqa: E402


class RellotgeFals:
    def __init__(self):
        self.ms = 0

    def ara(self):
        self.ms += 33
        return self.ms


def executar_sense_finestra(monkeypatch, video, carpeta, tecles, repeticions=2):
    """Executa eines/estudi.py amb `video`; tecles: {número de fotograma: tecla}.
    Retorna (fotogrames fets, pantalles dibuixades, crides a compartir)."""
    estat = {"n": 0, "pantalles": [], "compartit": 0}

    def tecla_falsa(_):
        estat["n"] += 1
        return tecles.get(estat["n"], -1)

    def compartir_fals(*_):
        estat["compartit"] += 1
        return SimpleNamespace(correcte=True, missatge="fet", detalls="")

    for nom in ("namedWindow", "setMouseCallback", "destroyAllWindows"):
        monkeypatch.setattr(cv2, nom, lambda *a, **k: None)
    monkeypatch.setattr(cv2, "imshow", lambda _, imatge: estat["pantalles"].append(imatge.shape))
    monkeypatch.setattr(cv2, "waitKeyEx", tecla_falsa)
    monkeypatch.setattr(eina, "Rellotge", RellotgeFals)
    monkeypatch.setattr(eina, "sincronitzar", compartir_fals)  # no es toca git
    monkeypatch.setattr(sys, "argv", ["estudi.py", "--persona", "prova", "--video", str(video),
                                      "--carpeta", str(carpeta), "--repeticions", str(repeticions)])
    eina.main()
    return estat["n"], estat["pantalles"], estat["compartit"]


def video_sintetic(ruta, n=400):
    escriptor = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"mp4v"), 30, (640, 480))
    rng = np.random.default_rng(0)
    for _ in range(n):
        escriptor.write(rng.integers(0, 255, (480, 640, 3), dtype=np.uint8))
    escriptor.release()
    return ruta


def test_el_bucle_de_l_estudi_no_peta(monkeypatch, tmp_path):
    video = os.environ.get("LSC_VIDEO_PROVA") or video_sintetic(tmp_path / "prova.mp4")
    (tmp_path / "dades").mkdir()
    compte = int(config.COMPTE_ENRERE_S * 30)
    # Comença; compte enrere; espera a col·locar-se (o grava i para sola en baixar les mans);
    # Para; Revisa, moure, tornar; Prova-ho, Comença, Para; A; Q i, si cal, sí.
    tecles = {5: ord(" "), compte + 60: ord(" "), compte + 70: ord("g"), compte + 72: 63235,
              compte + 74: 27, compte + 76: ord("p"), compte + 78: ord(" "), compte + 82: ord(" "),
              compte + 84: ord("p"), compte + 86: ord("a"), 380: ord("q"), 382: ord("s")}
    fets, pantalles, _ = executar_sense_finestra(monkeypatch, video, tmp_path / "dades", tecles)
    assert fets > 100 and set(pantalles) == {(720, 1280, 3)}


def test_pantalla_final_comparteix_i_surt(monkeypatch, tmp_path):
    video = video_sintetic(tmp_path / "prova.mp4", n=60)
    (tmp_path / "dades").mkdir()
    # Amb 0 repeticions tot està fet: pantalla final. Comparteix, Revisa, torna, Prova-ho, torna, Surt.
    tecles = {3: ord("c"), 10: ord("g"), 12: 27, 14: ord("p"), 16: ord("p"), 20: ord("q")}
    fets, _, compartit = executar_sense_finestra(monkeypatch, video, tmp_path / "dades", tecles, repeticions=0)
    assert compartit == 1 and fets == 20  # Q surt (no hi ha cap presa en marxa)
