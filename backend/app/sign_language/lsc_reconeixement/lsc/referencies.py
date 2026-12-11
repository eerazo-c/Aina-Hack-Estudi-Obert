"""Vídeos de referència del vocabulari de LSC de la Generalitat (ús intern de l'equip).

La pàgina config.URL_VOCABULARI_LSC té una taula «Terme | URL | Àmbit | Paraules clau»
on cada terme enllaça a un vídeo de YouTube. Aquí:
  - es llegeix aquesta taula i es converteix en {GLOSA: enllaç};
  - es desa a dades/referencia/enllacos.json (el botó «Veure el signe» obre l'enllaç);
  - si hi ha yt-dlp instal·lat, es pot descarregar el vídeo a dades/referencia/<GLOSA>.mp4.
"""
import json
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

from .emmagatzematge import normalitzar_glosa

FITXER_ENLLACOS = "enllacos.json"


class _LectorTaula(HTMLParser):
    """Recull el text de cada cel·la de cada fila de les taules de la pàgina."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.files, self._fila, self._cella = [], None, None

    def handle_starttag(self, etiqueta, atributs):
        if etiqueta == "tr":
            self._fila = []
        elif etiqueta in ("td", "th") and self._fila is not None:
            self._cella = []
        elif etiqueta == "a" and self._cella is not None:
            self._cella.append(" " + dict(atributs).get("href", "") + " ")

    def handle_data(self, text):
        if self._cella is not None:
            self._cella.append(text)

    def handle_endtag(self, etiqueta):
        if etiqueta in ("td", "th") and self._cella is not None:
            self._fila.append(" ".join("".join(self._cella).split()))
            self._cella = None
        elif etiqueta == "tr" and self._fila is not None:
            self.files.append(self._fila)
            self._fila = None


def llegir_taula(html):
    """Retorna [(terme, enllaç), ...] de les files que tenen un enllaç de YouTube."""
    lector = _LectorTaula()
    lector.feed(html)
    resultat = []
    for fila in lector.files:
        enllac = next((m.group(0) for cella in fila[1:]
                       for m in [re.search(r"https?://(?:youtu\.be|(?:www\.)?youtube\.com)/\S+", cella)] if m), None)
        if fila and enllac:
            resultat.append((fila[0], enllac))
    return resultat


def glosa_del_terme(terme):
    """«Gat / gata» -> «GAT»; «Forner (1)» -> «FORNER»; «Cotxe (CL)» -> «COTXE_CL»."""
    terme = re.sub(r"\(\d+\)", "", terme)   # treu els números de les variants: «(1)», «(2)»
    terme = terme.split("/")[0]              # «gat / gata»: ens quedem amb la primera forma
    return normalitzar_glosa(terme)


def enllacos_per_glosa(files):
    """{GLOSA: enllaç}. Si un terme surt més d'un cop, es queda el primer."""
    enllacos = {}
    for terme, enllac in files:
        glosa = glosa_del_terme(terme)
        if glosa:
            enllacos.setdefault(glosa, enllac)
    return enllacos


def desar_enllacos(carpeta_referencia, enllacos):
    carpeta = Path(carpeta_referencia)
    carpeta.mkdir(parents=True, exist_ok=True)
    text = json.dumps(enllacos, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    (carpeta / FITXER_ENLLACOS).write_text(text, encoding="utf-8")


def llegir_enllacos(carpeta_referencia):
    ruta = Path(carpeta_referencia) / FITXER_ENLLACOS
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def hi_ha_descarregador():
    """Cert si es poden descarregar vídeos de YouTube (cal yt-dlp)."""
    try:
        import yt_dlp  # noqa: F401
        return True
    except ImportError:
        return shutil.which("yt-dlp") is not None


def descarregar_video(enllac, ruta):
    """Descarrega el vídeo amb yt-dlp a `ruta` (.mp4). Retorna (correcte, missatge)."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    opcions = {"format": "mp4/best", "outtmpl": str(ruta), "quiet": True, "no_warnings": True}
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL(opcions) as descarregador:
            descarregador.download([enllac])
    except ImportError:
        proces = subprocess.run(["yt-dlp", "-q", "-f", "mp4/best", "-o", str(ruta), enllac],
                                capture_output=True, text=True)
        if proces.returncode != 0:
            return False, proces.stderr.strip().splitlines()[-1:] or ["error desconegut"]
    except Exception as error:  # noqa: BLE001 (yt-dlp pot fallar de moltes maneres)
        return False, str(error)
    return ruta.exists(), "" if ruta.exists() else "no s'ha creat el fitxer"
