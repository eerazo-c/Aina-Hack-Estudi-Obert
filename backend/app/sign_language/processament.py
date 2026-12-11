"""Processa els vídeos de les categories LSC i desa landmarks temporals reutilitzables."""
import json
import re
from pathlib import Path
from urllib.error import URLError

import cv2
import numpy as np

from .configuracio import CODI_LLENGUA, RUTA_CRUES, RUTA_PROCESSADES, RUTA_VOCABULARI
from .lsc_reconeixement.lsc.punts import crear_detectors, extreure_punts

EXTENSIONS_VIDEO = {".mp4", ".mov", ".avi", ".mkv"}


def carrega_vocabulari(ruta=RUTA_VOCABULARI):
    """Llegeix el mapa d'identificador a text català i comprova'n el format."""
    ruta = Path(ruta)
    if not ruta.exists():
        raise ValueError(f"No existeix el vocabulari: {ruta}")
    vocabulari = json.loads(ruta.read_text(encoding="utf-8"))
    if not isinstance(vocabulari, dict) or not vocabulari:
        raise ValueError("El vocabulari està buit o no té el format identificador:text.")
    if any(not isinstance(clau, str) or not isinstance(text, str) or not text.strip()
           for clau, text in vocabulari.items()):
        raise ValueError("Cada identificador del vocabulari ha de tenir un text català no buit.")
    if any(not re.fullmatch(rf"{CODI_LLENGUA}_[A-Z0-9]+(?:_[A-Z0-9]+)*", clau)
           for clau in vocabulari):
        raise ValueError(f"Cada identificador ha d'estar prefixat amb {CODI_LLENGUA}_ i usar majúscules sense accents.")
    return vocabulari


def processa_video(ruta_video, detectors=None):
    """Extreu 150 landmarks de mà i cos per fotograma i retorna també la visibilitat."""
    detectors_propis = detectors is None
    if detectors_propis:
        detectors = crear_detectors()
    try:
        punts, visibles = extreure_punts(ruta_video, detectors)
    finally:
        if detectors_propis:
            for detector in detectors:
                detector.close()
    return punts, visibles


def durada_video(ruta_video):
    """Retorna la durada del clip en segons, arrodonida com requereix PONT."""
    captura = cv2.VideoCapture(str(ruta_video))
    try:
        if not captura.isOpened():
            raise ValueError(f"No es pot llegir el vídeo: {Path(ruta_video).name}")
        fps = captura.get(cv2.CAP_PROP_FPS)
        fotogrames = captura.get(cv2.CAP_PROP_FRAME_COUNT)
        return round(fotogrames / fps, 2) if fps > 0 else 0.0
    finally:
        captura.release()


def _persona_del_nom(nom):
    """Obté l'identificador de persona del patró recomanat personaNN_tomaNN."""
    persona, separador, presa = nom.rpartition("_")
    return persona if separador and presa.isdigit() else nom


def prepara_carpetes(ruta_crues=RUTA_CRUES, vocabulari=None):
    """Assegura una carpeta de gravacions per a cada identificador del vocabulari."""
    ruta_crues = Path(ruta_crues)
    ruta_crues.mkdir(parents=True, exist_ok=True)
    vocabulari = vocabulari or carrega_vocabulari()
    for etiqueta in vocabulari:
        (ruta_crues / etiqueta).mkdir(exist_ok=True)
    extres = sorted(p.name for p in ruta_crues.iterdir() if p.is_dir() and p.name not in vocabulari)
    if extres:
        raise ValueError(f"Hi ha carpetes que no consten al vocabulari: {', '.join(extres)}")
    return {etiqueta: ruta_crues / etiqueta for etiqueta in vocabulari}


def processa_carpeta(ruta_crues=RUTA_CRUES, ruta_sortida=RUTA_PROCESSADES, ruta_vocabulari=RUTA_VOCABULARI):
    """Recorre les categories declarades, ignora fitxers aliens i desa punts per presa."""
    ruta_crues, ruta_sortida = Path(ruta_crues), Path(ruta_sortida)
    vocabulari = carrega_vocabulari(ruta_vocabulari)
    carpetes = prepara_carpetes(ruta_crues, vocabulari)
    recompte = {etiqueta: 0 for etiqueta in vocabulari}
    errors = []
    videos = [(etiqueta, video) for etiqueta, carpeta in carpetes.items()
              for video in sorted(carpeta.iterdir())
              if video.is_file() and video.suffix.lower() in EXTENSIONS_VIDEO]
    informe_path = ruta_sortida / "informe.json"
    if not videos:
        informe = {"estat": "sense_videos", "gravacions_per_signe": recompte,
                   "gravacions_processades": 0, "errors": [], "fitxer": None}
        ruta_sortida.mkdir(parents=True, exist_ok=True)
        informe_path.write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
        raise ValueError("No hi ha vídeos a data/raw/<IDENTIFICADOR>/. Les carpetes ja estan preparades; afegeix-hi gravacions.")

    detectors = None
    try:
        detectors = crear_detectors()
        for etiqueta, video in videos:
            try:
                punts, visibles = processa_video(video, detectors)
                if not visibles.any():
                    raise ValueError("MediaPipe no ha detectat cap mà en el vídeo.")
                carpeta_sortida = ruta_sortida / etiqueta
                carpeta_sortida.mkdir(parents=True, exist_ok=True)
                ruta_punts = carpeta_sortida / f"{video.stem}.npz"
                metadades = {"persona": _persona_del_nom(video.stem), "signe": etiqueta,
                             "fitxer_origen": str(video), "mans_visibles": round(float(visibles.mean()), 3)}
                np.savez_compressed(ruta_punts, punts=punts,
                                    metadades=json.dumps(metadades, ensure_ascii=False))
                recompte[etiqueta] += 1
            except (ValueError, OSError, cv2.error) as error:
                errors.append({"fitxer": str(video), "error": str(error)})
    except (OSError, URLError, RuntimeError) as error:
        raise ValueError(f"No s'han pogut iniciar els detectors de MediaPipe. Comprova la connexió per descarregar els models locals: {error}") from error
    finally:
        if detectors:
            for detector in detectors:
                detector.close()

    total = sum(recompte.values())
    informe = {"estat": "llest" if total else "sense_videos_valids",
               "gravacions_per_signe": recompte, "gravacions_processades": total,
               "errors": errors, "fitxer": str(ruta_sortida)}
    ruta_sortida.mkdir(parents=True, exist_ok=True)
    informe_path.write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
    if not total:
        raise ValueError("No s'ha pogut processar cap vídeo. Consulta data/processed/informe.json.")
    return informe


if __name__ == "__main__":
    try:
        print(json.dumps(processa_carpeta(), ensure_ascii=False, indent=2))
    except (ValueError, json.JSONDecodeError) as error:
        raise SystemExit(str(error)) from error
