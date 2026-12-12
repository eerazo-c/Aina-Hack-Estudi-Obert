"""Tots els paràmetres ajustables en un sol lloc.

Si existeix dades/config_ajustada.json (el desa eines/ajustar.py), els
pesos i la banda del DTW que hi hagi substitueixen els d'aquí.
"""
import json
from pathlib import Path

# --- Models de MediaPipe (es descarreguen sols la primera vegada) ---
URL_MODEL_MANS = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)
URL_MODEL_COS = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"
)
CONFIANCA_MINIMA_MANS = 0.4  # per sota d'això MediaPipe no dona la mà per trobada
MAXIM_PERSONES = 2           # el detector del cos en busca 2 per avisar si n'hi ha més d'una

# --- Punts que guardem de cada fotograma ---
PUNTS_PER_MA = 21  # els 21 punts de la mà de MediaPipe
# Punts del cos (numeració de MediaPipe Pose): nas, espatlles, colzes, canells i maluc.
# Serveixen per saber on és la mà respecte al cos (davant la cara, al pit...).
PUNTS_COS = [0, 11, 12, 13, 14, 15, 16, 23]
COORDENADES = 3  # x, y, z

MIDA_MA = PUNTS_PER_MA * COORDENADES        # 63 valors per mà
INICI_MA_DRETA = 0
INICI_MA_ESQUERRA = MIDA_MA                 # 63
INICI_COS = 2 * MIDA_MA                     # 126
MIDA_FOTOGRAMA = INICI_COS + len(PUNTS_COS) * COORDENADES  # 150 valors per fotograma

# --- Segmentació (tallar un vídeo llarg en signes) ---
PAUSA_ENTRE_SIGNES_S = 0.4   # mans abaixades durant aquest temps = s'ha acabat un signe
DURADA_MINIMA_SIGNE_S = 0.3  # trams més curts es descarten (moviments involuntaris)
ALTURA_REPOS = 1.6           # canell més avall que 1,6 amplades d'espatlla = mans en repòs
VELOCITAT_MINIMA = 0.5       # amplades d'espatlla per segon: més lent = mans quietes
TEMPS_QUIET_FINAL_S = 1.5    # mans aixecades però quietes durant aquest temps = s'ha acabat el signe

# --- Classificador ---
LLARGADA_SIGNE = 32    # tots els signes es redimensionen a 32 fotogrames per comparar-los
BANDA_DTW = 6          # quant es pot "estirar" el temps en comparar dos signes
LLINDAR_REVISAR = 0.5  # confiança per sota d'això -> es demana a la persona que ho confirmi
# «No ho sé»: si el signe més semblant és més lluny que el llindar, la glosa és «?».
# Llindar = percentil de les distàncies entre preses del mateix signe de persones diferents x marge.
PERCENTIL_NO_HO_SE = 95
MARGE_NO_HO_SE = 1.5
MOSTRES_LLINDAR = 200  # preses que es fan servir per calcular-lo (més = més lent)

# Pes de cada grup de característiques en la comparació (vegeu caracteristiques.py).
# Amb NORMALITZAR_GRUPS cada grup es divideix per la seva dispersió a l'àlbum, de manera
# que amb pes 1 tots tres compten igual. Per trobar els millors: eines/ajustar.py.
NORMALITZAR_GRUPS = True
PES_FORMA = 1.0      # com està la mà (dits oberts, tancats...)
PES_UBICACIO = 1.0   # on és la mà respecte a la cara i les espatlles
PES_MOVIMENT = 1.0   # cap on es mou la mà

# Abans del DTW (lent) es fa un primer filtre ràpid amb distància directa
# i només es comparen amb DTW els N exemples més semblants.
CANDIDATS_PREFILTRE = 100

# --- Variacions automàtiques (multipliquen l'àlbum sense gravar més) ---
VARIACIO_ESCALA = 0.10       # ±10 % de mida (persones més grans o més petites)
VARIACIO_DESPLACAMENT = 0.10 # ±0,1 amplades d'espatlla (signar una mica més amunt, avall...)
VARIACIO_ROTACIO_GRAUS = 8   # ±8° (persona o càmera una mica inclinada)
VARIACIO_RITME = 0.15        # fins a un 15 % més ràpid o lent en una part del signe
VARIACIO_MIRALL = False      # True: totes les preses s'emmirallen (no només les de persones esquerranes)

# --- Estudi (eines/estudi.py: comprovar, gravar i provar en una sola finestra) ---
CARPETA_DADES = "dades"         # aquí van dades/videos i dades/punts
FPS_CAMERA = 30                 # fotogrames per segon de la càmera (i dels vídeos desats)
DURADA_MINIMA_PRESA_S = 0.5     # preses més curtes (ja sense els trossos sense mans) es descarten
DURADA_MAXIMA_PRESA_S = 10.0    # si es passa d'aquí, la gravació es talla i es desa com a dubtosa
MINIM_MANS_VISIBLES = 0.6       # part mínima de la presa amb les mans visibles
# El nas ha de quedar entre 0,6 i 1,8 amplades d'espatlla per sobre de les espatlles. Si no, és que
# les espatlles no es veuen bé (càmera massa a prop) i els punts queden mal escalats.
RANG_NAS_ESPATLLES = (0.6, 1.8)
MAXIM_ESPATLLES_ESTRANYES = 0.3  # part màxima de la presa amb les espatlles estranyes
VARIACIONS_EN_DIRECTE = 2       # còpies variades de cada presa a l'àlbum de Prova-ho

# --- Presa de referència i nota (vegeu referencia.py) ---
MINIM_PRESES_NOTA = 3           # amb menys preses del signe no es posa nota (només es compara el dibuix)
MAXIM_PRESES_REFERENCIA = 20    # per buscar la referència n'hi ha prou amb 20 preses (el DTW és lent)
PERCENTIL_MOLT_BE = 50          # com la meitat més semblant de les preses = «Molt bé»
PERCENTIL_BE = 90               # fins al percentil 90 (per MARGE_BE) = «Bé»; més enllà, «Diferent»
MARGE_BE = 1.2
MARGE_MOLT_DIFERENT = 1.5       # en global, més enllà del percentil 90 per això: «La vols repetir?»
TEMPS_RESULTAT_S = 1.5          # quanta estona es mostra el resultat d'una presa (ESPAI per continuar abans)

# --- Mans a la pantalla (només el dibuix; vegeu suavitzat.py) ---
SUAVITZAT_MANS = 0.5            # 0 = sense suavitzar, 0,9 = molt suau (però va més endarrere)
MAXIM_FOTOGRAMES_PERDUDA = 5    # quants fotogrames es manté una mà que MediaPipe ha perdut

# --- Avisos a la pantalla ---
LLINDAR_POCA_LLUM = 60          # brillantor mitjana (0-255) per sota de la qual s'avisa de poca llum

# --- Estudi de gravació (eines/estudi.py) ---
FITXER_SIGNES_INICIALS = "signes_prova.txt"  # llista amb què comença dades/signes.json
REPETICIONS_PER_SIGNE = 15
COMPTE_ENRERE_S = 3           # segons de compte enrere després de Comença (temps per col·locar-se)
ESPERA_MAXIMA_COL_LOCAR_S = 15  # si després del compte no s'està ben col·locat en aquest temps, es deixa estar
PARADA_AUTOMATICA = True      # la presa s'atura sola quan les mans tornen a repòs (tecla A per canviar-ho)
TEMPS_REPOS_PARADA_S = 1.0    # quanta estona les mans han d'estar en repòs per aturar-la
# Signes continus (HOLA, MERCAT…): si les mans es queden quietes amb el signe fet,
# la presa també s'atura. L'eina de gravació l'activa; el vídeo ja ho fa a segmentacio.py.
PARADA_EN_QUIET = False
TEMPS_DESCARTADA_S = 2.0      # quanta estona es mostra «Descartada: motiu»
URL_VOCABULARI_LSC = "https://llengua.gencat.cat/ca/llengua_signes_catalana/recursos-i-activitats/vocabulari/"

# --- Enquadrament (on s'ha de col·locar qui grava) ---
# Amplada de les espatlles com a part de l'amplada de la imatge: diu si la persona és
# massa a prop o massa lluny. Mesurat amb les preses de prova: les bones van de 0,15 a 0,27.
AMPLADA_ESPATLLES_MIN = 0.10
AMPLADA_ESPATLLES_MAX = 0.28
# Un cop ben col·locat, els límits s'eixamplen aquesta part (15 %): així no parpelleja
# entre «Apropa't» i «Allunya't» quan es mou una mica.
HISTERESI_ENQUADRAMENT = 0.15
TOLERANCIA_CENTRE = 0.12      # quant es pot desviar el centre de les espatlles del mig de la imatge
# Espai de signar: des d'una mica per sobre del cap fins a sota del pit (en amplades d'espatlla)
ESPAI_SOBRE_NAS = 0.5
ESPAI_SOTA_ESPATLLES = 1.0

# --- Ajust automàtic (botó «Ajusta» de l'app: prova totes les combinacions) ---
VALORS_AJUST = {
    "PES_FORMA": [0.5, 1.0, 2.0],
    "PES_UBICACIO": [0.5, 1.0, 2.0],
    "PES_MOVIMENT": [0.5, 1.0, 2.0],
}
PARAMETRES_AJUSTABLES = ("PES_FORMA", "PES_UBICACIO", "PES_MOVIMENT", "BANDA_DTW")
FITXER_AJUST = "config_ajustada.json"


def _aplicar_ajust():
    """Carrega dades/config_ajustada.json, si existeix (només els paràmetres ajustables)."""
    ruta = Path(__file__).resolve().parent.parent / CARPETA_DADES / FITXER_AJUST
    if ruta.exists():
        for nom, valor in json.loads(ruta.read_text(encoding="utf-8")).items():
            if nom in PARAMETRES_AJUSTABLES:
                globals()[nom] = valor


_aplicar_ajust()
