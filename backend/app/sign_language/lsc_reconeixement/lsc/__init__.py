"""lsc: reconeixement de signes aïllats de la llengua de signes catalana.

Flux complet:
    vídeo ──► punts.py ──► segmentacio.py ──► classificador.py ──► reconeixement.py ──► JSON
            (MediaPipe)    (on comença i       (quin signe és,       (ho ajunta tot)
                            acaba cada signe)   top 3)
"""
from .reconeixement import reconeixer

__all__ = ["reconeixer"]
