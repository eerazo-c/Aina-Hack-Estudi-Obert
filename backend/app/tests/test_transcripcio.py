"""Proves del processament Parla: talls per silenci i marques de dubte dels segments."""

import pytest
from pydub import AudioSegment
from pydub.generators import Sine

import app.processos.transcripcio as transcripcio


def _audio_amb_dos_trossos(tmp_path, guany_db=0):
    """To + silenci + to: dos fragments amb veu separats per un silenci llarg."""
    to = Sine(440).to_audio_segment(duration=700).apply_gain(guany_db)
    silenci = AudioSegment.silent(duration=900)
    ruta = tmp_path / "prova.wav"
    (to + silenci + to).export(ruta, format="wav")
    return ruta


def _prepara_transcripcio(monkeypatch, text):
    """Substitueix l'API d'Aina: la prova no ha de sortir a la xarxa."""
    monkeypatch.setattr(transcripcio, "obtenir_client_aina", lambda: object())
    monkeypatch.setattr(
        transcripcio,
        "transcriure_fragment_aina",
        lambda ruta_wav, client=None: text,
    )


def test_detecta_dos_fragments_de_veu(tmp_path):
    fragments = transcripcio.tallar_per_silencis(str(_audio_amb_dos_trossos(tmp_path)))

    assert len(fragments) == 2
    assert fragments[0]["fi"] < fragments[1]["inici"]


def test_el_text_buit_es_marca_com_a_soroll(tmp_path, monkeypatch):
    _prepara_transcripcio(monkeypatch, "")

    resultat = transcripcio.transcriure_audio(str(_audio_amb_dos_trossos(tmp_path)))

    assert [segment["dubte"] for segment in resultat["segments"]] == ["soroll", "soroll"]


def test_un_audio_molt_fluix_es_marca_com_a_audio_baix(tmp_path, monkeypatch):
    _prepara_transcripcio(monkeypatch, "Bon dia.")

    resultat = transcripcio.transcriure_audio(
        str(_audio_amb_dos_trossos(tmp_path, guany_db=-45))
    )

    assert [segment["dubte"] for segment in resultat["segments"]] == ["audio_baix", "audio_baix"]


def test_un_audio_net_no_te_cap_dubte(tmp_path, monkeypatch):
    _prepara_transcripcio(monkeypatch, "Bon dia.")

    resultat = transcripcio.transcriure_audio(str(_audio_amb_dos_trossos(tmp_path)))

    assert [segment["dubte"] for segment in resultat["segments"]] == [None, None]


def test_un_fitxer_sense_audio_dona_un_error_clar(tmp_path):
    ruta = tmp_path / "sense-audio.mp4"
    ruta.write_bytes(b"")

    with pytest.raises(ValueError, match="no té cap pista d'àudio"):
        transcripcio.tallar_per_silencis(str(ruta))


def test_el_glossari_s_aplica_al_text(tmp_path, monkeypatch):
    _prepara_transcripcio(monkeypatch, "El forn de cal puig fa pa.")

    resultat = transcripcio.transcriure_audio(
        str(_audio_amb_dos_trossos(tmp_path)),
        glossari={"cal puig": "Cal Puig"},
    )

    assert resultat["segments"][0]["text"] == "El forn de Cal Puig fa pa."
