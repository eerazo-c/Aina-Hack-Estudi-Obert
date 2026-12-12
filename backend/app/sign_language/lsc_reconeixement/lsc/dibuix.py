"""Tot el que es dibuixa a la finestra de l'estudi (eines/estudi.py).

    ┌──────────────────────────────┬────────────┐
    │  [avís, si n'hi ha]          │  GLOSA     │
    │                              │  ● ● ● ○ ○ │
    │     càmera en mirall,        │  9 de 15   │
    │     amb una vora de color    │  signes... │
    │     segons l'estat           │            │
    │       ( Paraula gran )       │ [Comença]  │
    └──────────────────────────────┴────────────┘

Colors d'AINA: negre #150F0F, vermell #E4252A, blanc i grisos càlids.
El text es dibuixa amb Pillow (lletra de veritat, amb accents); si no hi ha cap
lletra al sistema, amb la de Pillow per defecte.
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import config, esquelet
from .estudi import Estat, Mode, numero_presa
from .referencia import NIVELLS, NOMS_GRUPS

# --- Mides de la finestra ---
AMPLE, ALT = 1280, 720
AMPLE_CAMERA = 900                 # la càmera a l'esquerra; el panell a la dreta
X_PANELL = AMPLE_CAMERA
MARGE = 32                         # marge interior del panell (retícula de 8 px)
GRUIX_VORA = 4                     # el marc de color que diu l'estat (gris, blanc, vermell)

# --- Colors (BGR, l'ordre d'OpenCV) ---
NEGRE = (15, 15, 21)               # #150F0F
VERMELL = (42, 37, 228)            # #E4252A
BLANC = (255, 255, 255)
GRIS = (130, 136, 146)             # gris càlid
GRIS_FOSC = (48, 46, 52)
GRIS_CLAR = (200, 204, 210)
VERD = (90, 180, 40)
# Mides de text: dues i prou (més el títol del signe i els botons)
TEXT = 16
TEXT_PETIT = 13

CONNEXIONS_MA = esquelet.CONNEXIONS_MA  # parells de punts de la mà que s'uneixen

# --- Lletra ---
LLETRES = [  # (fitxer, índex normal, índex negreta); None = fitxers separats
    ("/System/Library/Fonts/HelveticaNeue.ttc", 0, 1),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", None, None),
]
_lletres = {}


def lletra(mida, negreta=False):
    """La lletra del sistema a aquesta mida (amb memòria cau)."""
    clau = (mida, negreta)
    if clau not in _lletres:
        _lletres[clau] = _carregar_lletra(mida, negreta)
    return _lletres[clau]


def _carregar_lletra(mida, negreta):
    for ruta, normal, gruixuda in LLETRES:
        if Path(ruta).exists():
            if normal is None:  # Linux: DejaVuSans.ttf i DejaVuSans-Bold.ttf
                negre = Path(ruta.replace(".ttf", "-Bold.ttf"))
                return ImageFont.truetype(str(negre if negreta and negre.exists() else ruta), mida)
            return ImageFont.truetype(ruta, mida, index=gruixuda if negreta else normal)
    return ImageFont.load_default(mida)


def mida_text(text, mida, negreta=False):
    esquerra, dalt, dreta, baix = lletra(mida, negreta).getbbox(text)
    return dreta - esquerra, baix - dalt


class Llenc:
    """La imatge de la finestra. Els textos s'apunten i es dibuixen tots junts al final
    (passar a Pillow només una vegada per fotograma és molt més ràpid)."""

    def __init__(self):
        self.imatge = np.zeros((ALT, AMPLE, 3), np.uint8)
        self.textos = []
        self.zones = []  # [(x0, y0, x1, y1, acció), ...] on es pot fer clic

    def text(self, text, x, y, mida, color=BLANC, negreta=False, alinear="esquerra"):
        """(x, y) és la cantonada de dalt; amb alinear="centre", x és el centre."""
        if alinear == "centre":
            x -= mida_text(text, mida, negreta)[0] // 2
        elif alinear == "dreta":
            x -= mida_text(text, mida, negreta)[0]
        self.textos.append((text, int(x), int(y), mida, color, negreta))

    def clic(self, x0, y0, x1, y1, accio):
        self.zones.append((int(x0), int(y0), int(x1), int(y1), accio))

    def acabar(self):
        """La imatge final (BGR) amb tots els textos."""
        imatge = Image.fromarray(cv2.cvtColor(self.imatge, cv2.COLOR_BGR2RGB))
        pinzell = ImageDraw.Draw(imatge)
        for text, x, y, mida, color, negreta in self.textos:
            font = lletra(mida, negreta)
            y -= font.getbbox(text)[1]  # perquè (x, y) sigui la part de dalt de les lletres
            pinzell.text((x, y), text, font=font, fill=tuple(reversed(color)))
        return cv2.cvtColor(np.array(imatge), cv2.COLOR_RGB2BGR)


# --- Peces petites ---

def _transparent(imatge, x0, y0, x1, y1, color, opacitat):
    tros = imatge[int(y0):int(y1), int(x0):int(x1)]
    tros[:] = (tros * (1 - opacitat) + np.array(color) * opacitat).astype(np.uint8)


def _rectangle_arrodonit(imatge, x0, y0, x1, y1, color, radi=14, gruix=-1):
    """Rectangle amb les cantonades arrodonides (ple si gruix = -1)."""
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    radi = min(radi, (x1 - x0) // 2, (y1 - y0) // 2)
    if gruix < 0:
        cv2.rectangle(imatge, (x0 + radi, y0), (x1 - radi, y1), color, -1)
        cv2.rectangle(imatge, (x0, y0 + radi), (x1, y1 - radi), color, -1)
    else:
        for a, b in (((x0 + radi, y0), (x1 - radi, y0)), ((x0 + radi, y1), (x1 - radi, y1)),
                     ((x0, y0 + radi), (x0, y1 - radi)), ((x1, y0 + radi), (x1, y1 - radi))):
            cv2.line(imatge, a, b, color, gruix, cv2.LINE_AA)
    for cx, cy, angle in ((x0 + radi, y0 + radi, 180), (x1 - radi, y0 + radi, 270),
                          (x1 - radi, y1 - radi, 0), (x0 + radi, y1 - radi, 90)):
        cv2.ellipse(imatge, (cx, cy), (radi, radi), angle, 0, 90, color, gruix, cv2.LINE_AA)


def _pastilla(imatge, x0, y0, x1, y1, color, opacitat):
    """Rectangle arrodonit semitransparent (per posar text damunt de la càmera)."""
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    tros = imatge[y0:y1, x0:x1]
    capa = tros.copy()
    _rectangle_arrodonit(capa, 0, 0, x1 - x0 - 1, y1 - y0 - 1, color, radi=(y1 - y0) // 2)
    mascara = np.zeros(tros.shape[:2], np.uint8)
    _rectangle_arrodonit(mascara, 0, 0, x1 - x0 - 1, y1 - y0 - 1, 255, radi=(y1 - y0) // 2)
    barreja = cv2.addWeighted(capa, opacitat, tros, 1 - opacitat, 0)
    tros[mascara > 0] = barreja[mascara > 0]


def _icona(imatge, tipus, cx, cy, mida, color):
    """Icones dibuixades (no totes les lletres tenen ✓, ● o ■)."""
    cx, cy, r = int(cx), int(cy), int(mida / 2)
    if tipus == "punt":
        cv2.circle(imatge, (cx, cy), r, color, -1, cv2.LINE_AA)
    elif tipus == "cercle":
        cv2.circle(imatge, (cx, cy), r, color, 2, cv2.LINE_AA)
    elif tipus == "quadrat":
        cv2.rectangle(imatge, (cx - r, cy - r), (cx + r, cy + r), color, -1)
    elif tipus == "check":
        punts = np.array([(cx - r, cy), (cx - r // 3, cy + r * 2 // 3), (cx + r, cy - r * 2 // 3)], np.int32)
        cv2.polylines(imatge, [punts], False, color, 3, cv2.LINE_AA)
    elif tipus == "creu":
        cv2.line(imatge, (cx - r, cy - r), (cx + r, cy + r), color, 2, cv2.LINE_AA)
        cv2.line(imatge, (cx - r, cy + r), (cx + r, cy - r), color, 2, cv2.LINE_AA)
    elif tipus == "avis":
        triangle = np.array([(cx, cy - r), (cx + r, cy + r), (cx - r, cy + r)], np.int32)
        cv2.fillPoly(imatge, [triangle], color, cv2.LINE_AA)
        cv2.line(imatge, (cx, cy - r // 3), (cx, cy + r // 3), NEGRE, 3, cv2.LINE_AA)
        cv2.circle(imatge, (cx, cy + r * 2 // 3), 2, NEGRE, -1)


def _boto(llenc, x0, y0, x1, y1, text, accio, principal=False, actiu=True, icona=None):
    """Botó primari (vermell, ple) o secundari (vora blanca)."""
    if principal:
        _rectangle_arrodonit(llenc.imatge, x0, y0, x1, y1, VERMELL if actiu else GRIS_FOSC)
    else:
        _rectangle_arrodonit(llenc.imatge, x0, y0, x1, y1, GRIS_CLAR if actiu else GRIS_FOSC, gruix=1)
    color = BLANC if actiu else GRIS
    petit = y1 - y0 < 44
    mida = 15 if petit else 24 if principal else 17
    ample_text, alt_text = mida_text(text, mida, True)
    x_text = (x0 + x1) / 2 - ample_text / 2 + (16 if icona else 0)
    if icona:
        _icona(llenc.imatge, icona, x_text - (18 if petit else 24), (y0 + y1) / 2, 10 if petit else 18, color)
    llenc.text(text, x_text, (y0 + y1) / 2 - alt_text / 2, mida, color, negreta=True)
    if actiu:
        llenc.clic(x0, y0, x1, y1, accio)


# --- Càmera ---

def _dibuixar_mans(imatge, mans, color):
    """Esquelet de les mans (ja suavitzades i en mirall), fi i una mica transparent.
    Més tènue si la mà s'ha perdut un moment."""
    alt, ample = imatge.shape[:2]
    for punts_ma, opacitat in mans:
        capa = imatge.copy()
        punts = [(int(x * ample), int(y * alt)) for x, y in punts_ma]
        for a, b in CONNEXIONS_MA:
            cv2.line(capa, punts[a], punts[b], color, 2, cv2.LINE_AA)
        for punt in punts:
            cv2.circle(capa, punt, 3, color, -1, cv2.LINE_AA)
        opacitat = 0.7 * opacitat
        cv2.addWeighted(capa, opacitat, imatge, 1 - opacitat, 0, dst=imatge)


def _encaixar(llenc, imatge):
    """Posa la imatge a la zona de la càmera (900 x 720): alçada sencera i retallada pels costats."""
    alt, ample = imatge.shape[:2]
    nou_ample = int(round(ample * ALT / alt))
    reduida = cv2.resize(imatge, (nou_ample, ALT), interpolation=cv2.INTER_AREA)
    if nou_ample >= AMPLE_CAMERA:
        x = (nou_ample - AMPLE_CAMERA) // 2
        llenc.imatge[:, :AMPLE_CAMERA] = reduida[:, x:x + AMPLE_CAMERA]
    else:  # més estreta que la zona: centrada, amb negre als costats
        x = (AMPLE_CAMERA - nou_ample) // 2
        llenc.imatge[:, x:x + nou_ample] = reduida


def _color_vora(estudi):
    """El marc diu l'estat: vermell gravant, blanc al compte enrere, gris en repòs."""
    if estudi.estat == Estat.GRAVANT:
        return VERMELL
    if estudi.estat in (Estat.COMPTE, Estat.COL_LOCA_T):
        return BLANC
    return GRIS_FOSC


def _missatge_camera(estudi, ara, instruccio, avis):
    """L'únic missatge de la càmera: (text, és un avís). Primer l'enquadrament, després l'acció."""
    abans_de_gravar = estudi.estat in (Estat.A_PUNT, Estat.COMPTE, Estat.COL_LOCA_T)
    numero = estudi.indicador(ara)[0]
    if abans_de_gravar and instruccio:
        if estudi.estat == Estat.COMPTE:
            return f"{numero}  ·  {instruccio}", True
        return instruccio, True
    if estudi.text_missatge(ara):
        return estudi.text_missatge(ara), False
    if avis and estudi.estat != Estat.GRAVANT:
        return avis, True
    if estudi.estat == Estat.DESCARTADA:
        return numero, True
    return numero, False


def camera(llenc, fotograma, estudi, ara, mans_suaus=(), instruccio=None, avis=None):
    """La càmera en mirall, neta: el marc de color, les mans i un sol missatge a baix."""
    imatge = cv2.flip(fotograma.imatge, 1)  # mirall
    # Els punts de MediaPipe són de la imatge original: es giren per dibuixar-los en mirall
    _dibuixar_mans(imatge, [(np.column_stack([1 - m.punts[:, 0], m.punts[:, 1]]), m.opacitat)
                            for m in mans_suaus], VERMELL if estudi.estat == Estat.GRAVANT else BLANC)
    _encaixar(llenc, imatge)
    if estudi.acabat:
        _pantalla_final(llenc, estudi)
        if estudi.text_missatge(ara):  # p. ex. el resultat de Comparteix
            _missatge(llenc, estudi.text_missatge(ara), False)
        return

    cv2.rectangle(llenc.imatge, (GRUIX_VORA // 2, GRUIX_VORA // 2),
                  (AMPLE_CAMERA - GRUIX_VORA // 2 - 1, ALT - GRUIX_VORA // 2 - 1), _color_vora(estudi), GRUIX_VORA)
    if estudi.mode == Mode.GRAVAR and estudi.estat == Estat.DESADA and estudi.resultat:
        _resultat_presa(llenc, estudi, ara)  # tapa la càmera: no cal res més
        if estudi.text_missatge(ara):
            _missatge(llenc, estudi.text_missatge(ara), False)
        return

    text, es_avis = _missatge_camera(estudi, ara, instruccio, avis)
    gran = estudi.estat == Estat.COMPTE and not es_avis  # el número del compte enrere, ben gros
    _missatge(llenc, text, es_avis, gran, gravant=estudi.estat == Estat.GRAVANT)
    _etiquetes_deteccio(llenc, fotograma, estudi.estat == Estat.GRAVANT)

    if estudi.en_transicio:
        llenc.textos.clear()  # només «Fet! Següent», sense res més
        _transparent(llenc.imatge, 0, 0, AMPLE_CAMERA, ALT, NEGRE, 0.78)
        llenc.text("Fet!", AMPLE_CAMERA / 2, ALT / 2 - 100, 84, VERD, True, "centre")
        llenc.text(f"Següent: {estudi.glosa}", AMPLE_CAMERA / 2, ALT / 2 + 20, 52, BLANC, True, "centre")


def _missatge(llenc, text, es_avis=False, gran=False, gravant=False):
    """Una píndola fosca a baix i al centre. Els avisos i la gravació porten un punt vermell."""
    mida = 64 if gran else 24
    if mida_text(text, mida, True)[0] > AMPLE_CAMERA - 160:
        mida = 18
    ample_text, alt_text = mida_text(text, mida, True)
    punt = 26 if es_avis or gravant else 0
    x0 = AMPLE_CAMERA / 2 - (ample_text + punt) / 2 - 28
    x1 = AMPLE_CAMERA / 2 + (ample_text + punt) / 2 + 28
    y1 = ALT - 40
    y0 = y1 - alt_text - (40 if gran else 32)
    _pastilla(llenc.imatge, x0, y0, x1, y1, NEGRE, 0.8)
    if punt:
        _icona(llenc.imatge, "punt", x0 + 34, (y0 + y1) / 2, 12, VERMELL)
    llenc.text(text, x0 + 28 + punt, (y0 + y1) / 2 - alt_text / 2, mida, BLANC, True)


def _etiquetes_deteccio(llenc, fotograma, gravant):
    """Què es detecta, discret, a baix a l'esquerra: un punt i un text petit per «Mà dreta»,
    «Mà esquerra» i «Braços». Blanc si es detecta, gris si no. Dreta i esquerra de qui signa.

    Mentre es grava, el que falta es torna vermell; una sola mà no és cap problema (hi ha
    signes d'una mà), així que la mà que falta només és vermella si no se'n veu cap."""
    fila = fotograma.fila
    cos = fotograma.cos_principal
    bracos = cos is not None and all(getattr(cos[i], "visibility", 1.0) > 0.5 for i in (13, 14, 15, 16))
    dreta = esquelet.punts_ma(fila, config.INICI_MA_DRETA) is not None
    esquerra = esquelet.punts_ma(fila, config.INICI_MA_ESQUERRA) is not None
    cap_ma = not (dreta or esquerra)
    etiquetes = (("Mà dreta", dreta, cap_ma), ("Mà esquerra", esquerra, cap_ma), ("Braços", bracos, True))
    # Una sota l'altra, sobre un fons fosc i suau perquè es llegeixin sobre qualsevol paret
    x0, y1 = GRUIX_VORA + 16, ALT - 40
    y0 = y1 - 3 * 24 - 16
    _transparent(llenc.imatge, x0, y0, x0 + 128, y1, NEGRE, 0.6)
    for i, (text, detectat, greu) in enumerate(etiquetes):
        color = BLANC if detectat else (VERMELL if gravant and greu else GRIS)
        y = y0 + 8 + i * 24
        _icona(llenc.imatge, "punt" if detectat else "cercle", x0 + 16, y + 12, 8, color)
        llenc.text(text, x0 + 28, y + 5, TEXT_PETIT, color, True)


def _resultat_presa(llenc, estudi, ara):
    """Després de desar: la presa (vermell) sobre la referència (blanc) i la nota per grup."""
    resultat = estudi.resultat
    _transparent(llenc.imatge, GRUIX_VORA, GRUIX_VORA, AMPLE_CAMERA - GRUIX_VORA, ALT - GRUIX_VORA, NEGRE, 0.9)
    if resultat.dubte:  # desada, però no compta: es pot tornar a gravar
        llenc.text(f"Desada com a dubtosa: {resultat.dubte.lower()}", 40, 34, 30, VERMELL, True)
    else:
        llenc.text(f"Desada · {resultat.glosa} {estudi.fetes(resultat.glosa)} de {estudi.repeticions}",
                   40, 34, 30, BLANC, True)

    # Esquerra: els dos esquelets animats i el camí dels canells
    x0, y0, x1, y1 = 40, 100, 460, 560
    cv2.rectangle(llenc.imatge, (x0, y0), (x1, y1), GRIS_FOSC, 1)
    requadre = esquelet.Requadre(0, 30, x1 - x0, y1 - y0 + 30, amplada=3.4)
    tros = llenc.imatge[y0:y1, x0:x1]  # el que surt del requadre queda tallat
    if resultat.referencia is not None:
        esquelet.dibuixar_recorregut(tros, resultat.referencia, requadre, GRIS)
        esquelet.dibuixar(tros, esquelet.fotograma_animat(resultat.referencia, ara), requadre, BLANC)
    esquelet.dibuixar_recorregut(tros, resultat.punts, requadre, VERMELL)
    esquelet.dibuixar(tros, esquelet.fotograma_animat(resultat.punts, ara), requadre, VERMELL, 3,
                      cos=resultat.referencia is None)
    # Llegenda
    cv2.line(llenc.imatge, (x0 + 14, y1 + 24), (x0 + 40, y1 + 24), BLANC, 3)
    llenc.text("Referència", x0 + 48, y1 + 16, 16, GRIS_CLAR)
    cv2.line(llenc.imatge, (x0 + 160, y1 + 24), (x0 + 186, y1 + 24), VERMELL, 3)
    llenc.text("Aquesta presa", x0 + 194, y1 + 16, 16, GRIS_CLAR)

    # Dreta: la nota
    x = 500
    if resultat.referencia is None:
        llenc.text("Primera presa d'aquest signe:", x, 130, 20, GRIS_CLAR)
        llenc.text("serà la referència.", x, 160, 20, GRIS_CLAR)
    elif resultat.nota is None:
        llenc.text("Encara no hi ha prou preses", x, 130, 20, GRIS_CLAR)
        llenc.text(f"per posar nota (calen {config.MINIM_PRESES_NOTA}).", x, 160, 20, GRIS_CLAR)
    else:
        _nota(llenc, resultat.nota, x, 120)
    if resultat.dubte:
        llenc.text("No compta ni s'aprèn d'ella:", x, 430, 24, BLANC, True)
        llenc.text("la vols tornar a gravar?", x, 462, 24, BLANC, True)
    elif resultat.molt_diferent:
        llenc.text("Aquesta presa és diferent", x, 430, 24, BLANC, True)
        llenc.text("de les altres. La vols repetir?", x, 462, 24, BLANC, True)
    if resultat.cal_preguntar:
        _boto(llenc, x, 500, x + 170, 546, "Repeteix (R)", ("tecla", ord("r")))
        llenc.text("o ESPAI continua", x + 186, 514, 18, GRIS_CLAR)
    else:
        llenc.text("ESPAI per continuar", x, 510, 18, GRIS)


def _nota(llenc, nota, x, y, petita=False):
    """Una fila per grup (Forma, Ubicació, Moviment) amb tres boles i el nivell."""
    colors = {NIVELLS[0]: VERD, NIVELLS[1]: BLANC, NIVELLS[2]: VERMELL}
    plenes = {NIVELLS[0]: 3, NIVELLS[1]: 2, NIVELLS[2]: 1}
    alt_fila, mida = (34, 17) if petita else (90, 24)
    for i, nom in enumerate(NOMS_GRUPS):
        nivell = nota.grups[nom]
        yy = y + i * alt_fila
        llenc.text(nom, x, yy, mida, GRIS_CLAR)
        x_boles = x + (110 if petita else 0)
        y_boles = yy + (mida // 2 + 1 if petita else 44)
        for b in range(3):
            _icona(llenc.imatge, "punt" if b < plenes[nivell] else "cercle", x_boles + 8 + b * 22, y_boles,
                   12 if petita else 16, colors[nivell] if b < plenes[nivell] else GRIS)
        llenc.text(nivell, x_boles + 80, y_boles - mida // 2 - (0 if petita else 2), mida, colors[nivell], True)


def _pantalla_final(llenc, estudi):
    """«Tot gravat!»: resum de preses per signe (les dubtoses en vermell)."""
    _transparent(llenc.imatge, 0, 0, AMPLE_CAMERA, ALT, NEGRE, 0.88)
    llenc.text("Tot gravat!", AMPLE_CAMERA / 2, 100, 64, VERD, True, "centre")
    llenc.text("Comparteix-ho amb l'equip, revisa les dubtoses o surt.", AMPLE_CAMERA / 2, 180, 22, GRIS_CLAR,
               alinear="centre")
    resum = estudi.resum()
    x_glosa, x_fetes, x_dubtes = 210, 520, 690
    llenc.text("Signe", x_glosa, 235, 17, GRIS)
    llenc.text("Preses", x_fetes, 235, 17, GRIS, alinear="dreta")
    llenc.text("Dubtoses", x_dubtes, 235, 17, GRIS, alinear="dreta")
    alt_fila = min(40, (ALT - 300) // max(len(resum), 1))
    for i, (glosa, fetes, dubtoses) in enumerate(resum):
        y = 270 + i * alt_fila
        _icona(llenc.imatge, "check", x_glosa - 26, y + 11, 14, VERD)
        llenc.text(glosa, x_glosa, y, 22, BLANC, True)
        llenc.text(str(fetes), x_fetes, y, 22, BLANC, alinear="dreta")
        llenc.text(str(dubtoses) if dubtoses else "0", x_dubtes, y, 22, VERMELL if dubtoses else GRIS, dubtoses > 0,
                   alinear="dreta")


def _pregunta(llenc, estudi):
    """La pregunta de confirmació (esborrar o sortir) a sobre de la zona de l'esquerra."""
    pregunta = estudi.text_confirmacio()
    if not pregunta:
        return
    llenc.textos.clear()  # els textos de sota quedarien per sobre de la pregunta
    _transparent(llenc.imatge, 0, 0, AMPLE_CAMERA, ALT, NEGRE, 0.85)
    sortir = estudi.confirmacio[0] == "sortir"
    mida = 40 if mida_text(pregunta, 40, True)[0] < AMPLE_CAMERA - 60 else 30
    llenc.text(pregunta, AMPLE_CAMERA / 2, ALT / 2 - 90, mida, BLANC, True, "centre")
    if not sortir:
        llenc.text("No es pot desfer.", AMPLE_CAMERA / 2, ALT / 2 - 32, 22, GRIS, False, "centre")
    _boto(llenc, AMPLE_CAMERA / 2 - 240, ALT / 2 + 20, AMPLE_CAMERA / 2 - 16, ALT / 2 + 86,
          "Sí, surt (S)" if sortir else "Sí, esborra (S)", ("tecla", ord("s")), principal=True)
    _boto(llenc, AMPLE_CAMERA / 2 + 16, ALT / 2 + 20, AMPLE_CAMERA / 2 + 240, ALT / 2 + 86,
          "No (N)", ("tecla", ord("n")))


# --- Revisa: miniatures de les preses ---

COLUMNES_REVISA = 3
MIDA_MINIATURA = (260, 146)  # ample, alt


def revisa(llenc, estudi, miniatures=(), durades=(), qualitats=()):
    """Graella de les preses del signe actual (vídeos en bucle), amb la triada en vermell.

    miniatures: una imatge (alt, ample, 3) per presa; durades: segons de cada presa (o None);
    qualitats: None si la presa és bona o el motiu del dubte (p. ex. «Massa curta»)."""
    llenc.imatge[:, :AMPLE_CAMERA] = NEGRE
    preses = estudi.preses_revisa()
    llenc.text(f"Preses de {estudi.glosa}", 40, 32, 32, BLANC, True)
    llenc.text("Fes clic en una presa (o fletxes) i tria què en vols fer, a la dreta.", 40, 78, 18, GRIS)
    n_dubtoses = sum(1 for q in qualitats if q)
    if n_dubtoses:  # les dubtoses (vora vermella) val la pena mirar-les
        text = f"{n_dubtoses} dubtos{'a' if n_dubtoses == 1 else 'es'}"
        _icona(llenc.imatge, "punt", AMPLE_CAMERA - 40 - mida_text(text, 18, True)[0] - 16, 44, 10, VERMELL)
        llenc.text(text, AMPLE_CAMERA - 40, 34, 18, BLANC, True, "dreta")
    if not preses:
        llenc.text("Encara no hi ha cap presa d'aquest signe.", AMPLE_CAMERA / 2, ALT / 2, 26, GRIS, False, "centre")
        return
    ample_cel, alt_cel = MIDA_MINIATURA
    separacio = 22
    for i, presa in enumerate(preses):
        fila, columna = divmod(i, COLUMNES_REVISA)
        x0 = 40 + columna * (ample_cel + separacio)
        y0 = 118 + fila * (alt_cel + separacio + 26)
        if y0 + alt_cel > ALT - 30:
            llenc.text(f"i {len(preses) - i} més (fes servir les fletxes)", x0, y0, 20, GRIS)
            break
        if i < len(miniatures):
            llenc.imatge[y0:y0 + alt_cel, x0:x0 + ample_cel] = miniatures[i]
        else:
            llenc.imatge[y0:y0 + alt_cel, x0:x0 + ample_cel] = GRIS_FOSC
        triada = i == estudi.seleccionada
        dubte = qualitats[i] if i < len(qualitats) else None
        # La triada, amb vora blanca gruixuda; les dubtoses, amb vora vermella
        cv2.rectangle(llenc.imatge, (x0 - 3, y0 - 3), (x0 + ample_cel + 3, y0 + alt_cel + 3),
                      BLANC if triada else VERMELL if dubte else GRIS_FOSC, 5 if triada else 2 if dubte else 1)
        llenc.text(f"#{numero_presa(presa)}", x0, y0 + alt_cel + 10, 18, BLANC, True)
        durada = durades[i] if i < len(durades) else None
        if durada:
            llenc.text(f"{durada:.1f} s".replace(".", ","), x0 + ample_cel, y0 + alt_cel + 10, 18, GRIS,
                       alinear="dreta")
        if dubte:  # presa dubtosa: etiqueta amb un punt vermell a sobre del vídeo
            ample_text = mida_text(dubte, 15, True)[0]
            cv2.rectangle(llenc.imatge, (x0, y0), (x0 + ample_text + 34, y0 + 28), NEGRE, -1)
            _icona(llenc.imatge, "punt", x0 + 13, y0 + 14, 10, VERMELL)
            llenc.text(dubte, x0 + 26, y0 + 8, 15, BLANC, True)
        llenc.clic(x0, y0, x0 + ample_cel, y0 + alt_cel, ("presa", i))



# --- Panell de la dreta ---

def _punts_progres(llenc, fetes, total, y):
    """Una bola per repetició: vermella les fetes, gris les que falten."""
    pas = min(25, (AMPLE - X_PANELL - 2 * MARGE - 16) // max(total - 1, 1))
    per_fila = max(1, (AMPLE - X_PANELL - 2 * MARGE - 16) // pas + 1)
    for i in range(total):
        fila, columna = divmod(i, per_fila)
        _icona(llenc.imatge, "punt", X_PANELL + MARGE + 8 + columna * pas, y + 8 + fila * 25, min(16, pas - 5),
               VERMELL if i < fetes else GRIS_FOSC)
    return y + 25 * ((total - 1) // per_fila + 1)


def _llista_signes(llenc, estudi, y0, y1):
    """La llista de signes amb el recompte: ✓ fet, ● l'actual, ○ pendent. Clic per canviar-hi."""
    alt_fila = 32
    visibles = max(1, (y1 - y0) // alt_fila)
    actual = estudi.index if estudi.index is not None else 0
    inici = max(0, min(actual - visibles // 2, len(estudi.glosses) - visibles))
    for i, glosa in enumerate(estudi.glosses[inici:inici + visibles]):
        y = y0 + i * alt_fila
        fetes = estudi.fetes(glosa)
        es_actual = glosa == estudi.glosa
        if es_actual:
            cv2.rectangle(llenc.imatge, (X_PANELL + 16, y), (AMPLE - 16, y + alt_fila - 4), GRIS_FOSC, -1)
            cv2.rectangle(llenc.imatge, (X_PANELL + 16, y), (X_PANELL + 19, y + alt_fila - 4), VERMELL, -1)
        acabat = fetes >= estudi.repeticions
        icona, color = ("check", VERD) if acabat else ("punt", VERMELL) if es_actual else ("cercle", GRIS)
        _icona(llenc.imatge, icona, X_PANELL + MARGE + 8, y + alt_fila / 2 - 2, 12, color)
        llenc.text(glosa, X_PANELL + MARGE + 28, y + 7, TEXT, BLANC if es_actual or not acabat else GRIS, es_actual)
        llenc.text(f"{fetes}/{estudi.repeticions}", AMPLE - MARGE, y + 8, TEXT_PETIT, GRIS, alinear="dreta")
        llenc.clic(X_PANELL, y, AMPLE, y + alt_fila, ("signe", glosa))


def _resultat_prova(llenc, resultat, y, nota_prova=None):
    x = X_PANELL + MARGE
    if nota_prova:  # desglossament respecte a la referència del signe reconegut
        glosa, nota = nota_prova
        llenc.text(f"Comparat amb {glosa}:", x, ALT - 360, 15, GRIS)
        _nota(llenc, nota, x, ALT - 336, petita=True)
    if not resultat:
        llenc.text("Prem Comença, fes un signe", x, y, 19, GRIS)
        llenc.text("i prem Para.", x, y + 28, 19, GRIS)
        return
    if resultat[0][0] == "?":
        llenc.text("No ho sé", x, y, 46, GRIS_CLAR, True)
        llenc.text("Els més semblants:", x, y + 62, 18, GRIS)
        resultat, y = resultat[1:], y + 100
        primer_gran = False
    else:
        primer_gran = True
    for posicio, (glosa, confianca) in enumerate(resultat[:2 if nota_prova else 3]):
        gran = posicio == 0 and primer_gran
        mida = 42 if gran else 24
        llenc.text(glosa, x, y, mida, BLANC if gran else GRIS_CLAR, gran)
        llenc.text(f"{confianca:.0%}", AMPLE - MARGE, y + (12 if gran else 3), 20, GRIS, alinear="dreta")
        y += mida + 14
        amplada = int((AMPLE - X_PANELL - 2 * MARGE) * confianca)
        cv2.rectangle(llenc.imatge, (x, y - 6), (x + max(amplada, 2), y), VERMELL if gran else GRIS, -1)
        y += 24


def _surt(llenc):
    """«✕ Surt» a dalt a la dreta: un enllaç de text discret, sense contorn."""
    ample = mida_text("Surt", TEXT, True)[0]
    x1 = AMPLE - MARGE
    x0 = x1 - ample - 22
    _icona(llenc.imatge, "creu", x0 + 6, 33, 10, GRIS_CLAR)
    llenc.text("Surt", x0 + 22, 25, TEXT, GRIS_CLAR, True)
    llenc.clic(x0 - 8, 16, x1 + 8, 50, ("tecla", ord("q")))


def panell(llenc, estudi, nom_persona, ara=0.0):
    """El panell negre de la dreta: signe, progrés, llista i botons."""
    llenc.imatge[:, X_PANELL:] = NEGRE
    x = X_PANELL + MARGE
    llenc.text(f"Grava: {nom_persona}", x, 26, TEXT_PETIT, GRIS)
    _surt(llenc)
    alt_botons = 290 if estudi.mode == Mode.REVISA or estudi.acabat else 184
    y_botons = ALT - alt_botons

    if estudi.mode == Mode.PROVA:
        llenc.text("Prova-ho", x, 56, 44, BLANC, True)
        _resultat_prova(llenc, estudi.resultat_prova, 136, estudi.nota_prova)
    elif estudi.acabat:
        llenc.text("Tot gravat!", x, 56, 44, VERD, True)
        llenc.text("Tria un signe per fer-ne més.", x, 120, TEXT, GRIS)
        _llista_signes(llenc, estudi, 160, y_botons - 16)
    else:
        mida = 48 if mida_text(estudi.glosa, 48, True)[0] < AMPLE - X_PANELL - 2 * MARGE else 32
        llenc.text(estudi.glosa, x, 56, mida, BLANC, True)
        y = _punts_progres(llenc, estudi.fetes(), estudi.repeticions, 128)
        llenc.text(f"{min(estudi.fetes(), estudi.repeticions)} de {estudi.repeticions}", x, y + 8, TEXT, GRIS_CLAR)
        y += 40
        cv2.line(llenc.imatge, (x, y), (AMPLE - MARGE, y), GRIS_FOSC, 1)
        _llista_signes(llenc, estudi, y + 8, y_botons - 16)

    meitat = (X_PANELL + AMPLE) // 2
    if estudi.mode == Mode.REVISA:
        presa = estudi.presa_triada()
        n = len(estudi.preses_revisa())
        numero = f" {numero_presa(presa)}" if presa else ""
        llenc.text(f"Presa{numero} triada:" if presa else "No hi ha cap presa", x, y_botons, TEXT, GRIS)
        _boto(llenc, x, y_botons + 32, AMPLE - MARGE, y_botons + 88, "Torna a gravar-la (R)", ("tecla", ord("r")),
              principal=True, actiu=presa is not None)
        _boto(llenc, x, y_botons + 104, AMPLE - MARGE, y_botons + 144, "Esborra-la (X)", ("tecla", ord("x")),
              actiu=presa is not None)
        _boto(llenc, x, y_botons + 160, AMPLE - MARGE, y_botons + 200, f"Esborra-les totes ({n}) (B)",
              ("tecla", ord("b")), actiu=n > 0)
        _boto(llenc, x, y_botons + 216, AMPLE - MARGE, y_botons + 256, "Torna (ESC)", ("tecla", 27))
        return
    if estudi.acabat:
        _boto(llenc, x, y_botons + 32, AMPLE - MARGE, y_botons + 96, "Comparteix (C)", ("tecla", ord("c")),
              principal=True)
        _boto(llenc, x, y_botons + 112, meitat - 8, y_botons + 152, "Revisa (G)", ("tecla", ord("g")))
        _boto(llenc, meitat + 8, y_botons + 112, AMPLE - MARGE, y_botons + 152, "Prova-ho (P)", ("tecla", ord("p")))
        _boto(llenc, x, y_botons + 168, AMPLE - MARGE, y_botons + 208, "Surt (Q)", ("tecla", ord("q")))
        return
    if estudi.estat == Estat.GRAVANT:
        text, icona = "Fi del signe", "quadrat"
    elif estudi.estat == Estat.DESADA:
        text, icona = "Continua", None
    elif estudi.gravant:  # compte enrere o esperant que es col·loqui
        text, icona = "Cancel·la", "creu"
    else:
        text, icona = "Comença", "punt"
    _boto(llenc, x, y_botons, AMPLE - MARGE, y_botons + 64, text, ("tecla", ord(" ")),
          principal=True, actiu=estudi.pot_comencar, icona=icona)
    _boto(llenc, x, y_botons + 80, meitat - 8, y_botons + 120, "Revisa (G)", ("tecla", ord("g")),
          actiu=not estudi.gravant)
    prova = "Grava (P)" if estudi.mode == Mode.PROVA else "Prova-ho (P)"
    _boto(llenc, meitat + 8, y_botons + 80, AMPLE - MARGE, y_botons + 120, prova, ("tecla", ord("p")),
          actiu=not estudi.gravant)
    # Ajuda de tecles al peu, en dues línies petites
    automatica = "sí" if estudi.parada_automatica else "no"
    llenc.text("ESPAI o Enter: comença / fi del signe  ·  fletxes canvien de signe",
               x, ALT - 48, TEXT_PETIT, GRIS)
    llenc.text(f"A parada automàtica: {automatica}  ·  Q surt", x, ALT - 28, TEXT_PETIT, GRIS)
    llenc.clic(X_PANELL, ALT - 32, AMPLE, ALT - 8, ("tecla", ord("a")))


def finestra(fotograma, estudi, ara, nom_persona, mans_suaus=(), instruccio=None, avis=None,
             miniatures=(), durades=(), qualitats=()):
    """Tota la finestra (1280 x 720). Retorna (imatge, zones de clic)."""
    llenc = Llenc()
    if estudi.mode == Mode.REVISA:
        revisa(llenc, estudi, miniatures, durades, qualitats)
    else:
        camera(llenc, fotograma, estudi, ara, mans_suaus, instruccio, avis)
    _pregunta(llenc, estudi)
    panell(llenc, estudi, nom_persona, ara)
    return llenc.acabar(), llenc.zones
