# Processament d'un vídeo signat (Signa) cap a segments amb signes.
# Fa d'adaptador entre el motor LSC (MediaPipe + DTW) i el model de dades de PONT.

from pathlib import Path
import json

from app.sign_language.configuracio import RUTA_MODELS

RUTA_VOCABULARI_MODEL = RUTA_MODELS / "vocabulari.json"

# Glosa especial de l'editor quan cap de les alternatives proposades és la bona.
GLOSA_ALTRES = "ALTRES"

# Missatge únic per quan el motor encara no té model: l'usuari ha de saber què falta.
MISSATGE_SENSE_MODEL = (
    "El model de LSC encara no està entrenat. No podem reconèixer els signes del vídeo."
)

# Part mínima del vídeo amb les mans visibles per poder-hi buscar signes.
# El motor ja calcula aquest valor; per sota, el problema és la gravació (llum o enquadrament).
MANS_VISIBLES_MINIMES = 0.3


def processar_signa(ruta_fitxer: str | None = None) -> list[dict]:
    """Reconeix els signes d'un vídeo i els converteix en segments per a l'editor."""
    if not ruta_fitxer:
        raise ValueError("El projecte no té cap vídeo per reconèixer.")
    ruta = Path(ruta_fitxer)
    if not ruta.exists():
        raise ValueError("No s'ha trobat el vídeo del projecte al disc.")

    # La importació és aquí perquè MediaPipe triga a carregar-se i només cal en aquest mode.
    try:
        from app.sign_language.prediccio import ReconeixedorLSC

        reconeixedor = ReconeixedorLSC()
    except FileNotFoundError as error:
        raise ValueError(MISSATGE_SENSE_MODEL) from error
    except (ImportError, OSError, RuntimeError) as error:
        raise ValueError(f"No s'ha pogut iniciar el reconeixement de signes: {error}") from error

    try:
        resultat = reconeixedor.prediu_video(ruta)
    except (ValueError, OSError, RuntimeError) as error:
        raise ValueError(f"No s'ha pogut analitzar el vídeo: {error}") from error

    # Sense mans no hi ha res a reconèixer: és un problema del vídeo, no un signe dubtós.
    if float(resultat.get("mans_visibles") or 0.0) < MANS_VISIBLES_MINIMES:
        raise ValueError(
            "No s'ha detectat cap mà al vídeo. Comprova la llum i l'enquadrament: "
            "les mans i les espatlles han de quedar dins del marc."
        )

    return segments_del_resultat(resultat)


def segments_del_resultat(resultat: dict) -> list[dict]:
    """Passa el resultat del motor LSC al format de segments i signes de la base de dades.

    El motor (prediccio.adapta_resultat) ja retorna `segments` amb el text català
    resolt pel vocabulari; aquí només es normalitzen els camps de la base de dades.
    Si el motor no troba cap signe no és un error: es retorna un segment buit
    marcat amb `dubte` perquè la persona el revisi a l'editor.
    """
    segments = []
    for segment in resultat.get("segments") or []:
        segments.append(
            {
                "inici": round(float(segment.get("inici") or 0.0), 2),
                "fi": round(float(segment.get("fi") or 0.0), 2),
                "text": segment.get("text") or "",
                "dubte": segment.get("dubte"),
                "signes": [dades_signe(signe) for signe in segment.get("signes") or []],
            }
        )

    if segments:
        return segments

    return [
        {
            "inici": 0.0,
            "fi": round(float(resultat.get("durada") or 0.0), 2),
            "text": "",
            "dubte": "confianca_baixa",
            "signes": [],
        }
    ]


def dades_signe(signe: dict) -> dict:
    """Normalitza un signe del motor LSC als camps de la taula `signes`."""
    return {
        "inici": round(float(signe.get("inici") or 0.0), 2),
        "fi": round(float(signe.get("fi") or 0.0), 2),
        "glosa": signe.get("glosa") or "?",
        "confianca": round(float(signe.get("confianca") or 0.0), 3),
        "revisar": bool(signe.get("revisar")),
        "motiu": signe.get("motiu") or None,
        "alternatives": signe.get("alternatives") or [],
        "triat": None,
    }


def text_de_glosa(glosa: str) -> str:
    """Retorna el text català d'una glosa del vocabulari del model.

    Si la glosa no consta al vocabulari (o és la de «cap d'aquests»), es retorna
    el que correspongui: la mateixa glosa o un text buit perquè s'escrigui a mà.
    """
    if not glosa or glosa == "?" or glosa == GLOSA_ALTRES:
        return ""
    try:
        vocabulari = json.loads(RUTA_VOCABULARI_MODEL.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return glosa
    return vocabulari.get(glosa) or glosa

