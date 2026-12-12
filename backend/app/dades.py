# Configuració de SQLAlchemy amb SQLite, models del projecte (segments i signes)
# i carpetes persistents. Els segments són la font de veritat de l'editor.

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import time
import uuid

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text, create_engine, text
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

URL_BD_PER_DEFECTE = "sqlite:////app/data/ainahack.db"
URL_BD = os.getenv("DATABASE_URL", URL_BD_PER_DEFECTE)
DIRECTORI_PUJADES = Path(os.getenv("DIRECTORI_PUJADES", "/app/data/pujades"))
# Una carpeta per projecte amb el que s'ha publicat: HTML de la Pàgina Oberta,
# els subtítols, el vídeo i el QR. És el que serveix GET /p/{id}.
DIRECTORI_PROJECTES = Path(os.getenv("DIRECTORI_PROJECTES", "/app/data/projectes"))

# El consentiment de gravació promet que l'original s'esborra als 30 dies.
DIES_CONSERVACIO_PUJADES = 30
SEGONS_PER_DIA = 86400


def directori_publicat(projecte_id: str) -> Path:
    """Carpeta pública d'un projecte (el que genera publicar i serveix /p/{id})."""
    return DIRECTORI_PROJECTES / projecte_id / "publicat"


def _assegurar_directoris() -> None:
    """Crea els directoris de la base de dades i de pujades si no existeixen."""
    if URL_BD.startswith("sqlite:///"):
        ruta_bd = URL_BD.removeprefix("sqlite:///")
        if ruta_bd and ruta_bd != ":memory:":
            Path(ruta_bd).parent.mkdir(parents=True, exist_ok=True)
    DIRECTORI_PUJADES.mkdir(parents=True, exist_ok=True)
    DIRECTORI_PROJECTES.mkdir(parents=True, exist_ok=True)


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

        files = connexio.execute(text("PRAGMA table_info(segments)")).fetchall()
        columnes = {fila[1] for fila in files}
        if "text_veu" not in columnes:
            connexio.execute(text("ALTER TABLE segments ADD COLUMN text_veu TEXT"))


class Segment(Base):
    """Tros de text del projecte amb els seus temps; en mode signa porta els signes."""

    __tablename__ = "segments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    projecte_id = Column(String, ForeignKey("projectes.id"), nullable=False, index=True)
    ordre = Column(Integer, nullable=False, default=0)
    inici = Column(Float, nullable=False, default=0.0)
    fi = Column(Float, nullable=False, default=0.0)
    text = Column(Text, nullable=False, default="")
    # Com s'ha de llegir el text en veu alta (números, dates…). Si és NULL, text.
    text_veu = Column(Text, nullable=True)
    dubte = Column(String, nullable=True)
    editat = Column(Integer, nullable=False, default=0)

    signes = relationship(
        "Signe",
        cascade="all, delete-orphan",
        order_by="Signe.inici",
        lazy="selectin",
    )


class Signe(Base):
    """Signe reconegut dins d'un segment: glosa, confiança i alternatives a triar."""

    __tablename__ = "signes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    segment_id = Column(Integer, ForeignKey("segments.id"), nullable=False, index=True)
    inici = Column(Float, nullable=False, default=0.0)
    fi = Column(Float, nullable=False, default=0.0)
    glosa = Column(String, nullable=False, default="?")
    confianca = Column(Float, nullable=False, default=0.0)
    revisar = Column(Integer, nullable=False, default=0)
    motiu = Column(String, nullable=True)
    alternatives = Column(Text, nullable=True)  # JSON: [{"glosa", "confianca"}]
    triat = Column(String, nullable=True)


class Sortida(Base):
    """Fitxer generat en publicar: subtítols, vídeo, veu, lectura fàcil o Pàgina Oberta."""

    __tablename__ = "sortides"

    id = Column(Integer, primary_key=True, autoincrement=True)
    projecte_id = Column(String, ForeignKey("projectes.id"), nullable=False, index=True)
    tipus = Column(String, nullable=False)  # srt | vtt | video | audio | lectura_facil | pagina_oberta
    variant = Column(String, nullable=True)
    veu = Column(String, nullable=True)
    ruta = Column(String, nullable=False)


class IndicadorInforme(Base):
    """Un indicador de l'informe d'accessibilitat d'un projecte."""

    __tablename__ = "indicadors_informe"

    id = Column(Integer, primary_key=True, autoincrement=True)
    projecte_id = Column(String, ForeignKey("projectes.id"), nullable=False, index=True)
    indicador = Column(String, nullable=False)
    abans = Column(Float, nullable=False, default=0.0)
    despres = Column(Float, nullable=True)
    arreglable = Column(Integer, nullable=False, default=0)
    arreglat = Column(Integer, nullable=False, default=0)


def desar_segments(bd, projecte_id: str, segments: list[dict]) -> list[Segment]:
    """Substitueix els segments del projecte pels que arriben del processament.

    Cada diccionari accepta inici, fi, text, dubte i, en mode signa, una llista
    `signes` amb inici, fi, glosa, confianca, revisar, motiu, alternatives i triat.
    """
    # S'esborren els segments previs amb l'ORM perquè també se n'emportin els signes.
    for anterior in bd.query(Segment).filter(Segment.projecte_id == projecte_id).all():
        bd.delete(anterior)
    bd.flush()

    desats = []
    for ordre, dades in enumerate(segments):
        segment = Segment(
            projecte_id=projecte_id,
            ordre=ordre,
            inici=round(float(dades.get("inici") or 0.0), 2),
            fi=round(float(dades.get("fi") or 0.0), 2),
            text=dades.get("text") or "",
            text_veu=dades.get("text_veu"),
            dubte=dades.get("dubte"),
            editat=1 if dades.get("editat") else 0,
        )
        for signe_dades in dades.get("signes") or []:
            alternatives = signe_dades.get("alternatives") or []
            segment.signes.append(
                Signe(
                    inici=round(float(signe_dades.get("inici") or 0.0), 2),
                    fi=round(float(signe_dades.get("fi") or 0.0), 2),
                    glosa=signe_dades.get("glosa") or "?",
                    confianca=round(float(signe_dades.get("confianca") or 0.0), 3),
                    revisar=1 if signe_dades.get("revisar") else 0,
                    motiu=signe_dades.get("motiu"),
                    alternatives=json.dumps(alternatives, ensure_ascii=False),
                    triat=signe_dades.get("triat"),
                )
            )
        bd.add(segment)
        desats.append(segment)
    bd.commit()
    for segment in desats:
        bd.refresh(segment)
    return desats


def segment_a_diccionari(segment: Segment) -> dict:
    """Converteix un segment de la base de dades al format que retorna l'API."""
    dades = {
        "id": segment.id,
        "projecte_id": segment.projecte_id,
        "ordre": segment.ordre,
        "inici": segment.inici,
        "fi": segment.fi,
        "text": segment.text,
        "text_veu": segment.text_veu,
        "dubte": segment.dubte,
        "editat": bool(segment.editat),
    }
    if segment.signes:
        dades["signes"] = [signe_a_diccionari(signe) for signe in segment.signes]
    return dades


def desar_sortida(bd, projecte_id: str, tipus: str, ruta, variant: str | None = None,
                  veu: str | None = None) -> Sortida:
    """Desa (o substitueix) la sortida d'un tipus: publicar dos cops no duplica files."""
    bd.query(Sortida).filter(Sortida.projecte_id == projecte_id, Sortida.tipus == tipus).delete()
    sortida = Sortida(projecte_id=projecte_id, tipus=tipus, ruta=str(ruta), variant=variant, veu=veu)
    bd.add(sortida)
    bd.commit()
    bd.refresh(sortida)
    return sortida


def signe_a_diccionari(signe: Signe) -> dict:
    """Converteix un signe de la base de dades al format que retorna l'API."""
    alternatives = []
    if signe.alternatives:
        try:
            alternatives = json.loads(signe.alternatives)
        except json.JSONDecodeError:
            alternatives = []
    return {
        "id": signe.id,
        "segment_id": signe.segment_id,
        "inici": signe.inici,
        "fi": signe.fi,
        "glosa": signe.glosa,
        "confianca": signe.confianca,
        "revisar": bool(signe.revisar),
        "motiu": signe.motiu,
        "alternatives": alternatives,
        "triat": signe.triat,
    }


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


def esborrar_pujades_antigues(dies: int = DIES_CONSERVACIO_PUJADES) -> list[str]:
    """Esborra les pujades més antigues que `dies` i retorna els projectes afectats.

    El consentiment de gravació promet que l'original s'esborra als 30 dies; això
    ho compleix. Els segments i les sortides ja publicades es queden a la base de
    dades i a `publicat/`: només desapareix el fitxer original que va pujar la persona.
    """
    if not DIRECTORI_PUJADES.is_dir():
        return []

    limit = time.time() - dies * SEGONS_PER_DIA
    esborrats = [
        carpeta.name
        for carpeta in DIRECTORI_PUJADES.iterdir()
        if carpeta.is_dir() and carpeta.stat().st_mtime < limit
    ]
    if not esborrats:
        return []

    for identificador in esborrats:
        shutil.rmtree(DIRECTORI_PUJADES / identificador, ignore_errors=True)

    # El projecte es queda, però ja no té fitxer d'origen: no s'hi pot tornar a processar.
    bd = SessioLocal()
    try:
        bd.query(Projecte).filter(Projecte.id.in_(esborrats)).update(
            {"ruta_fitxer": None}, synchronize_session=False
        )
        bd.commit()
    finally:
        bd.close()
    return esborrats
