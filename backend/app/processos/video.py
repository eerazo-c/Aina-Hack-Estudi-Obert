# Valida el fitxer que puja l'usuari abans d'encuar-lo: si és un vídeo, ha de ser
# llegible, tenir fotogrames i no ser massa llarg. Sense això, un fitxer buit o
# trencat arriba al treballador i el projecte acaba en un error genèric (o penja la cua).

import cv2

MAXIM_DURADA_VIDEO_S = 180.0
MINIM_DURADA_VIDEO_S = 0.5
EXTENSIONS_VIDEO = {".mp4", ".mov", ".webm", ".mkv", ".avi"}

MISSATGE_NO_LLEGIBLE = (
    "No s'ha pogut llegir el vídeo. Comprova que sigui un MP4 o un MOV i que no estigui malmès."
)


def es_video(ruta) -> bool:
    """True si l'extensió és d'un vídeo (els àudios del mode Parla no es validen aquí)."""
    return str(ruta).lower().endswith(tuple(EXTENSIONS_VIDEO))


def valida_video(ruta) -> float:
    """Retorna la durada en segons del vídeo o llança ValueError amb un missatge clar."""
    captura = cv2.VideoCapture(str(ruta))
    try:
        if not captura.isOpened():
            raise ValueError(MISSATGE_NO_LLEGIBLE)
        fps = captura.get(cv2.CAP_PROP_FPS) or 0
        fotogrames = captura.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    finally:
        captura.release()

    if fps <= 0 or fotogrames <= 0:
        raise ValueError("El vídeo no té cap fotograma llegible. Torna a exportar-lo (MP4 H.264).")

    durada = fotogrames / fps
    if durada < MINIM_DURADA_VIDEO_S:
        raise ValueError("El vídeo és massa curt: ha de durar almenys mig segon.")
    if durada > MAXIM_DURADA_VIDEO_S:
        raise ValueError(
            f"El vídeo és massa llarg ({durada:.0f} s). El màxim és "
            f"{MAXIM_DURADA_VIDEO_S:.0f} s: talla'l en trossos o grava clips curts."
        )
    return round(durada, 2)
