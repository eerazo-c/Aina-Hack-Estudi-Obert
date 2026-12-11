"""Peces compartides per les proves de l'API del producte."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.dades import Base, obtenir_bd
from app.main import app


@pytest.fixture
def entorn():
    """Client de l'API amb una base de dades SQLite en memòria i sessió per omplir-la.

    El client no obre el cicle de vida de l'aplicació, així que les proves no
    toquen la base de dades real ni la carpeta de dades.
    """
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
