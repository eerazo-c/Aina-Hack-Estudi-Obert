"""Comparteix les gravacions amb l'equip a través del repositori git.

Ús:  .venv/bin/python eines/sincronitza.py --persona jon

1. Fa un commit NOMÉS de les dades compartides (dades/punts, dades/persones,
   dades/signes.json, dades/config_ajustada.json): «Noves gravacions de <persona>».
2. git pull --rebase: porta les gravacions de la resta.
3. git push.
Els vídeos no es pugen mai. Si hi ha un conflicte no es força res: ho explica i
les gravacions es queden en aquest ordinador.
"""
import argparse
import sys
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))  # per poder importar lsc
from lsc import config  # noqa: E402
from lsc.sincronitzacio import sincronitzar  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--persona", required=True, help="qui puja les gravacions (surt al missatge del commit)")
    parser.add_argument("--carpeta", default=str(ARREL / config.CARPETA_DADES), help="carpeta de dades")
    arguments = parser.parse_args()

    resultat = sincronitzar(arguments.carpeta, arguments.persona)
    print(("✓ " if resultat.correcte else "✗ ") + resultat.missatge)
    if not resultat.correcte and resultat.detalls:
        print("\nDetalls de git:\n" + resultat.detalls)
    sys.exit(0 if resultat.correcte else 1)


if __name__ == "__main__":
    main()
