"""Proves del mode Escriu: text -> segments i POST /fitxer amb {"text"}."""

from pathlib import Path

import pytest

import app.dades as dades
from app.dades import Projecte
from app.processos.escriu import dividir_en_frases, processar_escriu, segments_del_text


def test_parteix_el_text_en_frases():
    assert dividir_en_frases("Bon dia! Com va? Tot bé.") == ["Bon dia!", "Com va?", "Tot bé."]
    assert dividir_en_frases("   ") == []
    assert dividir_en_frases("Primera línia\nSegona línia") == ["Primera línia", "Segona línia"]


def test_els_segments_tenen_temps_continus():
    segments = segments_del_text("Bon dia! Com va?")

    assert [segment["text"] for segment in segments] == ["Bon dia!", "Com va?"]
    assert segments[0]["inici"] == 0.0
    assert segments[0]["fi"] == segments[1]["inici"]
    assert segments[1]["fi"] > segments[1]["inici"]
    assert all(segment["dubte"] is None for segment in segments)


def test_les_frases_massa_llargues_es_tallen():
    segments = segments_del_text("paraula " * 40)

    assert len(segments) > 1
    assert all(len(segment["text"]) <= 160 for segment in segments)


def test_processar_escriu_llegeix_el_fitxer(tmp_path):
    ruta = tmp_path / "guio.txt"
    ruta.write_text("Bon dia. Com va?", encoding="utf-8")

    segments = processar_escriu(str(ruta))

    assert [segment["text"] for segment in segments] == ["Bon dia.", "Com va?"]


def test_sense_text_dona_error_en_catala():
    with pytest.raises(ValueError, match="cap text"):
        processar_escriu(None)
    with pytest.raises(ValueError, match="al disc"):
        processar_escriu("/no/existeix/guio.txt")


def _crear_projecte(client, mode="escriu", titol="Escrit"):
    resposta = client.post("/api/projectes", json={"mode": mode, "titol": titol})
    assert resposta.status_code == 201
    return resposta.json()["id"]


def _prepara_pujades(tmp_path, monkeypatch):
    monkeypatch.setattr("app.rutes.projectes.DIRECTORI_PUJADES", tmp_path / "pujades")


def test_api_accepta_el_text_i_l_encua(entorn, tmp_path, monkeypatch):
    client, sessio = entorn
    _prepara_pujades(tmp_path, monkeypatch)
    encuats = []

    class CuaFalsa:
        def enqueue(self, funcio, *args):
            encuats.append((funcio.__name__, args))

    monkeypatch.setattr("app.rutes.projectes.obtenir_cua", lambda: CuaFalsa())
    projecte_id = _crear_projecte(client)

    resposta = client.post(
        f"/api/projectes/{projecte_id}/fitxer",
        json={"text": "Bon dia. Com va?"},
    )

    assert resposta.status_code == 202
    assert resposta.json() == {"estat": "encuat"}
    bd = sessio()
    try:
        projecte = bd.query(Projecte).filter_by(id=projecte_id).first()
        assert Path(projecte.ruta_fitxer).read_text(encoding="utf-8") == "Bon dia. Com va?"
    finally:
        bd.close()
    assert encuats == [("processar_projecte", (projecte_id,))]


def test_api_rebutja_text_buit(entorn, tmp_path, monkeypatch):
    client, _sessio = entorn
    _prepara_pujades(tmp_path, monkeypatch)
    projecte_id = _crear_projecte(client)

    resposta = client.post(f"/api/projectes/{projecte_id}/fitxer", json={"text": "   "})

    assert resposta.status_code == 400
    assert "text" in resposta.json()["error"]


def test_api_rebutja_text_en_un_projecte_de_parla(entorn, tmp_path, monkeypatch):
    client, _sessio = entorn
    _prepara_pujades(tmp_path, monkeypatch)
    projecte_id = _crear_projecte(client, mode="parla")

    resposta = client.post(f"/api/projectes/{projecte_id}/fitxer", json={"text": "Hola"})

    assert resposta.status_code == 400
    assert "fitxer" in resposta.json()["error"]


def test_api_rebutja_fitxer_en_un_projecte_escrit(entorn, tmp_path, monkeypatch):
    client, _sessio = entorn
    _prepara_pujades(tmp_path, monkeypatch)
    projecte_id = _crear_projecte(client)

    resposta = client.post(
        f"/api/projectes/{projecte_id}/fitxer",
        files={"fitxer": ("a.txt", b"Hola", "text/plain")},
    )

    assert resposta.status_code == 400
    assert "text" in resposta.json()["error"]
