"""Estudi: gravar els signes en una sola finestra.

Ús (des de la carpeta del projecte):
    .venv/bin/python eines/estudi.py --persona jon
    .venv/bin/python eines/estudi.py --persona anna --esquerrana --signes signes_prova.txt --repeticions 15

Cada repetició:
    1. Comença (ESPAI o clic): compte enrere de 5 s per anar al lloc.
    2. Si encara no estàs ben col·locat, «Col·loca't» amb una instrucció; comença sola quan ho estàs.
    3. «Gravant»: fes el signe i baixa les mans (parada automàtica) o prem Para.
       Surt «Desada» o «Descartada: motiu».
Quan un signe té totes les repeticions surt «Fet! Següent: X»; quan estan tots, «Tot gravat!».
Si ja havies gravat, continues on ho havies deixat.

Tecles:
    ESPAI o Enter  comença / fi del signe / continua
    P       prova-ho (reconèixer en lloc de desar)
    R       (al resultat d'una presa) esborra-la i torna-la a gravar
    G       revisa les preses           A   parada automàtica en baixar les mans (sí / no)
    V       veure el signe (YouTube)    C   comparteix (com eines/sincronitza.py)
    fletxes amunt/avall: canviar de signe        Q   surt
    A Revisa: fletxes per triar, R torna a gravar la presa, X l'esborra, B les esborra totes, ESC torna.

Les dades es desen a dades/ (vegeu el LLEGEIX-ME, «On es guarden les dades»).
"""
import argparse
import sys
import threading
import time
import webbrowser
from pathlib import Path

import cv2

ARREL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARREL))  # per poder importar lsc
from lsc import config, dibuix, enquadrament  # noqa: E402
from lsc.album import Album  # noqa: E402
from lsc.emmagatzematge import Magatzem, llegir_punts, normalitzar_glosa  # noqa: E402
from lsc.estudi import Estat, Estudi, Mode, dubte_presa  # noqa: E402
from lsc.miniatures import Miniatura  # noqa: E402
from lsc.preses import espatlles_estranyes  # noqa: E402
from lsc.punts import Rellotge, analitzar_fotograma, crear_detectors  # noqa: E402
from lsc.sincronitzacio import sincronitzar  # noqa: E402
from lsc.suavitzat import SuavitzadorMans  # noqa: E402

NOM_FINESTRA = "Estudi LSC"

# La càmera pot trigar a donar el primer fotograma (permís acabat de concedir,
# càmera ocupada un moment). S'espera una mica abans de rendir-se.
INTENTS_CAMERA = 25      # 25 intents de 0,2 s = 5 segons
ESPERA_CAMERA_S = 0.2
ESPERA_PRIMERA_IMATGE_S = 5.0
MAXIM_CAMERES_A_PROVAR = 4

MISSATGE_SENSE_CAMERA = (
    "No s'ha pogut llegir cap càmera.\n"
    "  1. Comprova que la Terminal (o VS Code) tingui permís de càmera a\n"
    "     Ajustos del Sistema > Privadesa i seguretat > Càmera.\n"
    "  2. Si acabes de desconnectar el mòbil com a càmera, espera uns segons:\n"
    "     macOS triga a tornar a exposar la càmera del portàtil.\n"
    "  3. Comprova que cap altra aplicació (Zoom, Teams, FaceTime…) la faci servir."
)


def _primera_imatge(camera, espera):
    """Primera imatge de la càmera, o None si no arriba dins de `espera` segons.

    `read()` es pot bloquejar si el sistema no dona la càmera (permís denegat o una
    altra aplicació fent-la servir): per això es fa en un fil amb un màxim de temps.
    """
    resultat = {}

    def _llegeix():
        try:
            llegit, imatge = camera.read()
            resultat["imatge"] = imatge if (llegit and camera.isOpened()) else None
        except Exception:
            resultat["imatge"] = None

    fil = threading.Thread(target=_llegeix, daemon=True)
    fil.start()
    fil.join(espera)
    return resultat.get("imatge")


def obrir_camera(font=None):
    """Obre la càmera i retorna-la amb la primera imatge ja llesta, o None.

    font: None     prova les càmeres 0..3 i es queda la primera que doni imatge
                   (en connectar o desconnectar el mòbil, macOS canvia els números).
          número   aquesta càmera en concret.
          text     un vídeo en lloc de la càmera.
    """
    if font is not None and not isinstance(font, int):
        return cv2.VideoCapture(font)

    for index in ([font] if font is not None else range(MAXIM_CAMERES_A_PROVAR)):
        camera = cv2.VideoCapture(index)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        imatge = _primera_imatge(camera, ESPERA_PRIMERA_IMATGE_S)
        if imatge is not None:
            alt, ample = imatge.shape[:2]
            print(f"Càmera {index}: {ample}x{alt}", flush=True)
            return camera
        camera.release()
        print(f"   (càmera {index}: sense imatge)", flush=True)
    return None
# Codis de les fletxes amb cv2.waitKeyEx (macOS, Linux i Windows en donen de diferents)
ESQUERRA = {63234, 65361, 2424832}
AMUNT = {63232, 65362, 2490368}
DRETA = {63235, 65363, 2555904}
AVALL = {63233, 65364, 2621440}
ESC = 27


def instruccio(enquadrador, fotograma):
    """Què ha de fer la persona per col·locar-se bé (una sola cosa), o None si ja està bé."""
    text = enquadrador.actualitzar(fotograma)
    if text is None and espatlles_estranyes(fotograma.fila):
        text = "Allunya't un pas"
    return text


def avis(fotograma):
    """L'avís més important mentre es grava (només un), o None."""
    if fotograma.lluminositat < config.LLINDAR_POCA_LLUM:
        return "Més llum"
    if fotograma.persones > 1:
        return "Només hi ha de sortir una persona"
    if fotograma.persones == 0:
        return "No et veig: posa't davant de la càmera"
    return None


def llegir_glosses(ruta):
    """Una glosa per línia (les línies buides no compten)."""
    return [normalitzar_glosa(l) for l in Path(ruta).read_text(encoding="utf-8").splitlines() if l.strip()]


class Revisio:
    """Els vídeos de les preses que es veuen al mode Revisa (es tornen a obrir quan canvien)."""

    def __init__(self):
        self.clau, self.miniatures, self.durades, self.qualitats = None, [], [], []

    def actualitzar(self, estudi):
        preses = estudi.preses_revisa()
        clau = tuple(p.ruta for p in preses)
        if clau != self.clau:
            self.tancar()
            self.clau = clau
            self.miniatures = [Miniatura(estudi.magatzem.videos / p.glosa / f"{p.nom}.mp4") for p in preses]
            punts = [llegir_punts(p.ruta) for p in preses]
            self.durades = [len(files) / config.FPS_CAMERA for files in punts]
            self.qualitats = [dubte_presa(p) for p in preses]  # motiu del dubte o None
        ample, alt = dibuix.MIDA_MINIATURA
        return [m.seguent(ample, alt) for m in self.miniatures], self.durades, self.qualitats

    def tancar(self):
        for miniatura in self.miniatures:
            miniatura.tancar()
        self.clau, self.miniatures, self.durades, self.qualitats = None, [], [], []


class Comparticio:
    """El botó Comparteix: fa el mateix que eines/sincronitza.py en un fil a part
    (perquè la finestra no es quedi aturada) i en mostra el resultat."""

    def __init__(self, carpeta, nom_persona):
        self.carpeta, self.nom_persona = carpeta, nom_persona
        self.fil, self.resultat = None, None

    def comencar(self, estudi, ara):
        if self.fil and self.fil.is_alive():
            return
        estudi.avisar("Compartint les gravacions...", ara + 60)
        self.resultat = None
        self.fil = threading.Thread(target=self._executar, daemon=True)
        self.fil.start()

    def _executar(self):
        self.resultat = sincronitzar(self.carpeta, self.nom_persona)

    def comprovar(self, estudi, ara):
        """Si ha acabat, mostra el resultat (una sola vegada)."""
        if self.resultat is not None:
            resultat, self.resultat = self.resultat, None
            estudi.avisar(("Compartit: " if resultat.correcte else "No s'ha pogut compartir: ") + resultat.missatge,
                          ara + 5)
            if not resultat.correcte and resultat.detalls:
                print("Detalls de git:\n" + resultat.detalls)


def tecla(estudi, codi, ara, comparticio=None):
    """Fa el que toca amb una tecla (o un clic a un botó)."""
    if estudi.confirmacio is not None:  # hi ha una pregunta: només Sí o No
        if codi in (ord("s"), ord("S")):
            estudi.confirmar(True, ara)
        elif codi in (ord("n"), ord("N"), ESC):
            estudi.confirmar(False, ara)
        return
    if codi in (ord("q"), ord("Q")):
        estudi.demanar_sortir()
        return
    if estudi.mode == Mode.REVISA:
        if codi in (ESC, ord("g"), ord("G")):
            estudi.alternar_revisa(ara)
        elif codi in ESQUERRA:
            estudi.moure_seleccio(-1)
        elif codi in DRETA:
            estudi.moure_seleccio(1)
        elif codi in AMUNT:
            estudi.moure_seleccio(-dibuix.COLUMNES_REVISA)
        elif codi in AVALL:
            estudi.moure_seleccio(dibuix.COLUMNES_REVISA)
        elif codi in (ord("x"), ord("X")):
            estudi.demanar_esborrar_presa()
        elif codi in (ord("r"), ord("R")):
            estudi.demanar_repetir_presa()
        elif codi in (ord("b"), ord("B")):
            estudi.demanar_esborrar_signe()
        return
    if codi in (ord(" "), 10, 13):  # ESPAI o Enter: comença / fi del signe / continua
        estudi.comenca_o_para(ara)  # al resultat d'una presa, «continua»
    elif codi in (ord("r"), ord("R")) and estudi.estat == Estat.DESADA:
        estudi.repetir_ultima(ara)
    elif codi in (ord("p"), ord("P")) and not estudi.gravant:
        estudi.alternar_prova(ara)
    elif codi in (ord("g"), ord("G")) and not estudi.gravant:
        estudi.alternar_revisa(ara)
    elif codi in AMUNT:
        estudi.moure_signe(-1, ara)
    elif codi in AVALL:
        estudi.moure_signe(1, ara)
    elif codi in (ord("a"), ord("A")):
        estudi.alternar_parada_automatica(ara)
    elif codi in (ord("c"), ord("C")) and comparticio is not None and not estudi.gravant:
        comparticio.comencar(estudi, ara)
    elif codi in (ord("v"), ord("V")):
        enllac = estudi.enllac_referencia()
        if enllac:
            webbrowser.open(enllac)
        else:
            estudi.avisar("No hi ha l'enllaç: executa eines/descarregar_referencies.py", ara)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--persona", required=True, help="nom de qui grava (es registra sol la primera vegada)")
    parser.add_argument("--esquerrana", action="store_true", help="la mà dominant és l'esquerra")
    parser.add_argument("--signes", help="fitxer amb una glosa per línia (per defecte, dades/signes.json)")
    parser.add_argument("--repeticions", type=int, default=config.REPETICIONS_PER_SIGNE, help="preses de cada signe")
    parser.add_argument("--camera", type=int, default=None,
                        help="número de càmera; per defecte, la primera que doni imatge")
    parser.add_argument("--video", help="fer servir un vídeo en lloc de la càmera (per provar)")
    parser.add_argument("--carpeta", default=str(ARREL / config.CARPETA_DADES), help="carpeta de dades")
    arguments = parser.parse_args()

    magatzem = Magatzem(arguments.carpeta)
    persona = magatzem.afegir_persona(arguments.persona, "esquerra" if arguments.esquerrana else "dreta")
    glosses = llegir_glosses(arguments.signes) if arguments.signes else magatzem.signes()
    estudi = Estudi(magatzem, Album.des_de_magatzem(magatzem), persona.id, glosses,
                    arguments.repeticions, parada_en_quiet=True)
    print(f"{persona.nom}: {len(glosses)} signes. Les preses es desen a {magatzem.punts}")
    # Qui grava decideix quan s'acaba cada signe: el botó «Fi del signe» (ESPAI o Enter).
    # Amb la tecla A es pot tornar a activar la parada automàtica.
    estudi.parada_automatica = False

    camera = obrir_camera(arguments.video if arguments.video else arguments.camera)
    if camera is None:
        print(MISSATGE_SENSE_CAMERA, flush=True)
        return
    print("Càmera oberta. ESPAI/Enter: comença i «Fi del signe». Q per sortir.", flush=True)
    detector_mans, detector_cos = crear_detectors()
    rellotge, suavitzador, revisio = Rellotge(), SuavitzadorMans(), Revisio()
    enquadrador = enquadrament.Enquadrador()
    comparticio = Comparticio(arguments.carpeta, persona.nom)

    # Els clics es converteixen en la mateixa acció que la tecla corresponent
    clics, zones = [], []

    def en_clicar(event, x, y, *_):
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        for x0, y0, x1, y1, accio in reversed(zones):  # les de sobre (diàlegs) primer
            if x0 <= x <= x1 and y0 <= y <= y1:
                clics.append(accio)
                return

    cv2.namedWindow(NOM_FINESTRA, cv2.WINDOW_AUTOSIZE)
    cv2.setMouseCallback(NOM_FINESTRA, en_clicar)

    intents_sense_imatge = 0
    while not estudi.sortir:
        llegit, imatge = camera.read()
        if not llegit:
            # Pot ser un tall momentani: s'espera abans de donar-lo per perdut.
            intents_sense_imatge += 1
            if intents_sense_imatge <= INTENTS_CAMERA:
                time.sleep(ESPERA_CAMERA_S)
                continue
            print(MISSATGE_SENSE_CAMERA)
            break
        intents_sense_imatge = 0
        moment_ms = rellotge.ara()
        ara = moment_ms / 1000
        fotograma = analitzar_fotograma(imatge, moment_ms, detector_mans, detector_cos)
        text_instruccio = instruccio(enquadrador, fotograma)
        estudi.actualitzar(fotograma, enquadrador.pot_gravar, ara)
        comparticio.comprovar(estudi, ara)

        mans = suavitzador.actualitzar([[(p.x, p.y) for p in ma] for ma in fotograma.mans.hand_landmarks])
        revisades = revisio.actualitzar(estudi) if estudi.mode == Mode.REVISA else ([], [], [])
        pantalla, zones[:] = dibuix.finestra(fotograma, estudi, ara, persona.nom, mans, text_instruccio,
                                             avis(fotograma), *revisades)
        cv2.imshow(NOM_FINESTRA, pantalla)

        accions = [("tecla", cv2.waitKeyEx(1))] + clics
        clics.clear()
        for tipus, valor in accions:
            if tipus == "tecla" and valor != -1:
                tecla(estudi, valor if valor > 255 else valor & 0xFF, ara, comparticio)
            elif tipus == "signe":
                estudi.triar_signe(valor, ara)
            elif tipus == "presa" and estudi.confirmacio is None:
                estudi.seleccionada = valor

    revisio.tancar()
    camera.release()
    cv2.destroyAllWindows()
    print(estudi.que_falta() or "Tots els signes estan gravats. Recorda compartir-los (tecla C o eines/sincronitza.py).")


if __name__ == "__main__":
    main()
