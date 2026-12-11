"""Miniatures de vídeo en bucle per al mode Revisa de l'estudi."""
import cv2
import numpy as np


class Miniatura:
    """Un vídeo que es va llegint fotograma a fotograma i torna a començar en acabar."""

    def __init__(self, ruta):
        self.ruta = ruta
        self.video = cv2.VideoCapture(str(ruta)) if ruta else None
        self.ultim = None

    def seguent(self, ample, alt):
        """El fotograma següent, reduït a (alt, ample, 3), o una imatge gris si no hi ha vídeo."""
        if self.video is not None and self.video.isOpened():
            llegit, imatge = self.video.read()
            if not llegit:  # final del vídeo: tornem a començar
                self.video.set(cv2.CAP_PROP_POS_FRAMES, 0)
                llegit, imatge = self.video.read()
            if llegit:
                self.ultim = cv2.resize(cv2.flip(imatge, 1), (ample, alt), interpolation=cv2.INTER_AREA)
        if self.ultim is None:
            return np.full((alt, ample, 3), 45, np.uint8)
        return self.ultim

    def tancar(self):
        if self.video is not None:
            self.video.release()
