"""Mesura l'encert del reconeixement deixant fora, per torns, cada persona.

Ús:  .venv/bin/python eines/avaluar.py [--carpeta dades] [--variacions 3]

Per a cada persona: l'àlbum són les gravacions de les ALTRES persones i es prova
de reconèixer els signes d'aquesta. Així sabem com funcionarà amb algú nou.
Al final mostra quins signes es confonen més, per saber quins cal gravar millor.
Calen gravacions d'almenys 2 persones.
"""
import argparse
import sys
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))  # per poder importar lsc
from lsc import config  # noqa: E402
from lsc.album import Album  # noqa: E402
from lsc.avaluacio import avaluar  # noqa: E402
from lsc.emmagatzematge import Magatzem, llegir_punts  # noqa: E402
from lsc.preses import part_espatlles_estranyes  # noqa: E402


def preses_dubtoses(magatzem):
    """Preses amb les espatlles mal detectades (càmera massa a prop): val la pena tornar-les a gravar."""
    dubtoses = []
    for presa in magatzem.preses():
        part = part_espatlles_estranyes(llegir_punts(presa.ruta).astype("float32"))
        if part > config.MAXIM_ESPATLLES_ESTRANYES:
            dubtoses.append((presa, part))
    return dubtoses


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--carpeta", default=str(ARREL / config.CARPETA_DADES), help="carpeta de dades")
    parser.add_argument("--variacions", type=int, default=0, help="còpies variades de cada gravació (0 = cap)")
    arguments = parser.parse_args()

    magatzem = Magatzem(arguments.carpeta)
    album = Album.des_de_magatzem(magatzem)
    dubtoses = preses_dubtoses(magatzem)
    if dubtoses:
        print(f"Preses dubtoses ({len(dubtoses)}): les espatlles no es veuen bé (càmera massa a prop?).")
        print("Val la pena tornar-les a gravar:")
        for presa, part in dubtoses:
            print(f"  {presa.glosa:12s} {presa.nom:10s} {part:.0%} dels fotogrames")
        print()
    print(f"{len(album)} preses, {len(set(album.glosses))} signes, "
          f"persones: {', '.join(sorted(set(album.persones))) or 'cap'}")
    resultat = avaluar(album.exemples, album.glosses, album.persones, arguments.variacions,
                       esquerrans=album.esquerrans)
    if resultat is None:
        print("Calen gravacions d'almenys 2 persones per avaluar.")
        return
    for linia in resultat.linies():
        print(f"  {linia}")


if __name__ == "__main__":
    main()
