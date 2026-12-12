"""Uneix diverses preses en un sol vídeo amb pauses, per provar el flux complet.

Ús (des de la carpeta del projecte):

    .venv/bin/python eines/uneix_preses.py sortida.mp4 presa1.mp4 presa2.mp4 ...

Serveix per muntar una **demostració curta** amb preses que ja tens gravades: les
posa una darrere l'altra amb una pausa de mans abaixades entremig, com si algú
estigués signant una frase. El vídeo resultant es pot pujar a l'aplicació (mode
Signa) o passar-lo per eines/reconeixer.py.

La pausa és el que fa que el segmentador separi els signes: per defecte, 0,8 s.
"""
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))  # per poder importar lsc
from lsc import config  # noqa: E402


def _llegeix(ruta):
    """Fotogrames (BGR) i fps d'un vídeo."""
    captura = cv2.VideoCapture(str(ruta))
    fps = captura.get(cv2.CAP_PROP_FPS) or config.FPS_CAMERA
    fotogrames = []
    while True:
        llegit, imatge = captura.read()
        if not llegit:
            break
        fotogrames.append(imatge)
    captura.release()
    if not fotogrames:
        raise ValueError(f"No es pot llegir el vídeo: {ruta}")
    return fotogrames, fps


def uneix(rutes, sortida, pausa=0.8):
    """Escriu `sortida` amb totes les preses separades per `pausa` segons de buit."""
    rutes = [Path(ruta) for ruta in rutes]
    if not rutes:
        raise ValueError("Cal almenys una presa.")

    trossos = []
    for ruta in rutes:
        fotogrames, fps = _llegeix(ruta)
        trossos.append((fotogrames, fps))

    _, fps = trossos[0]
    alt, ample = trossos[0][0][0].shape[:2]
    buit = np.zeros((alt, ample, 3), np.uint8)
    fotogrames_pausa = max(1, int(round(pausa * fps)))

    sortida = Path(sortida)
    sortida.parent.mkdir(parents=True, exist_ok=True)
    escriptor = cv2.VideoWriter(str(sortida), cv2.VideoWriter_fourcc(*"mp4v"), fps, (ample, alt))
    try:
        for numero, (fotogrames, _) in enumerate(trossos):
            for imatge in fotogrames:
                if imatge.shape[:2] != (alt, ample):
                    imatge = cv2.resize(imatge, (ample, alt))
                escriptor.write(imatge)
            if numero < len(trossos) - 1:  # pausa entre preses (mans abaixades)
                for _ in range(fotogrames_pausa):
                    escriptor.write(buit)
    finally:
        escriptor.release()
    return sortida


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sortida", help="fitxer .mp4 que es crearà")
    parser.add_argument("preses", nargs="+", help="vídeos de les preses, en ordre")
    parser.add_argument("--pausa", type=float, default=0.8,
                        help="segons de pausa entre preses (per defecte, 0,8)")
    arguments = parser.parse_args()

    try:
        ruta = uneix(arguments.preses, arguments.sortida, arguments.pausa)
    except (ValueError, OSError, cv2.error) as error:
        raise SystemExit(str(error)) from error
    print(f"Creat {ruta} amb {len(arguments.preses)} preses")


if __name__ == "__main__":
    main()
