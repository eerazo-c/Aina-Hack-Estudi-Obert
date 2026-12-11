"""Proves del flux de Signa: adaptador del motor LSC i API de segments i signes.

No necessiten MediaPipe ni cap model entrenat: el reconeixement se substitueix
per un doble i l'API treballa amb una SQLite en memòria.
"""

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.processos.signa as modul_signa
import app.sign_language.prediccio as prediccio
from app.dades import Base, Segment, desar_segments, obtenir_bd
from app.main import app
from app.processos.signa import (
    MISSATGE_SENSE_MODEL,
    processar_signa,
    segments_del_resultat,
    text_de_glosa,
)

# Sortida simulada del motor LSC (prediccio.adapta_resultat) per a les proves.
RESULTAT = {
    "estat": "revisar",
    "durada": 3.5,
    "mans_visibles": 0.9,
    "segments": [
        {
            "inici": 0.0,
            "fi": 1.2,
            "text": "Bon dia",
            "dubte": None,
            "signes": [
                {
                    "inici": 0.0,
                    "fi": 1.2,
                    "glosa": "LSC_BON_DIA",
                    "confianca": 0.91,
                    "revisar": False,
                    "motiu": None,
                    "alternatives": [{"glosa": "LSC_BON_DIA", "confianca": 0.91}],
                    "triat": None,
                }
            ],
        },
        {
            "inici": 1.4,
            "fi": 2.9,
            "text": "",
            "dubte": "confianca_baixa",
            "signes": [
                {
                    "inici": 1.4,
                    "fi": 2.9,
                    "glosa": "?",
                    "confianca": 0.0,
                    "revisar": True,
                    "motiu": "confianca_baixa",
                    "alternatives": [{"glosa": "LSC_HOLA", "confianca": 0.2}],
                    "triat": None,
                }
            ],
        },
    ],
}


@pytest.fixture
def entorn():
    """Client de l'API amb una base de dades SQLite en memòria i sessió per omplir-la."""
    motor = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=motor)
    sessio = sessionmaker(bind=motor, autoflush=False)

    def _bd():
        bd = sessio()
        try:
            yield bd
        finally:
            bd.close()

    app.dependency_overrides[obtenir_bd] = _bd
    try:
        yield TestClient(app), sessio
    finally:
        app.dependency_overrides.clear()


def _crea_projecte_signa(client) -> str:
    """Crea un projecte de mode Signa i en retorna l'identificador."""
    resposta = client.post("/api/projectes", json={"mode": "signa", "titol": "Prova signa"})
    assert resposta.status_code == 201
    return resposta.json()["id"]


def _desa_segments(sessio, projecte_id: str) -> list[dict]:
    """Desa els segments simulats i en retorna els identificadors de segment i signe."""
    bd = sessio()
    try:
        desar_segments(bd, projecte_id, segments_del_resultat(RESULTAT))
        segments = bd.query(Segment).filter_by(projecte_id=projecte_id).order_by(Segment.ordre)
        return [
            {"id": segment.id, "signes": [signe.id for signe in segment.signes]}
            for segment in segments
        ]
    finally:
        bd.close()


def test_adapta_el_resultat_del_motor_a_segments_i_signes():
    segments = segments_del_resultat(RESULTAT)

    assert [segment["text"] for segment in segments] == ["Bon dia", ""]
    assert segments[0]["dubte"] is None
    assert segments[0]["signes"][0]["glosa"] == "LSC_BON_DIA"
    assert segments[1]["dubte"] == "confianca_baixa"
    assert segments[1]["signes"][0]["revisar"] is True


def test_sense_signes_no_es_un_error_i_queda_per_revisar():
    segments = segments_del_resultat({"durada": 2.4, "segments": []})

    assert len(segments) == 1
    assert segments[0]["dubte"] == "confianca_baixa"
    assert segments[0]["signes"] == []
    assert segments[0]["fi"] == 2.4


def test_processar_signa_sense_fitxer_dona_error_en_catala():
    with pytest.raises(ValueError, match="no té cap vídeo"):
        processar_signa(None)


def test_processar_signa_amb_el_motor_simulat(tmp_path, monkeypatch):
    class ReconeixedorFals:
        def __init__(self, *_args, **_kwargs):
            pass

        def prediu_video(self, _ruta):
            return RESULTAT

    monkeypatch.setattr(prediccio, "ReconeixedorLSC", ReconeixedorFals)
    video = tmp_path / "signes.mp4"
    video.write_bytes(b"video simulat")

    segments = processar_signa(str(video))

    assert segments[0]["signes"][0]["glosa"] == "LSC_BON_DIA"
    assert segments[1]["dubte"] == "confianca_baixa"


def test_processar_signa_sense_model_dona_error_en_catala(tmp_path, monkeypatch):
    def _sense_model(*_args, **_kwargs):
        raise FileNotFoundError("El model LSC encara no està entrenat.")

    monkeypatch.setattr(prediccio, "ReconeixedorLSC", _sense_model)
    video = tmp_path / "signes.mp4"
    video.write_bytes(b"video simulat")

    with pytest.raises(ValueError, match=MISSATGE_SENSE_MODEL):
        processar_signa(str(video))


def test_processar_signa_sense_mans_explica_com_corregir_la_gravacio(tmp_path, monkeypatch):
    class ReconeixedorSenseMans:
        def __init__(self, *_args, **_kwargs):
            pass

        def prediu_video(self, _ruta):
            return {"estat": "sense_signes", "durada": 2.0, "mans_visibles": 0.0, "segments": []}

    monkeypatch.setattr(prediccio, "ReconeixedorLSC", ReconeixedorSenseMans)
    video = tmp_path / "signes.mp4"
    video.write_bytes(b"video simulat")

    with pytest.raises(ValueError, match="cap mà"):
        processar_signa(str(video))


def test_text_de_glosa_usa_el_vocabulari_del_model(tmp_path, monkeypatch):
    vocabulari = tmp_path / "vocabulari.json"
    vocabulari.write_text(json.dumps({"LSC_BON_DIA": "Bon dia"}), encoding="utf-8")
    monkeypatch.setattr(modul_signa, "RUTA_VOCABULARI_MODEL", vocabulari)

    assert text_de_glosa("LSC_BON_DIA") == "Bon dia"
    assert text_de_glosa("LSC_DESCONEGUT") == "LSC_DESCONEGUT"
    assert text_de_glosa("ALTRES") == ""


def test_api_segments_porta_els_signes_del_projecte(entorn):
    client, sessio = entorn
    projecte_id = _crea_projecte_signa(client)
    _desa_segments(sessio, projecte_id)

    resposta = client.get(f"/api/projectes/{projecte_id}/segments")

    assert resposta.status_code == 200
    segments = resposta.json()
    assert [segment["ordre"] for segment in segments] == [0, 1]
    assert segments[0]["signes"][0]["glosa"] == "LSC_BON_DIA"
    assert segments[0]["signes"][0]["alternatives"][0]["glosa"] == "LSC_BON_DIA"


def test_api_projecte_signa_sense_segments_no_retorna_dades_de_parla(entorn):
    client, _sessio = entorn
    projecte_id = _crea_projecte_signa(client)

    resposta = client.get(f"/api/projectes/{projecte_id}/segments")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_api_editar_segment_el_marca_com_a_editat(entorn):
    client, sessio = entorn
    projecte_id = _crea_projecte_signa(client)
    desats = _desa_segments(sessio, projecte_id)

    resposta = client.patch(
        f"/api/projectes/{projecte_id}/segments/{desats[1]['id']}",
        json={"text": "Hola a tothom"},
    )

    assert resposta.status_code == 200
    dades = resposta.json()
    assert dades["text"] == "Hola a tothom"
    assert dades["editat"] is True
    assert dades["dubte"] is None


def test_api_editar_segment_sense_canvis_retorna_error(entorn):
    client, sessio = entorn
    projecte_id = _crea_projecte_signa(client)
    desats = _desa_segments(sessio, projecte_id)

    resposta = client.patch(f"/api/projectes/{projecte_id}/segments/{desats[0]['id']}", json={})

    assert resposta.status_code == 400
    assert "canvi" in resposta.json()["error"]


def test_api_triar_signe_actualitza_el_text_del_segment(entorn, tmp_path, monkeypatch):
    client, sessio = entorn
    projecte_id = _crea_projecte_signa(client)
    desats = _desa_segments(sessio, projecte_id)
    signe_id = desats[1]["signes"][0]

    vocabulari = tmp_path / "vocabulari.json"
    vocabulari.write_text(json.dumps({"LSC_HOLA": "Hola"}), encoding="utf-8")
    monkeypatch.setattr(modul_signa, "RUTA_VOCABULARI_MODEL", vocabulari)

    resposta = client.patch(
        f"/api/projectes/{projecte_id}/signes/{signe_id}",
        json={"triat": "LSC_HOLA"},
    )

    assert resposta.status_code == 200
    assert resposta.json()["triat"] == "LSC_HOLA"
    assert resposta.json()["revisar"] is False
    segments = client.get(f"/api/projectes/{projecte_id}/segments").json()
    assert segments[1]["text"] == "Hola"


def test_api_triar_signe_d_un_altre_projecte_retorna_404(entorn):
    client, sessio = entorn
    projecte_id = _crea_projecte_signa(client)
    altre_projecte_id = _crea_projecte_signa(client)
    signe_id = _desa_segments(sessio, projecte_id)[0]["signes"][0]

    resposta = client.patch(
        f"/api/projectes/{altre_projecte_id}/signes/{signe_id}",
        json={"triat": "LSC_HOLA"},
    )

    assert resposta.status_code == 404
    assert resposta.json()["error"] == "No s'ha trobat el signe sol·licitat."
