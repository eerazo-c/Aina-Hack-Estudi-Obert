"""Proves de la validació del vídeo que puja l'usuari (abans d'encuar-lo)."""

import cv2
import numpy as np
import pytest

from app.processos import video


def _escriu_video(ruta, segons=1.0, fps=10, mida=(64, 64)):
    """Un vídeo de prova de `segons` amb fotogrames en negre."""
    escriptor = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"MJPG"), fps, mida)
    for _ in range(int(segons * fps)):
        escriptor.write(np.zeros((mida[1], mida[0], 3), np.uint8))
    escriptor.release()
    return ruta


def test_un_video_llegible_retorna_la_durada(tmp_path):
    ruta = _escriu_video(tmp_path / "bo.avi", segons=1.0, fps=10)
    assert video.valida_video(ruta) == pytest.approx(1.0, abs=0.15)


def test_un_fitxer_buit_dona_error_en_catala(tmp_path):
    ruta = tmp_path / "buit.mp4"
    ruta.write_bytes(b"")
    with pytest.raises(ValueError, match="No s'ha pogut llegir el vídeo"):
        video.valida_video(ruta)


def test_un_video_massa_llarg_dona_error_amb_el_maxim(tmp_path, monkeypatch):
    monkeypatch.setattr(video, "MAXIM_DURADA_VIDEO_S", 0.5)
    ruta = _escriu_video(tmp_path / "llarg.avi", segons=1.0, fps=10)
    with pytest.raises(ValueError, match="massa llarg"):
        video.valida_video(ruta)


def test_nomes_es_validen_els_videos(tmp_path):
    assert video.es_video(tmp_path / "a.MP4")
    assert video.es_video(tmp_path / "a.mov")
    assert not video.es_video(tmp_path / "a.mp3")


def test_api_rebutja_un_video_buit(entorn, tmp_path, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr("app.rutes.projectes.DIRECTORI_PUJADES", tmp_path / "pujades")
    projecte_id = client.post("/api/projectes", json={"mode": "signa", "titol": "Buit"}).json()["id"]

    resposta = client.post(
        f"/api/projectes/{projecte_id}/fitxer",
        files={"fitxer": ("buit.mp4", b"", "video/mp4")},
    )

    assert resposta.status_code == 400
    assert "No s'ha pogut llegir el vídeo" in resposta.json()["error"]


def test_api_accepta_un_video_llegible(entorn, tmp_path, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr("app.rutes.projectes.DIRECTORI_PUJADES", tmp_path / "pujades")

    class CuaFalsa:
        def enqueue(self, *_args, **_kwargs):
            pass

    monkeypatch.setattr("app.rutes.projectes.obtenir_cua", lambda: CuaFalsa())
    projecte_id = client.post("/api/projectes", json={"mode": "signa", "titol": "Bo"}).json()["id"]
    ruta = _escriu_video(tmp_path / "bo.avi", segons=1.0, fps=10)

    resposta = client.post(
        f"/api/projectes/{projecte_id}/fitxer",
        files={"fitxer": ("bo.avi", ruta.read_bytes(), "video/x-msvideo")},
    )

    assert resposta.status_code == 202
    assert resposta.json() == {"estat": "processant"}
