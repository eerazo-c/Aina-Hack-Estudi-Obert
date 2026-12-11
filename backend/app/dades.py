# Gestió de base de dades SQLite i carpetes de projectes.
# Crea la base de dades, les taules i les carpetes necessàries.

import sqlite3
from pathlib import Path

REPO_RACI = Path(__file__).resolve().parent.parent.parent
DB_RUTA = REPO_RACI / "dades" / "estudi.db"


def _conn():
    conn = sqlite3.connect(DB_RUTA)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def carpeta_projecte(id_projecte):
    carpeta = REPO_RACI / "dades" / "projectes" / id_projecte
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def crear_taules():
    conn = _conn()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS projectes (
                id TEXT PRIMARY KEY, mode TEXT NOT NULL, titol TEXT NOT NULL,
                creat_el TEXT NOT NULL, estat TEXT NOT NULL DEFAULT 'pendent', ruta_origen TEXT
            );
            CREATE TABLE IF NOT EXISTS segments (
                id INTEGER PRIMARY KEY AUTOINCREMENT, projecte_id TEXT NOT NULL,
                ordre INTEGER NOT NULL, inici REAL NOT NULL, fi REAL NOT NULL,
                text TEXT NOT NULL, dubte TEXT, editat INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (projecte_id) REFERENCES projectes(id)
            );
            CREATE INDEX IF NOT EXISTS idx_segments_projecte ON segments(projecte_id);
            CREATE TABLE IF NOT EXISTS signes (
                id INTEGER PRIMARY KEY AUTOINCREMENT, segment_id INTEGER NOT NULL,
                inici REAL NOT NULL, fi REAL NOT NULL, glosa TEXT, confianca REAL,
                revisar INTEGER NOT NULL DEFAULT 0, motiu TEXT, alternatives TEXT, triat TEXT,
                FOREIGN KEY (segment_id) REFERENCES segments(id)
            );
            CREATE INDEX IF NOT EXISTS idx_signes_segment ON signes(segment_id);
            CREATE TABLE IF NOT EXISTS sortides (
                id INTEGER PRIMARY KEY AUTOINCREMENT, projecte_id TEXT NOT NULL,
                tipus TEXT NOT NULL, variant TEXT, veu TEXT, ruta TEXT,
                FOREIGN KEY (projecte_id) REFERENCES projectes(id)
            );
            CREATE INDEX IF NOT EXISTS idx_sortides_projecte ON sortides(projecte_id);
            CREATE TABLE IF NOT EXISTS indicadors_informe (
                id INTEGER PRIMARY KEY AUTOINCREMENT, projecte_id TEXT NOT NULL,
                indicador TEXT NOT NULL, abans REAL NOT NULL, despres REAL,
                arreglable INTEGER NOT NULL DEFAULT 0, arreglat INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (projecte_id) REFERENCES projectes(id)
            );
        """)
        conn.commit()
    finally:
        conn.close()


def obtenir_projecte(id_projecte):
    conn = _conn()
    try:
        fila = conn.execute("SELECT * FROM projectes WHERE id = ?", (id_projecte,)).fetchone()
        return dict(fila) if fila else None
    finally:
        conn.close()


def llistar_projectes():
    conn = _conn()
    try:
        files = conn.execute("SELECT * FROM projectes ORDER BY creat_el DESC").fetchall()
        return [dict(f) for f in files]
    finally:
        conn.close()


def crear_projecte(id_projecte, mode, titol):
    from datetime import datetime, timezone
    ruta_origen = str(carpeta_projecte(id_projecte) / "origen")
    carpeta_projecte(id_projecte)
    conn = _conn()
    try:
        conn.execute(
            "INSERT INTO projectes (id, mode, titol, creat_el, estat, ruta_origen) VALUES (?,?,?,?,?,?)",
            (id_projecte, mode, titol, datetime.now(timezone.utc).isoformat(), "pendent", ruta_origen),
        )
        conn.commit()
        return obtenir_projecte(id_projecte)
    finally:
        conn.close()


def actualitzar_projecte_estat(id_projecte, estat):
    conn = _conn()
    try:
        conn.execute("UPDATE projectes SET estat = ? WHERE id = ?", (estat, id_projecte))
        conn.commit()
    finally:
        conn.close()


def obtenir_segments(id_projecte):
    conn = _conn()
    try:
        files = conn.execute("SELECT * FROM segments WHERE projecte_id = ? ORDER BY ordre", (id_projecte,)).fetchall()
        return [dict(f) for f in files]
    finally:
        conn.close()


def crear_segment(id_projecte, ordre, inici, fi, text, dubte=None):
    conn = _conn()
    try:
        cursor = conn.execute(
            "INSERT INTO segments (projecte_id, ordre, inici, fi, text, dubte, editat) VALUES (?,?,?,?,?,?,?)",
            (id_projecte, ordre, inici, fi, text, dubte, 0),
        )
        conn.commit()
        return obtenir_segment(cursor.lastrowid)
    finally:
        conn.close()


def obtenir_segment(id_segment):
    conn = _conn()
    try:
        fila = conn.execute("SELECT * FROM segments WHERE id = ?", (id_segment,)).fetchone()
        return dict(fila) if fila else None
    finally:
        conn.close()


def actualitzar_segment(id_segment, **kwargs):
    validos = {"text", "inici", "fi"}
    camps = {k: v for k, v in kwargs.items() if k in validos and v is not None}
    if not camps:
        return obtenir_segment(id_segment)
    camps["editat"] = 1
    set_clause = ", ".join(f"{k} = ?" for k in camps)
    valors = list(camps.values()) + [id_segment]
    conn = _conn()
    try:
        conn.execute(f"UPDATE segments SET {set_clause} WHERE id = ?", valors)
        conn.commit()
        return obtenir_segment(id_segment)
    finally:
        conn.close()


def obtenir_signes(id_segment):
    conn = _conn()
    try:
        files = conn.execute("SELECT * FROM signes WHERE segment_id = ?", (id_segment,)).fetchall()
        return [dict(f) for f in files]
    finally:
        conn.close()


def actualitzar_signe(id_signe, triat):
    conn = _conn()
    try:
        conn.execute("UPDATE signes SET triat = ? WHERE id = ?", (triat, id_signe))
        conn.commit()
        return obtenir_signe(id_signe)
    finally:
        conn.close()


def obtenir_signe(id_signe):
    conn = _conn()
    try:
        fila = conn.execute("SELECT * FROM signes WHERE id = ?", (id_signe,)).fetchone()
        return dict(fila) if fila else None
    finally:
        conn.close()


def registrar_sortida(id_projecte, tipus, variant, veu, ruta):
    conn = _conn()
    try:
        conn.execute(
            "INSERT INTO sortides (projecte_id, tipus, variant, veu, ruta) VALUES (?,?,?,?,?)",
            (id_projecte, tipus, variant, veu, ruta),
        )
        conn.commit()
    finally:
        conn.close()


def obtenir_sortides(id_projecte):
    conn = _conn()
    try:
        files = conn.execute("SELECT * FROM sortides WHERE projecte_id = ?", (id_projecte,)).fetchall()
        return [dict(f) for f in files]
    finally:
        conn.close()
