"""Talla un vídeo llarg amb repeticions d'un signe en preses separades.

Ús (des de la carpeta del projecte):

    .venv/bin/python eines/talla_en_tomes.py video.mp4 LSC_PA p01
    .venv/bin/python eines/talla_en_tomes.py video.mp4 LSC_PA p01 --carpeta /tmp/prova

Grava **un sol vídeo** amb el signe repetit (baixant les mans entre repetició i
repetició) i aquesta eina el parteix en tantes preses com signes hagis fet, amb el
mateix format que l'estudi: `dades/punts/<GLOSA>/<persona>_NN.npz` i el seu vídeo.

És molt més ràpid que gravar presa a presa: 10 repeticions en un clip de 40 s
donen 10 preses, sense comptes enrere ni botons entremig.
"""
import argparse
import sys
from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))  # per poder importar lsc
from lsc import config  # noqa: E402
from lsc.emmagatzematge import Magatzem  # noqa: E402
from lsc.preses import motiu_descart  # noqa: E402
from lsc.punts import extreure_punts, fps_del_video  # noqa: E402
from lsc.segmentacio import segmentar  # noqa: E402


def talla_en_preses(ruta_video, glosa, persona, carpeta=config.CARPETA_DADES, assenyalar=False):
    """Parteix el vídeo en preses i les desa. Retorna (desades, descartades)."""
    ruta_video = Path(ruta_video)
    if not ruta_video.is_file():
        raise ValueError(f"No existeix el vídeo: {ruta_video}")

    fps = fps_del_video(ruta_video) or config.FPS_CAMERA
    punts, visibles = extreure_punts(ruta_video)
    trams = segmentar(punts, visibles, fps)
    if not trams:
        raise ValueError(
            "No s'ha detectat cap signe. Recorda baixar les mans entre repetició i repetició."
        )

    # Els fotogrames del vídeo es tornen a llegir per desar el clip de cada presa.
    captura = cv2.VideoCapture(str(ruta_video))
    magatzem = Magatzem(carpeta)
    desades, descartades = [], []
    try:
        for inici, fi in trams:
            imatges = []
            captura.set(cv2.CAP_PROP_POS_FRAMES, inici)
            for _ in range(fi - inici):
                llegit, imatge = captura.read()
                if not llegit:
                    break
                imatges.append(imatge)
            files = punts[inici:fi]
            fotogrames = [SimpleNamespace(fila=f, hi_ha_mans=m)
                          for f, m in zip(files, visibles[inici:fi])]
            motiu = motiu_descart(fotogrames, fps)
            if motiu:
                descartades.append(motiu)
                continue
            presa = magatzem.desar_presa(glosa, persona, files, imatges or None,
                                         fps=fps, tanda=str(ruta_video.name))
            desades.append(presa.nom)
    finally:
        captura.release()

    if assenyalar:
        magatzem.afegir_signe(glosa)
    return desades, descartades


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video", help="vídeo amb el signe repetit")
    parser.add_argument("glosa", help="identificador del signe (p. ex. LSC_PA)")
    parser.add_argument("persona", help="qui signa (p. ex. p01)")
    parser.add_argument("--carpeta", default=str(ARREL / config.CARPETA_DADES),
                        help="carpeta de dades (per defecte, dades/)")
    arguments = parser.parse_args()

    try:
        desades, descartades = talla_en_preses(arguments.video, arguments.glosa,
                                               arguments.persona, arguments.carpeta)
    except (ValueError, OSError, cv2.error) as error:
        raise SystemExit(str(error)) from error

    print(f"{arguments.glosa} · {arguments.persona}: {len(desades)} preses desades")
    if desades:
        print("  " + ", ".join(desades))
    if descartades:
        from collections import Counter
        recompte = Counter(descartades)
        print("  descartades: " + ", ".join(f"{motiu} x{n}" for motiu, n in recompte.items()))


if __name__ == "__main__":
    main()
