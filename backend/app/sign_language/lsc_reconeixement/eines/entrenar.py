"""Crea el model (l'àlbum de referència) a partir de les preses gravades.

Ús:  .venv/bin/python eines/entrenar.py [model.npz] [--carpeta dades] [--variacions 3]

No hi ha entrenament pròpiament dit: es preparen i es desen tots els exemples
(amb el mirall de les persones esquerranes i les còpies variades), i el llindar
del «no ho sé» calculat amb l'àlbum.
"""
import argparse
import sys
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))  # per poder importar lsc
from lsc import config  # noqa: E402
from lsc.album import Album  # noqa: E402
from lsc.emmagatzematge import Magatzem  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sortida", nargs="?", default="model.npz", help="fitxer .npz on es desa el model")
    parser.add_argument("--carpeta", default=str(ARREL / config.CARPETA_DADES), help="carpeta de dades")
    parser.add_argument("--variacions", type=int, default=3, help="còpies variades de cada gravació (0 = cap)")
    arguments = parser.parse_args()

    album = Album.des_de_magatzem(Magatzem(arguments.carpeta))
    if len(album) == 0:
        sys.exit(f"No hi ha cap presa a {arguments.carpeta}/punts.")
    classificador = album.classificador(arguments.variacions)
    classificador.desar(arguments.sortida)
    print(f"Model desat a {arguments.sortida}: {len(classificador.exemples)} exemples, "
          f"{len(set(classificador.glosses))} signes")


if __name__ == "__main__":
    main()
