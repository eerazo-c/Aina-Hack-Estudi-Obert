# Configuració de SQLAlchemy amb SQLite, model Projecte i carpetes persistents del projecte.

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import uuid

from sqlalchemy import Column, DateTime, String, Text, create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

URL_BD_PER_DEFECTE = "sqlite:////app/data/ainahack.db"
URL_BD = os.getenv("DATABASE_URL", URL_BD_PER_DEFECTE)
DIRECTORI_PUJADES = Path(os.getenv("DIRECTORI_PUJADES", "/app/data/pujades"))


def _assegurar_directoris() -> None:
    """Crea els directoris de la base de dades i de pujades si no existeixen."""
    if URL_BD.startswith("sqlite:///"):
        ruta_bd = URL_BD.removeprefix("sqlite:///")
        if ruta_bd and ruta_bd != ":memory:":
            Path(ruta_bd).parent.mkdir(parents=True, exist_ok=True)
    DIRECTORI_PUJADES.mkdir(parents=True, exist_ok=True)


_assegurar_directoris()

arguments_connexio = {"check_same_thread": False} if URL_BD.startswith("sqlite") else {}
motor = create_engine(URL_BD, connect_args=arguments_connexio)
SessioLocal = sessionmaker(autocommit=False, autoflush=False, bind=motor)
Base = declarative_base()


class Projecte(Base):
    """Model persistent d'un projecte audiovisual o de text a Estudi Obert."""

    __tablename__ = "projectes"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    titol = Column(String, nullable=False)
    mode = Column(String, nullable=False, default="parla")
    estat = Column(String, nullable=False, default="creat")
    ruta_fitxer = Column(String, nullable=True)
    glossari_json = Column(Text, nullable=True)
    resultat_json = Column(Text, nullable=True)
    missatge_error = Column(String, nullable=True)
    creat_el = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    @property
    def glossari(self) -> dict[str, str] | None:
        """Retorna el glossari desserialitzat si existeix."""
        if not self.glossari_json:
            return None
        return json.loads(self.glossari_json)


def _migrar_columnes_sqlite() -> None:
    """Afegeix columnes noves a taules SQLite existents sense perdre dades."""
    if not URL_BD.startswith("sqlite"):
        return
    with motor.begin() as connexio:
        files = connexio.execute(text("PRAGMA table_info(projectes)")).fetchall()
        columnes = {fila[1] for fila in files}
        if "glossari_json" not in columnes:
            connexio.execute(text("ALTER TABLE projectes ADD COLUMN glossari_json TEXT"))


def inicialitzar_bd() -> None:
    """Inicialitza les carpetes necessàries i crea les taules a SQLite."""
    _assegurar_directoris()
    Base.metadata.create_all(bind=motor)
    _migrar_columnes_sqlite()


def obtenir_bd():
    """Proporciona una sessió de base de dades per petició i la tanca en acabar."""
    bd = SessioLocal()
    try:
        yield bd
    finally:
        bd.close()
