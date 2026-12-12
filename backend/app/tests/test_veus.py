"""Proves de la ruta GET /api/veus: una veu de Matxa per variant del català."""


def test_api_retorna_una_veu_per_variant(entorn):
    client, _sessio = entorn

    resposta = client.get("/api/veus")

    assert resposta.status_code == 200
    veus = resposta.json()
    assert [veu["variant"] for veu in veus] == [
        "central", "balear", "nord-occidental", "valencia",
    ]
    assert [veu["id"] for veu in veus] == ["0", "2", "4", "6"]
    assert all(veu["mostra_url"] is None for veu in veus)
    assert veus[0]["nom"].startswith("Veu 0")


def test_les_variables_d_entorn_canvien_la_veu(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setenv("MATXA_VEU_BALEAR", "7")

    veus = client.get("/api/veus").json()

    balear = next(veu for veu in veus if veu["variant"] == "balear")
    assert balear["id"] == "7"
    assert "7" in balear["nom"]
