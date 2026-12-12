"""Proves de l'informe d'accessibilitat (F11) i de «Arregla-ho»."""

import pytest

import app.dades as dades
from app.dades import Projecte, desar_segments
from app.informe import calcula_indicadors

SEGMENTS = [
    {"inici": 0.0, "fi": 2.0, "text": "Bon dia a tothom.", "dubte": None},
    {"inici": 2.0, "fi": 4.0, "text": "", "dubte": "confianca_baixa"},
    {
        "inici": 4.0,
        "fi": 6.0,
        "text": "Això és una frase bastant llarga que passa de la llargada recomanada per a una línia de subtítol.",
        "dubte": None,
    },
]


def _projecte_amb_segments(sessio) -> str:
    bd = sessio()
    try:
        bd.add(Projecte(id="p1", titol="Informe", mode="parla", estat="llest"))
        bd.commit()
        desar_segments(bd, "p1", SEGMENTS)
    finally:
        bd.close()
    return "p1"


def test_calcula_indicadors_amb_les_dades_del_projecte(entorn):
    _client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    bd = sessio()
    try:
        indicadors = {fila["indicador"]: fila for fila in calcula_indicadors(bd, projecte_id)}
    finally:
        bd.close()

    assert set(indicadors) == {"subtitols", "velocitat", "llargada", "dubtes", "audio", "facil", "clar"}
    # No hi ha cap sortida publicada: cal generar subtítols, veu i lectura fàcil.
    assert indicadors["subtitols"]["correcte"] is False
    # El segment buit (que a més té dubte) queda pendent de revisar a mà.
    assert indicadors["dubtes"]["abans"] == 1.0
    assert indicadors["llargada"]["correcte"] is False
    assert indicadors["audio"]["correcte"] is False and indicadors["audio"]["arreglable"] is True
    assert indicadors["facil"]["valor"] == "Falta la lectura fàcil"
    # Del que no podem arreglar sols, cap és arreglable.
    assert indicadors["velocitat"]["arreglable"] is False
    assert indicadors["clar"]["arreglable"] is False


def test_api_informe_retorna_els_indicadors(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    resposta = client.get(f"/api/projectes/{projecte_id}/informe")

    assert resposta.status_code == 200
    indicadors = resposta.json()
    assert len(indicadors) == 7
    assert indicadors[0]["nom"] == "Subtítols per a persones sordes"
    assert all("valor" in fila and "estat" in fila for fila in indicadors)


def test_api_informe_projecte_inexistent(entorn):
    client, _sessio = entorn
    resposta = client.get("/api/projectes/que-no-existeix/informe")
    assert resposta.status_code == 404


def test_arreglar_subtitols_genera_les_sortides(entorn, tmp_path, monkeypatch):
    client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    projecte_id = _projecte_amb_segments(sessio)

    resposta = client.post(f"/api/projectes/{projecte_id}/informe/subtitols/arregla")

    assert resposta.status_code == 200
    assert resposta.json()["arreglat"] is True
    carpeta = dades.directori_publicat(projecte_id)
    assert (carpeta / "subtitols.srt").is_file() and (carpeta / "subtitols.vtt").is_file()


def test_arreglar_un_indicador_que_cal_revisar_a_ma(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    resposta = client.post(f"/api/projectes/{projecte_id}/informe/velocitat/arregla")

    assert resposta.status_code == 400
    assert "no es pot arreglar sol" in resposta.json()["error"]


def test_arreglar_un_indicador_que_no_existeix(entorn):
    client, sessio = entorn
    projecte_id = _projecte_amb_segments(sessio)

    resposta = client.post(f"/api/projectes/{projecte_id}/informe/inventat/arregla")

    assert resposta.status_code == 400
    assert "no existeix" in resposta.json()["error"]
