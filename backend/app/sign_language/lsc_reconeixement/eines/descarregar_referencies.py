"""Busca els vídeos de referència dels signes al vocabulari de LSC de la Generalitat.

Ús intern de l'equip. Per a cada signe de la llista (dades/signes.json):
  1. Desa l'enllaç de YouTube a dades/referencia/enllacos.json: el botó «Veure el signe»
     de l'app l'obre directament.
  2. Si hi ha yt-dlp instal·lat (.venv/bin/pip install yt-dlp), descarrega el vídeo a
     dades/referencia/<GLOSA>.mp4 i l'app el mostra en bucle al costat de la càmera.

També es pot posar un vídeo a mà: dades/referencia/<GLOSA>.mp4 (per exemple AIGUA.mp4).
Aquesta carpeta no es puja al repositori.

    .venv/bin/python eines/descarregar_referencies.py
    .venv/bin/python eines/descarregar_referencies.py --nomes-enllacos
"""
import argparse
import sys
import urllib.request
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))
from lsc import config, referencies  # noqa: E402
from lsc.emmagatzematge import Magatzem  # noqa: E402


def baixar_pagina(url):
    peticio = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (eina interna LSC)"})
    with urllib.request.urlopen(peticio, timeout=30) as resposta:
        return resposta.read().decode("utf-8", errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--carpeta", default=str(ARREL / config.CARPETA_DADES), help="carpeta de dades")
    parser.add_argument("--nomes-enllacos", action="store_true", help="no descarreguis els vídeos")
    parser.add_argument("--pagina", help="fitxer HTML ja desat de la pàgina (si no hi ha internet)")
    arguments = parser.parse_args()

    magatzem = Magatzem(arguments.carpeta)
    try:
        html = (Path(arguments.pagina).read_text(encoding="utf-8") if arguments.pagina
                else baixar_pagina(config.URL_VOCABULARI_LSC))
    except OSError as error:
        sys.exit(f"No s'ha pogut obrir la pàgina del vocabulari ({error}).\n"
                 f"Comprova la connexió, o desa-la des del navegador i fes servir --pagina.")

    tots = referencies.enllacos_per_glosa(referencies.llegir_taula(html))
    if not tots:
        sys.exit("La pàgina no té la taula esperada (potser ha canviat). Posa els vídeos a mà a\n"
                 f"{magatzem.referencia}/<GLOSA>.mp4, o busca'ls a {config.URL_VOCABULARI_LSC}")
    referencies.desar_enllacos(magatzem.referencia, tots)
    print(f"{len(tots)} signes al vocabulari. Enllaços desats a {magatzem.referencia / referencies.FITXER_ENLLACOS}\n")

    descarregar = not arguments.nomes_enllacos and referencies.hi_ha_descarregador()
    no_trobats = []
    for glosa in magatzem.signes():
        enllac = tots.get(glosa)
        if enllac is None:
            no_trobats.append(glosa)
            print(f"  ✗ {glosa:14s} no és al vocabulari")
            continue
        ruta = magatzem.referencia / f"{glosa}.mp4"
        if ruta.exists():
            print(f"  ✓ {glosa:14s} ja hi és")
        elif descarregar:
            correcte, missatge = referencies.descarregar_video(enllac, ruta)
            print(f"  {'✓' if correcte else '✗'} {glosa:14s} {'descarregat' if correcte else missatge}")
        else:
            print(f"  · {glosa:14s} {enllac}")

    if not descarregar and not arguments.nomes_enllacos:
        print("\nNo s'han descarregat els vídeos perquè no hi ha yt-dlp. Opcions:\n"
              "  - Instal·lar-lo i tornar-ho a executar:  .venv/bin/pip install yt-dlp\n"
              "  - Res: el botó «Veure el signe» de l'app ja obre cada vídeo a YouTube.\n"
              f"  - Posar-los a mà: {magatzem.referencia}/<GLOSA>.mp4")
    if no_trobats:
        print(f"\nNo trobats ({len(no_trobats)}): {', '.join(no_trobats)}. Potser el terme és diferent al "
              f"vocabulari; busca'l a {config.URL_VOCABULARI_LSC}")


if __name__ == "__main__":
    main()
