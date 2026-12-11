"""Pas 1: vídeo -> punts clau de les mans i el cos amb MediaPipe."""
import os
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import time
import urllib.request

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

from . import config

CARPETA_MODELS = Path(__file__).parent.parent / "models"


@contextmanager
def sense_missatges_interns():
    """Amaga el que MediaPipe (LiteRT) escriu directament a la terminal.

    Són avisos interns ("INFO: ...", "W0000 ...") que no ajuden i embruten la
    terminal. Els errors de veritat no es perden: arriben com a excepcions de Python.
    Es fa redirigint la sortida d'errors del sistema, perquè vénen de codi en C++.
    """
    sys.stderr.flush()
    copia, nul = os.dup(2), os.open(os.devnull, os.O_WRONLY)
    os.dup2(nul, 2)
    try:
        yield
    finally:
        sys.stderr.flush()
        os.dup2(copia, 2)
        os.close(copia)
        os.close(nul)


def _ruta_model(url: str) -> str:
    """Retorna la ruta local del model i el descarrega si encara no hi és."""
    CARPETA_MODELS.mkdir(exist_ok=True)
    ruta = CARPETA_MODELS / url.rsplit("/", 1)[-1]
    if not ruta.exists():
        urllib.request.urlretrieve(url, ruta)
    return str(ruta)


def crear_detectors():
    """Crea els dos detectors de MediaPipe: un per a les mans i un per al cos.

    Són lents de crear, així que si es processen molts vídeos convé crear-los
    un cop i passar-los a extreure_punts().
    """
    with sense_missatges_interns():
        return _crear_detectors()


def _crear_detectors():
    detector_mans = vision.HandLandmarker.create_from_options(
        vision.HandLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=_ruta_model(config.URL_MODEL_MANS)),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=config.CONFIANCA_MINIMA_MANS,
            min_tracking_confidence=config.CONFIANCA_MINIMA_MANS,
        )
    )
    detector_cos = vision.PoseLandmarker.create_from_options(
        vision.PoseLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=_ruta_model(config.URL_MODEL_COS)),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=config.MAXIM_PERSONES,  # per poder avisar si hi ha més d'una persona
        )
    )
    return detector_mans, detector_cos


def fps_del_video(ruta) -> float:
    """Fotogrames per segon del vídeo (30 si no es poden llegir)."""
    video = cv2.VideoCapture(str(ruta))
    fps = video.get(cv2.CAP_PROP_FPS) or 30
    video.release()
    return fps


class Rellotge:
    """Dona el moment actual en mil·lisegons per a MediaPipe, sempre creixent."""

    def __init__(self):
        self.inici_ms = time.time() * 1000
        self.ultim_ms = -1

    def ara(self):
        self.ultim_ms = max(int(time.time() * 1000 - self.inici_ms), self.ultim_ms + 1)
        return self.ultim_ms


def extreure_punts(ruta_video, detectors=None):
    """Llegeix un vídeo i en treu els punts clau de cada fotograma.

    Retorna:
        punts:    matriu (fotogrames, 150) amb les coordenades normalitzades.
                  Si en un fotograma no es veu una mà, els seus valors queden a 0.
        visibles: vector (fotogrames,) que diu si es veu alguna mà a cada fotograma.
    """
    detectors_propis = detectors is None
    detector_mans, detector_cos = detectors or crear_detectors()
    video = cv2.VideoCapture(str(ruta_video))
    if not video.isOpened():
        video.release()
        if detectors_propis:
            detector_mans.close()
            detector_cos.close()
        raise ValueError(f"No es pot llegir el vídeo: {ruta_video}")
    fps = video.get(cv2.CAP_PROP_FPS) or 30

    punts, visibles = [], []
    numero = 0
    try:
        while True:
            llegit, fotograma = video.read()
            if not llegit:
                break  # final del vídeo

            moment_ms = int(numero * 1000 / fps)
            numero += 1

            fila, hi_ha_mans, _ = processar_fotograma(fotograma, moment_ms, detector_mans, detector_cos)
            punts.append(fila)
            visibles.append(hi_ha_mans)
    finally:
        video.release()
        if detectors_propis:
            detector_mans.close()
            detector_cos.close()

    if not punts:
        raise ValueError(f"El vídeo no contiene fotogramas legibles: {ruta_video}")
    return (np.array(punts, np.float32).reshape(-1, config.MIDA_FOTOGRAMA),
            np.array(visibles, bool))


@dataclass
class Fotograma:
    """Tot el que sabem d'un fotograma de la càmera després de passar per MediaPipe."""
    imatge: np.ndarray        # la imatge original en BGR (com la dona OpenCV)
    fila: np.ndarray          # els 150 números normalitzats (vegeu _fotograma_a_fila)
    hi_ha_mans: bool          # si es veu alguna mà
    mans: object              # resultat de MediaPipe de les mans (per dibuixar-les)
    cos: object               # resultat de MediaPipe del cos (per dibuixar-lo)
    lluminositat: float = 0   # brillantor mitjana de la imatge (0 = negre, 255 = blanc)

    @property
    def persones(self):
        """Quantes persones es veuen."""
        return len(self.cos.pose_landmarks)

    @property
    def cos_principal(self):
        """Punts del cos de la persona principal (o None si no es veu ningú)."""
        return persona_principal(self.cos)

    def avisos(self):
        """Problemes que impedeixen reconèixer bé els signes (textos curts, sense accents)."""
        avisos = []
        if self.lluminositat < config.LLINDAR_POCA_LLUM:
            avisos.append("Poca llum")
        if self.persones > 1:
            avisos.append("Hi ha mes d'una persona")
        if self.persones == 0:
            avisos.append("No es veuen les espatlles")
        elif not self.hi_ha_mans:
            avisos.append("No es veuen les mans")
        return avisos


def analitzar_fotograma(fotograma, moment_ms, detector_mans, detector_cos):
    """Passa un fotograma (BGR) per MediaPipe i retorna un Fotograma.

    `moment_ms` ha de créixer sempre: MediaPipe fa seguiment entre fotogrames.
    """
    # MediaPipe vol la imatge en RGB
    imatge = mp.Image(image_format=mp.ImageFormat.SRGB,
                      data=cv2.cvtColor(fotograma, cv2.COLOR_BGR2RGB))
    with sense_missatges_interns():
        cos = detector_cos.detect_for_video(imatge, moment_ms)
        mans = detector_mans.detect_for_video(imatge, moment_ms)
    fila, hi_ha_mans = _fotograma_a_fila(cos, mans)
    lluminositat = float(cv2.cvtColor(fotograma, cv2.COLOR_BGR2GRAY).mean())
    return Fotograma(fotograma, fila, hi_ha_mans, mans, cos, lluminositat)


def processar_fotograma(fotograma, moment_ms, detector_mans, detector_cos):
    """Com analitzar_fotograma, però retorna només (fila, hi ha mans?, resultat de les mans)."""
    resultat = analitzar_fotograma(fotograma, moment_ms, detector_mans, detector_cos)
    return resultat.fila, resultat.hi_ha_mans, resultat.mans


def espatlles(punts_cos):
    """Retorna (centre de les espatlles, amplada d'espatlles) en coordenades de la imatge (0-1)."""
    espatlla_esq = np.array([punts_cos[11].x, punts_cos[11].y])
    espatlla_dre = np.array([punts_cos[12].x, punts_cos[12].y])
    centre = (espatlla_esq + espatlla_dre) / 2
    return centre, max(np.linalg.norm(espatlla_esq - espatlla_dre), 1e-3)


def persona_principal(cos):
    """La persona amb les espatlles més separades (la més a prop de la càmera), o None."""
    if not cos.pose_landmarks:
        return None
    return max(cos.pose_landmarks, key=lambda punts: espatlles(punts)[1])


def _fotograma_a_fila(cos, mans):
    """Converteix el resultat de MediaPipe d'un fotograma en una fila de 150 números."""
    fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)

    # Sense cos no podem normalitzar: deixem el fotograma buit.
    punts_cos = persona_principal(cos)
    if punts_cos is None:
        return fila, False

    # Normalitzem respecte a les espatlles: el punt mig entre espatlles passa a ser (0, 0)
    # i l'amplada d'espatlles passa a valer 1. Així no importa on es posi la persona
    # ni a quina distància de la càmera.
    centre, escala = espatlles(punts_cos)

    def normalitzar(punt):
        return [(punt.x - centre[0]) / escala, (punt.y - centre[1]) / escala, punt.z / escala]

    # Cada mà va sempre a la mateixa posició de la fila (dreta primer, esquerra després),
    # perquè el classificador no les confongui.
    for punts_ma, costat in zip(mans.hand_landmarks, mans.handedness):
        es_dreta = costat[0].category_name == "Right"
        inici = config.INICI_MA_DRETA if es_dreta else config.INICI_MA_ESQUERRA
        fila[inici:inici + config.MIDA_MA] = np.ravel([normalitzar(p) for p in punts_ma])

    fila[config.INICI_COS:] = np.ravel([normalitzar(punts_cos[i]) for i in config.PUNTS_COS])
    return fila, len(mans.hand_landmarks) > 0
