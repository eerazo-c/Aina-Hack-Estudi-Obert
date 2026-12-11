"""Proves de la neteja de pujades: el consentiment promet esborrar l'original als 30 dies."""

import os
import time

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.dades as dades
from app.dades import Base, Projecte


def _prepara_entorn(tmp_path, monkeypatch):
    """Base de dades en memòria i carpeta de pujades temporal."""
    motor = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=motor)
    sessio = sessionmaker(bind=motor)
    monkeypatch.setattr(dades, "DIRECTORI_PUJADES", tmp_path)
    monkeypatch.setattr(dades, "SessioLocal", sessio)
    return sessio


def test_esborra_la_pujada_de_mes_de_30_dies(tmp_path, monkeypatch):
    sessio = _prepara_entorn(tmp_path, monkeypatch)
    vella = tmp_path / "projecte-vell"
    nova = tmp_path / "projecte-nou"
    for carpeta in (vella, nova):
        carpeta.mkdir()
        (carpeta / "video.mp4").write_bytes(b"video")
    fa_31_dies = time.time() - 31 * 86400
    os.utime(vella, (fa_31_dies, fa_31_dies))

    bd = sessio()
    bd.add(Projecte(id="projecte-vell", titol="Vell", mode="signa", estat="llest",
                    ruta_fitxer=str(vella / "video.mp4")))
    bd.commit()
    bd.close()

    esborrats = dades.esborrar_pujades_antigues()

    assert esborrats == ["projecte-vell"]
    assert not vella.exists()
    assert (nova / "video.mp4").exists()
    bd = sessio()
    try:
        projecte = bd.query(Projecte).filter(Projecte.id == "projecte-vell").first()
        assert projecte.ruta_fitxer is None
    finally:
        bd.close()


def test_sense_pujades_antigues_no_esborra_res(tmp_path, monkeypatch):
    _prepara_entorn(tmp_path, monkeypatch)
    assert dades.esborrar_pujades_antigues() == []
