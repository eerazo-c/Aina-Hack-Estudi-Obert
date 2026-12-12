"""Proves de POST /api/pronuncia: com ha de llegir la veu cada frase."""


def test_api_retorna_una_versio_per_llegir(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr(
        "app.clients.aina.chat",
        lambda *_args, **_kwargs: '{"frases": ["El mercat obre el primer de gener.", "Bon dia."]}',
    )

    resposta = client.post(
        "/api/pronuncia",
        json={"frases": ["El mercat obre l'1/1.", "Bon dia."]},
    )

    assert resposta.status_code == 200
    assert resposta.json() == {
        "frases": ["El mercat obre el primer de gener.", "Bon dia."],
    }


def test_api_accepta_una_llista_en_text_pla(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr(
        "app.clients.aina.chat",
        lambda *_args, **_kwargs: "1. El mercat obre l'u de gener.\n2. Això ajuda el barri.",
    )

    resposta = client.post(
        "/api/pronuncia",
        json={"frases": ["El mercat obre l'1/1.", "Això ajuda el barri."]},
    )

    assert resposta.status_code == 200
    assert resposta.json()["frases"] == [
        "El mercat obre l'u de gener.",
        "Això ajuda el barri.",
    ]


def test_api_rebutja_una_llista_buida(entorn):
    client, _sessio = entorn
    resposta = client.post("/api/pronuncia", json={"frases": []})

    assert resposta.status_code == 400
    assert "error" in resposta.json()


def test_api_rebutja_una_llista_amb_nomes_espais(entorn):
    client, _sessio = entorn
    resposta = client.post("/api/pronuncia", json={"frases": ["   ", ""]})

    assert resposta.status_code == 400
    assert "cap frase" in resposta.json()["error"]


def test_api_rebutja_un_text_massa_llarg(entorn):
    client, _sessio = entorn
    resposta = client.post("/api/pronuncia", json={"frases": ["a" * 6001]})

    assert resposta.status_code == 400
    assert "massa llarg" in resposta.json()["error"]


def test_si_el_model_no_retorna_una_frase_per_original_retorna_502(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr(
        "app.clients.aina.chat",
        lambda *_args, **_kwargs: '{"frases": ["només una"]}',
    )

    resposta = client.post(
        "/api/pronuncia",
        json={"frases": ["Primera frase.", "Segona frase."]},
    )

    assert resposta.status_code == 502
    assert "una frase per cada" in resposta.json()["error"]


def test_si_el_model_falla_retorna_502(entorn, monkeypatch):
    client, _sessio = entorn

    def peta(*_args, **_kwargs):
        raise ValueError("No s'ha pogut contactar amb l'API d'Aina.")

    monkeypatch.setattr("app.clients.aina.chat", peta)

    resposta = client.post("/api/pronuncia", json={"frases": ["Bon dia."]})

    assert resposta.status_code == 502
    assert "Aina" in resposta.json()["error"]
