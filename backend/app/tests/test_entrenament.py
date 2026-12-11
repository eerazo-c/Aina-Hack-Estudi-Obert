"""Proves de l'entrenament quan falta vocabulari o només hi ha una persona.

El flux de Signa ha de poder provar-se amb mig vocabulari; amb `estricte=True`
l'entrenament ha de continuar negant-se a crear un model que no es pot avaluar.
"""

import json

import numpy as np
import pytest

from app.sign_language.entrenament import entrena
from app.sign_language.prediccio import ReconeixedorLSC

VOCABULARI = {"LSC_HOLA": "Hola", "LSC_ADEU": "Adéu", "LSC_AIGUA": "Aigua"}


def _desa_presa(carpeta, glosa, persona, numero):
    """Desa una presa processada com les que deixa `processament.processa_carpeta`."""
    (carpeta / glosa).mkdir(parents=True, exist_ok=True)
    punts = np.random.default_rng(numero).normal(size=(40, 150)).astype(np.float32)
    np.savez_compressed(
        carpeta / glosa / f"{persona}_{numero:02d}.npz",
        punts=punts,
        metadades=json.dumps({"persona": persona, "signe": glosa}),
    )


@pytest.fixture
def entorn(tmp_path):
    """Vocabulari de tres signes amb gravacions de dos signes i una sola persona."""
    ruta_vocabulari = tmp_path / "vocabulari.json"
    ruta_vocabulari.write_text(json.dumps(VOCABULARI), encoding="utf-8")
    processades = tmp_path / "processed"
    for numero in range(3):
        _desa_presa(processades, "LSC_HOLA", "P01", numero)
        _desa_presa(processades, "LSC_ADEU", "P01", numero)
    return tmp_path, ruta_vocabulari, processades


def test_entrena_amb_els_signes_que_hi_ha(entorn):
    tmp_path, ruta_vocabulari, processades = entorn

    resultat = entrena(processades, tmp_path / "models", ruta_vocabulari)

    assert resultat["estat"] == "model_desar"
    assert resultat["signes"] == 2
    assert resultat["sense_gravacions"] == ["LSC_AIGUA"]
    assert resultat["amb_una_sola_persona"] == ["LSC_ADEU", "LSC_HOLA"]
    assert resultat["avaluacio"]["estat"] == "dades_insuficients"

    vocabulari_model = json.loads((tmp_path / "models" / "vocabulari.json").read_text(encoding="utf-8"))
    assert set(vocabulari_model) == {"LSC_HOLA", "LSC_ADEU"}
    assert ReconeixedorLSC(tmp_path / "models").vocabulari["LSC_HOLA"] == "Hola"


def test_estricte_no_crea_model_si_falta_un_signe(entorn):
    tmp_path, ruta_vocabulari, processades = entorn

    with pytest.raises(ValueError, match="Falten vídeos processats"):
        entrena(processades, tmp_path / "models", ruta_vocabulari, estricte=True)

    assert not (tmp_path / "models" / "model_lsc.npz").exists()


def test_estricte_no_crea_model_amb_una_sola_persona(tmp_path):
    ruta_vocabulari = tmp_path / "vocabulari.json"
    ruta_vocabulari.write_text(json.dumps({"LSC_HOLA": "Hola"}), encoding="utf-8")
    processades = tmp_path / "processed"
    for numero in range(3):
        _desa_presa(processades, "LSC_HOLA", "P01", numero)

    with pytest.raises(ValueError, match="dues persones"):
        entrena(processades, tmp_path / "models", ruta_vocabulari, estricte=True)

    assert not (tmp_path / "models" / "model_lsc.npz").exists()
