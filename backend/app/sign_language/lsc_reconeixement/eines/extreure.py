"""Converteix els vídeos gravats en punts clau (.npy).

Ús (des de la carpeta del projecte):
    python eines/extreure.py dades/videos dades/punts     # tota la carpeta
    python eines/extreure.py un_video.mp4 sortida.npy     # un sol vídeo

Serveix per a vídeos de fora (per exemple, els d'un diccionari de signes).
Els que es graven amb l'estudi ja tenen els punts desats.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc.punts import crear_detectors, extreure_punts


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("origen", help="un vídeo o una carpeta <GLOSA>/<persona>_<n>.mp4")
    parser.add_argument("desti", help="un fitxer .npy o una carpeta on desar els punts")
    args = parser.parse_args()

    origen, desti = Path(args.origen), Path(args.desti)
    detectors = crear_detectors()  # es creen un sol cop per a tots els vídeos

    if origen.is_file():
        parelles = [(origen, desti)]
    else:
        # dades/videos/PA/isra_03.mp4 -> dades/punts/PA/isra_03.npy
        parelles = [(v, desti / v.parent.name / f"{v.stem}.npy") for v in sorted(origen.glob("*/*.mp4"))]

    for video, sortida in parelles:
        sortida.parent.mkdir(parents=True, exist_ok=True)
        punts, visibles = extreure_punts(video, detectors)
        np.save(sortida, punts)
        print(f"{video} -> {sortida}  ({len(punts)} fotogrames, mans visibles en el {visibles.mean():.0%})")


if __name__ == "__main__":
    main()
