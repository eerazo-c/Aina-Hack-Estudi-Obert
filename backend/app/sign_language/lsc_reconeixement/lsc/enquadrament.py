"""Enquadrament: comprova que qui grava està ben col·locat davant de la càmera.

Amb els punts del cos de MediaPipe es comprova la llum, que hi hagi una sola
persona, la distància, que estigui centrada i que tot l'espai de signar (d'un pam
per sobre del cap fins a sota del pit) surti a la imatge. Cada comprovació diu
què cal fer si no és correcta («Apropa't», «Mou-te cap a la dreta»...).

Les posicions es donen com a la pantalla, que és en mirall: la dreta de la
pantalla és la dreta de qui s'hi mira.
"""
from dataclasses import dataclass

import numpy as np

from . import config

PUNT_NAS, ESPATLLA_ESQ, ESPATLLA_DRE = 0, 11, 12
# Amplada de l'espai de signar, en amplades d'espatlla (els braços oberts hi han de cabre)
AMPLADA_ESPAI = 3.0
# Distància típica del nas a la línia de les espatlles, en amplades d'espatlla (per a la silueta)
DISTANCIA_NAS_ESPATLLES = 0.6


@dataclass
class Comprovacio:
    nom: str         # què es comprova, per a la llista de la pantalla
    correcte: bool
    missatge: str    # què cal fer per corregir-ho (o una confirmació si està bé)


@dataclass
class Geometria:
    """Mides de la persona principal en píxels de la pantalla (ja en mirall)."""
    centre_x: float
    espatlles_y: float
    nas_y: float
    amplada_espatlles: float
    ample: int
    alt: int

    @property
    def espai_de_signar(self):
        """Rectangle (x0, y0, x1, y1) on han de cabre les mans quan se signa."""
        mitja_amplada = AMPLADA_ESPAI * self.amplada_espatlles / 2
        return (self.centre_x - mitja_amplada,
                self.nas_y - config.ESPAI_SOBRE_NAS * self.amplada_espatlles,
                self.centre_x + mitja_amplada,
                self.espatlles_y + config.ESPAI_SOTA_ESPATLLES * self.amplada_espatlles)


def geometria(fotograma):
    """Geometria de la persona principal, o None si no es veu ningú."""
    punts = fotograma.cos_principal
    if punts is None:
        return None
    alt, ample = fotograma.imatge.shape[:2]
    # En mirall, la x es gira: x_pantalla = ample - x_imatge
    esq = np.array([(1 - punts[ESPATLLA_ESQ].x) * ample, punts[ESPATLLA_ESQ].y * alt])
    dre = np.array([(1 - punts[ESPATLLA_DRE].x) * ample, punts[ESPATLLA_DRE].y * alt])
    return Geometria(centre_x=(esq[0] + dre[0]) / 2, espatlles_y=(esq[1] + dre[1]) / 2,
                     nas_y=punts[PUNT_NAS].y * alt, amplada_espatlles=float(np.linalg.norm(esq - dre)),
                     ample=ample, alt=alt)


def comprovar(fotograma, marge=0.0):
    """Llista de Comprovacio, en l'ordre en què convé arreglar-les.

    marge: quant s'eixamplen els límits (0,15 = un 15 %); vegeu Enquadrador.
    """
    comprovacions = [_llum(fotograma), _persones(fotograma)]
    g = geometria(fotograma)
    if g is None:
        no_et_veig = "Posa't davant de la càmera"
        return comprovacions + [Comprovacio(nom, False, no_et_veig) for nom in ("Distància", "Centrat", "Espai")]
    return comprovacions + [_distancia(g, marge), _centrat(g, marge), _espai(g, marge)]


def tot_correcte(comprovacions):
    return all(c.correcte for c in comprovacions)


# Instruccions curtes per a la pantalla (una sola, la primera que cal arreglar)
INSTRUCCIONS_CURTES = {
    "Llum": "Més llum",
    "Distància": {"Apropa't a la càmera": "Apropa't un pas", "Allunya't de la càmera": "Allunya't un pas"},
}


# Sense això no es pot gravar; la resta (centrat, espai) són consells que no ho impedeixen
BLOQUEJANTS = ("Una persona", "Distància")


def curta(comprovacio):
    """Text curt d'una comprovació que falla («Puja la càmera: ...» -> «Puja la càmera»)."""
    text = INSTRUCCIONS_CURTES.get(comprovacio.nom)
    if isinstance(text, dict):
        return text.get(comprovacio.missatge, comprovacio.missatge)
    if text:
        return text
    if comprovacio.missatge.startswith("Allunya't"):
        return "Allunya't un pas"
    return comprovacio.missatge.split(":")[0]


def instruccio(fotograma, marge=0.0):
    """La instrucció més important per col·locar-se bé (text curt), o None si tot és correcte."""
    for comprovacio in comprovar(fotograma, marge):
        if not comprovacio.correcte:
            return curta(comprovacio)
    return None


class Enquadrador:
    """Com està col·locada la persona, fotograma a fotograma.

    - instruccio: la primera cosa a arreglar (o None si tot és correcte).
    - pot_gravar: False només si hi ha un problema greu (BLOQUEJANTS: no et veu, hi ha
      més d'una persona o la distància no és bona). Centrat i espai només són consells.
    - Histèresi: un cop ben col·locat, els límits s'eixamplen (HISTERESI_ENQUADRAMENT)
      i petits moviments no fan saltar d'«Apropa't» a «Allunya't».
    """

    def __init__(self):
        self.be = False
        self.pot_gravar = False
        self.instruccio = None

    def actualitzar(self, fotograma):
        comprovacions = comprovar(fotograma, config.HISTERESI_ENQUADRAMENT if self.be else 0.0)
        fallen = [c for c in comprovacions if not c.correcte]
        self.be = not fallen
        self.pot_gravar = not any(c.nom in BLOQUEJANTS for c in fallen)
        self.instruccio = curta(fallen[0]) if fallen else None
        return self.instruccio


# --- Cada comprovació ---

def _llum(fotograma):
    if fotograma.lluminositat < config.LLINDAR_POCA_LLUM:
        return Comprovacio("Llum", False, "Hi ha poca llum: encén-ne més o posa't de cara a la finestra")
    return Comprovacio("Llum", True, "Hi ha prou llum")


def _persones(fotograma):
    if fotograma.persones == 0:
        return Comprovacio("Una persona", False, "No et veig: posa't davant de la càmera")
    if fotograma.persones > 1:
        return Comprovacio("Una persona", False, "Només hi ha de sortir una persona")
    return Comprovacio("Una persona", True, "Només surts tu")


def _distancia(g, marge=0.0):
    part = g.amplada_espatlles / g.ample
    if part < config.AMPLADA_ESPATLLES_MIN * (1 - marge):
        return Comprovacio("Distància", False, "Apropa't a la càmera")
    if part > config.AMPLADA_ESPATLLES_MAX * (1 + marge):
        return Comprovacio("Distància", False, "Allunya't de la càmera")
    return Comprovacio("Distància", True, "Estàs a bona distància")


def _centrat(g, marge=0.0):
    desviacio = g.centre_x / g.ample - 0.5
    tolerancia = config.TOLERANCIA_CENTRE * (1 + marge)
    if desviacio > tolerancia:
        return Comprovacio("Centrat", False, "Mou-te cap a l'esquerra")
    if desviacio < -tolerancia:
        return Comprovacio("Centrat", False, "Mou-te cap a la dreta")
    return Comprovacio("Centrat", True, "Estàs al mig")


def _espai(g, marge=0.0):
    x0, y0, x1, y1 = g.espai_de_signar
    sobra = marge * g.amplada_espatlles  # quant pot sortir de la imatge amb el marge
    surt_dalt, surt_baix = y0 < -sobra, y1 > g.alt + sobra
    if (surt_dalt and surt_baix) or x0 < -sobra or x1 > g.ample + sobra:
        return Comprovacio("Espai", False, "Allunya't: no hi cap tot l'espai de signar")
    if surt_dalt:
        return Comprovacio("Espai", False, "Puja la càmera: no es veu prou per sobre del cap")
    if surt_baix:
        return Comprovacio("Espai", False, "Baixa la càmera: no es veu fins a sota del pit")
    return Comprovacio("Espai", True, "Es veu tot l'espai de signar")
