"""Busca els pesos que donen més encert amb les gravacions que hi ha.

Ús:  .venv/bin/python eines/ajustar.py [--carpeta dades]

Prova totes les combinacions de config.VALORS_AJUST (forma, ubicació, moviment),
avaluant cadascuna deixant fora cada persona. Pot trigar uns minuts.
Si la millor combinació supera la d'ara, la desa a dades/config_ajustada.json
i a partir d'aleshores la fan servir totes les eines.
"""
import argparse
import sys
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))  # per poder importar lsc
from lsc import ajust, config  # noqa: E402
from lsc.album import Album  # noqa: E402
from lsc.avaluacio import avaluar  # noqa: E402
from lsc.emmagatzematge import Magatzem  # noqa: E402


def text_pesos(parametres):
    return ", ".join(f"{nom.replace('PES_', '').lower()} {valor:g}" for nom, valor in parametres.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--carpeta", default=str(ARREL / config.CARPETA_DADES), help="carpeta de dades")
    arguments = parser.parse_args()

    album = Album.des_de_magatzem(Magatzem(arguments.carpeta))
    ara = avaluar(album.exemples, album.glosses, album.persones, esquerrans=album.esquerrans)
    if ara is None:
        sys.exit("Calen gravacions d'almenys 2 persones per ajustar els pesos.")
    print(f"Ara ({text_pesos(ajust.parametres_actuals())}): encert {ara.top1:.0%}")

    def progres(fetes, total):
        print(f"\r  provant combinacions: {fetes}/{total}", end="", flush=True)

    resultats = ajust.ajustar(album.exemples, album.glosses, album.persones, progres=progres,
                              esquerrans=album.esquerrans)
    print()
    for resultat in resultats[:5]:
        print(f"  {resultat.top1:.0%} (top 3: {resultat.top3:.0%})  {text_pesos(resultat.parametres)}")

    millor = resultats[0]
    if millor.top1 > ara.top1:
        ajust.desar_parametres(millor.parametres, arguments.carpeta)
        print(f"\n✓ Millora: {ara.top1:.0%} -> {millor.top1:.0%}. Desat a "
              f"{ajust.ruta_ajust(arguments.carpeta)} (puja'l amb eines/sincronitza.py).")
    else:
        print("\nCap combinació millora la d'ara: no es desa res.")


if __name__ == "__main__":
    main()
