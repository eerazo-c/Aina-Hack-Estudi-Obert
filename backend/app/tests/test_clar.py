"""Proves de POST /api/clar: llenguatge clar amb el model d'Aina."""

import pytest

from app.processos.llenguatge_clar import _extreure_frases


def test_parseja_un_json_de_frases():
    assert _extreure_frases('{"frases": ["Bon dia.", "Com va?"]}') == ["Bon dia.", "Com va?"]


def test_parseja_json_embolcallat_en_un_bloc_de_codi():
    resposta = '```json\n{"frases": ["Bon dia.", "Com va?"]}\n```'
    assert _extreure_frases(resposta) == ["Bon dia.", "Com va?"]


def test_parseja_una_llista_numerada():
    assert _extreure_frases("1. Bon dia.\n2. Com va?") == ["Bon dia.", "Com va?"]
    assert _extreure_frases("• Bon dia.\n- Com va?") == ["Bon dia.", "Com va?"]


def test_una_resposta_buida_no_te_frases():
    assert _extreure_frases("") == []
    assert _extreure_frases("   ") == []


def test_api_retorna_les_frases_del_model(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr(
        "app.clients.aina.chat",
        lambda *_args, **_kwargs: '{"frases": ["El mercat obrirà els diumenges.", "Això ajuda el barri."]}',
    )

    resposta = client.post(
        "/api/clar",
        json={"text": "El mercat municipal obrirà els diumenges per dinamitzar el barri."},
    )

    assert resposta.status_code == 200
    assert resposta.json() == {
        "frases": ["El mercat obrirà els diumenges.", "Això ajuda el barri."],
    }


def test_api_accepta_una_llista_en_text_pla(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr(
        "app.clients.aina.chat",
        lambda *_args, **_kwargs: "1. Bon dia.\n2. Com va?",
    )

    resposta = client.post("/api/clar", json={"text": "Bon dia, com va?"})

    assert resposta.status_code == 200
    assert resposta.json()["frases"] == ["Bon dia.", "Com va?"]


def test_api_rebutja_un_text_buit(entorn):
    client, _sessio = entorn
    resposta = client.post("/api/clar", json={"text": "   "})

    assert resposta.status_code == 400
    assert "buit" in resposta.json()["error"]


def test_api_rebutja_un_text_massa_llarg(entorn):
    client, _sessio = entorn
    resposta = client.post("/api/clar", json={"text": "a" * 6001})

    assert resposta.status_code == 400
    assert "massa llarg" in resposta.json()["error"]


def test_si_el_model_falla_retorna_502_en_catala(entorn, monkeypatch):
    client, _sessio = entorn

    def peta(*_args, **_kwargs):
        raise ValueError("No s'ha pogut contactar amb l'API d'Aina.")

    monkeypatch.setattr("app.clients.aina.chat", peta)

    resposta = client.post("/api/clar", json={"text": "Bon dia."})

    assert resposta.status_code == 502
    assert "Aina" in resposta.json()["error"]


def test_si_el_model_no_torna_frases_retorna_502(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr("app.clients.aina.chat", lambda *_args, **_kwargs: "")

    resposta = client.post("/api/clar", json={"text": "Bon dia."})

    assert resposta.status_code == 502
    assert "cap frase" in resposta.json()["error"]
