"""Proves de les rutes que venen del flux de l'editor: glossari, llista de projectes i àudio."""

from app.dades import Projecte, desar_segments

SEGMENTS = [
    {"inici": 0.0, "fi": 2.0, "text": "El forn de cal puig fa pa.", "dubte": None},
    {"inici": 2.0, "fi": 4.0, "text": "El forn obre al mati.", "dubte": None},
]


def _projecte_amb_segments(sessio, ruta_fitxer=None) -> str:
    bd = sessio()
    try:
        bd.add(Projecte(id="p1", titol="Pa de pages", mode="parla", estat="llest",
                        ruta_fitxer=str(ruta_fitxer) if ruta_fitxer else None))
        bd.commit()
        desar_segments(bd, "p1", SEGMENTS)
    finally:
        bd.close()
    return "p1"


def test_api_llista_i_retorna_els_projectes(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    llista = client.get("/api/projectes")
    detall = client.get(f"/api/projectes/{projecte_id}")

    assert llista.status_code == 200
    assert [projecte["id"] for projecte in llista.json()] == [projecte_id]
    assert detall.status_code == 200
    assert detall.json()["titol"] == "Pa de pages"


def test_api_projecte_inexistent_retorna_404(entorn):
    client, _sessio = entorn
    assert client.get("/api/projectes/que-no-existeix").status_code == 404


def test_api_glossari_es_desa_i_s_aplica_als_segments(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    resposta = client.put(
        f"/api/projectes/{projecte_id}/glossari",
        json={"glossari": {"cal puig": "Cal Puig"}},
    )

    assert resposta.status_code == 200
    assert resposta.json()["segments_actualitzats"] == 1
    segments = client.get(f"/api/projectes/{projecte_id}/segments").json()
    assert segments[0]["text"] == "El forn de Cal Puig fa pa."

    bd = sessio()
    try:
        assert bd.query(Projecte).filter_by(id=projecte_id).first().glossari == {"cal puig": "Cal Puig"}
    finally:
        bd.close()


def test_api_desa_el_text_de_la_veu(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)
    segment_id = client.get(f"/api/projectes/{projecte_id}/segments").json()[0]["id"]

    resposta = client.patch(
        f"/api/projectes/{projecte_id}/segments/{segment_id}",
        json={"text_veu": "El forn de Cal Puig fa pa."},
    )

    assert resposta.status_code == 200
    assert resposta.json()["text_veu"] == "El forn de Cal Puig fa pa."

    resposta = client.patch(
        f"/api/projectes/{projecte_id}/segments/{segment_id}",
        json={"text_veu": "   "},
    )

    assert resposta.status_code == 200
    assert resposta.json()["text_veu"] is None


def test_api_serveix_l_audio_del_projecte(entorn, tmp_path):
    client, sessio = entorn
    audio = tmp_path / "gravacio.mp3"
    audio.write_bytes(b"ID3-audio")
    projecte_id = _projecte_amb_segments(sessio, ruta_fitxer=audio)

    resposta = client.get(f"/api/projectes/{projecte_id}/audio")

    assert resposta.status_code == 200
    assert resposta.content == b"ID3-audio"


def test_api_audio_sense_fitxer_retorna_404(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    assert client.get(f"/api/projectes/{projecte_id}/audio").status_code == 404


def test_exportar_subtitols_des_de_les_taules(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    srt = client.get(f"/api/projectes/{projecte_id}/exportar/srt")
    vtt = client.get(f"/api/projectes/{projecte_id}/exportar/vtt")

    assert srt.status_code == 200
    assert "00:00:00,000 --> 00:00:02,000" in srt.text
    assert vtt.status_code == 200
    assert vtt.text.startswith("WEBVTT")
