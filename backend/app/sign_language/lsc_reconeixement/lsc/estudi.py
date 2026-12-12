"""La lògica de l'estudi (eines/estudi.py), sense finestra, perquè es pugui provar.

Gravació a mà, una repetició cada vegada:

    A punt ──(Comença)──► 5·4·3·2·1 ──► [Col·loca't] ──► Gravant ──(Para)──► Desada / Descartada ──┐
       ▲                                                                                         │
       └─────────────────────────────────────────────────────────────────────────────────────────┘

  - Comença sempre funciona. El compte enrere (COMPTE_ENRERE_S) dona temps per anar al lloc.
  - En acabar el compte, si la persona encara no està bé (no se la veu, n'hi ha dues o
    és massa a prop o massa lluny), s'espera fent «Col·loca't» i comença sola quan ho està.
    Si passen ESPERA_MAXIMA_COL_LOCAR_S, es deixa estar.
  - Para: el botó o, amb la parada automàtica (tecla A), quan les mans tornen a repòs
    TEMPS_REPOS_PARADA_S. Si es passa de DURADA_MAXIMA_PRESA_S, s'atura sola.
  - Es treuen els trossos en repòs del principi i del final i es valida (preses.py).
  - Desada: es mostra el resultat (la presa sobre la referència i la nota de forma,
    ubicació i moviment; vegeu referencia.py). Si és molt diferent de les altres, es
    pregunta si es vol repetir (R) o continuar (ESPAI).
  - Quan un signe té totes les repeticions surt «Fet! Següent: X»; quan ja estan tots,
    la pantalla final «Tot gravat!».

Tres modes: gravar, prova (el mateix Comença/Para, però reconeix en lloc de desar) i
revisa (les preses del signe actual, per esborrar-les o tornar-les a gravar).

El temps («ara», en segons) el passa qui crida: així es pot provar sense esperar.
"""
from dataclasses import dataclass
from enum import Enum

import numpy as np

from . import config
from .album import Album
from .avaluacio import s_assembla_a_un_altre
from .classificador import preparar
from .emmagatzematge import es_dubtosa, llegir_metadades, llegir_punts
from .preses import motiu_descart, qualitat, retallar_repos
from .referencia import referencia
from .segmentacio import mans_aixecades, velocitat_canells

TEMPS_TRANSICIO_S = 1.5
TEMPS_MISSATGE_S = 3.0


class Estat(Enum):
    A_PUNT = "a punt"
    COMPTE = "compte enrere"
    COL_LOCA_T = "col·loca't"        # el compte ha acabat però encara no està ben col·locat
    GRAVANT = "gravant"
    DESADA = "desada"
    DESCARTADA = "descartada"


@dataclass
class Resultat:
    """El que es mostra després de desar una presa."""
    glosa: str
    presa: object           # la Presa desada (per poder-la esborrar si es repeteix)
    punts: np.ndarray       # la presa, preparada (per dibuixar-la)
    referencia: object      # els punts de la referència, preparats, o None si és la primera
    nota: object            # Nota (referencia.py) o None si encara no hi ha prou preses
    dubte: str = None       # motiu si s'ha desat com a dubtosa (p. ex. «Massa llarga»)

    @property
    def molt_diferent(self):
        return self.nota is not None and self.nota.molt_diferent

    @property
    def cal_preguntar(self):
        """El resultat espera R (repeteix) o ESPAI (continua) en lloc de passar sol."""
        return self.molt_diferent or self.dubte is not None


class Mode(Enum):
    GRAVAR = "gravar"
    PROVA = "prova"
    REVISA = "revisa"


class Estudi:

    def __init__(self, magatzem, album, persona, glosses, repeticions=config.REPETICIONS_PER_SIGNE,
                 fps=config.FPS_CAMERA, parada_en_quiet=config.PARADA_EN_QUIET):
        """persona: identificador (p. ex. «jon»). glosses: la llista de signes a gravar.

        parada_en_quiet: si les mans es queden quietes amb el signe fet, la presa s'atura
        sola. L'eina de gravació ho activa; els tests i el vídeo, no.
        """
        self.magatzem = magatzem
        self.album = album
        self.persona = persona
        self.glosses = list(glosses)
        self.repeticions = repeticions
        self.fps = fps
        self.mode = Mode.GRAVAR
        self.estat = Estat.A_PUNT
        self.des_de = 0.0             # moment en què s'ha entrat a l'estat actual
        self.parada_automatica = config.PARADA_AUTOMATICA
        self.gravacio = []            # Fotograma(s) de la presa que s'està gravant
        self.ha_signat = False        # en aquesta presa, les mans ja s'han aixecat?
        self.repos_des_de = None      # des de quan les mans són en repòs (parada automàtica)
        self.parada_en_quiet = parada_en_quiet  # aturar també quan les mans es queden quietes
        self.quiet_des_de = None      # des de quan les mans estan quietes amb el signe fet
        self.s_ha_mogut = False       # en aquesta presa, les mans ja s'han mogut (s'ha signat)
        self.anterior = None          # fila del fotograma anterior, per mesurar la velocitat
        self.motiu = ""               # per què s'ha descartat l'última
        self.missatge = ("", 0.0)     # (text, fins quan)
        self.transicio_fins = None    # mentre surt «Fet! Següent: X»
        self.resultat_prova = []      # [(glosa, confiança), ...]; «?» primer si no es reconeix
        self.nota_prova = None        # (glosa, Nota) del signe reconegut a Prova-ho
        self.resultat = None          # Resultat de l'última presa desada
        self._signe_acabat = False    # en acabar de mostrar el resultat, cal passar al signe següent
        self._referencies = {}        # memòria cau: (glosa, persona o None) -> Referencia
        self.seleccionada = 0         # mode revisa: quina presa està triada
        self.confirmacio = None       # pregunta pendent: (tipus, què); vegeu text_confirmacio
        self.sortir = False           # s'ha confirmat que es vol sortir
        self._resum = None            # memòria cau de resum()
        self.recompte = magatzem.recompte(persona)
        self.index = self._pendent_des_de(0)
        if self.glosa and self.fetes() > 0:
            self.avisar(f"Continues: {self.glosa}, {self.fetes()} de {repeticions}", 0.0)

    # --- Estat ---

    @property
    def glosa(self):
        """El signe que toca, o None si ja estan tots fets."""
        return self.glosses[self.index] if self.index is not None else None

    def fetes(self, glosa=None):
        return self.recompte.get(glosa or self.glosa, 0)

    @property
    def acabat(self):
        """Tots els signes tenen totes les repeticions: es mostra la pantalla final."""
        return self.mode == Mode.GRAVAR and self.glosa is None

    @property
    def en_transicio(self):
        return self.transicio_fins is not None

    @property
    def gravant(self):
        """Hi ha una presa en marxa (compte enrere, esperant o gravant)."""
        return self.estat in (Estat.COMPTE, Estat.COL_LOCA_T, Estat.GRAVANT)

    @property
    def pot_comencar(self):
        """Si el botó Comença/Para (o Continua, al resultat) fa alguna cosa ara mateix."""
        if self.mode == Mode.REVISA or self.en_transicio or self.acabat:
            return False
        return self.estat in (Estat.A_PUNT, Estat.DESADA) or self.gravant

    @property
    def esperant_resposta(self):
        """El resultat pregunta «La vols repetir?» i s'espera R o ESPAI."""
        return self.estat == Estat.DESADA and self.resultat is not None and self.resultat.cal_preguntar

    def text_missatge(self, ara):
        text, fins = self.missatge
        return text if ara < fins else None

    def indicador(self, ara):
        """(paraula gran, color) per a la pastilla de sota la càmera i la vora."""
        if self.acabat:
            return "Tot gravat!", "verd"
        if self.estat == Estat.COMPTE:
            return str(max(1, int(config.COMPTE_ENRERE_S - (ara - self.des_de)) + 1)), "groc"
        if self.estat == Estat.COL_LOCA_T:
            return "Col·loca't", "groc"
        if self.estat == Estat.GRAVANT:
            return f"Gravant  {ara - self.des_de:.1f} s".replace(".", ","), "vermell"
        if self.estat == Estat.DESADA:
            return "Desada", "verd"
        if self.estat == Estat.DESCARTADA:
            return f"Descartada: {self.motiu.lower()}", "vermell"
        return "Prem Comença", "gris"

    # --- Cada fotograma ---

    def actualitzar(self, fotograma, pot_gravar, ara):
        """pot_gravar: False si la persona no està prou ben col·locada (Enquadrador.pot_gravar)."""
        if self.mode == Mode.REVISA:
            return
        if self.en_transicio:
            if ara < self.transicio_fins:
                return
            self.transicio_fins = None

        if self.estat == Estat.COMPTE and ara - self.des_de >= config.COMPTE_ENRERE_S:
            if pot_gravar:
                self._comencar_a_gravar(ara)
            else:
                self._canviar(Estat.COL_LOCA_T, ara)
        elif self.estat == Estat.COL_LOCA_T:
            if pot_gravar:
                self._comencar_a_gravar(ara)
            elif ara - self.des_de > config.ESPERA_MAXIMA_COL_LOCAR_S:
                self._canviar(Estat.A_PUNT, ara)
                self.avisar("No t'has pogut col·locar: torna-ho a provar", ara)
        elif self.estat == Estat.GRAVANT:
            self._gravar(fotograma, ara)
        elif self.estat == Estat.DESADA:
            if not self.esperant_resposta and ara - self.des_de >= config.TEMPS_RESULTAT_S:
                self.continuar(ara)
        elif self.estat == Estat.DESCARTADA and ara - self.des_de >= config.TEMPS_DESCARTADA_S:
            self._canviar(Estat.A_PUNT, ara)

    def _comencar_a_gravar(self, ara):
        self._canviar(Estat.GRAVANT, ara)
        self.gravacio, self.ha_signat, self.repos_des_de = [], False, None
        self.quiet_des_de, self.anterior, self.s_ha_mogut = None, None, False

    def _gravar(self, fotograma, ara):
        self.gravacio.append(fotograma)
        if ara - self.des_de > config.DURADA_MAXIMA_PRESA_S:
            self._acabar(ara, tallada=True)  # massa llarga: es talla aquí i es desa com a dubtosa
            return

        fila = fotograma.fila
        velocitat = (velocitat_canells(self.anterior, fila, self.fps)
                     if fotograma.hi_ha_mans else None)
        self.anterior = fila if fotograma.hi_ha_mans else None

        if mans_aixecades(fila, fotograma.hi_ha_mans):
            self.ha_signat, self.repos_des_de = True, None
            # Signes continus (HOLA, MERCAT): amb les mans amunt però quietes, el signe s'ha
            # acabat. Només compta si abans s'han mogut: si encara no s'ha signat res,
            # deixar les mans quietes no ha d'acabar la presa (no volem preses buides).
            es_mou = velocitat is not None and velocitat >= config.VELOCITAT_MINIMA
            if es_mou:
                self.s_ha_mogut = True
                self.quiet_des_de = None
            elif self.parada_en_quiet and self.s_ha_mogut:
                if self.quiet_des_de is None:
                    self.quiet_des_de = ara
            else:
                self.quiet_des_de = None
        else:
            self.quiet_des_de = None
            if self.repos_des_de is None:
                self.repos_des_de = ara

        # Parada automàtica: o les mans baixen (repòs) o es queden quietes amb el signe fet
        if self.parada_automatica and self.ha_signat:
            if (self.repos_des_de is not None
                    and ara - self.repos_des_de >= config.TEMPS_REPOS_PARADA_S):
                self._acabar(ara)
                return
            if (self.quiet_des_de is not None
                    and ara - self.quiet_des_de >= config.TEMPS_QUIET_FINAL_S):
                self._acabar(ara)

    # --- Comença / Para ---

    def comenca_o_para(self, ara):
        """ESPAI o el botó vermell: comença (amb compte enrere), cancel·la l'espera o para."""
        if not self.pot_comencar:
            return
        if self.estat == Estat.DESADA:
            self.continuar(ara)  # al resultat, ESPAI vol dir «continua»
        elif self.estat == Estat.A_PUNT:
            self._canviar(Estat.COMPTE, ara)
        elif self.estat in (Estat.COMPTE, Estat.COL_LOCA_T):
            self._canviar(Estat.A_PUNT, ara)  # cancel·lat abans de començar a gravar
        elif self.estat == Estat.GRAVANT:
            self._acabar(ara)

    def alternar_parada_automatica(self, ara):
        """A: la presa s'atura sola en baixar les mans / només amb Para."""
        self.parada_automatica = not self.parada_automatica
        self.avisar("Parada automàtica: " + ("sí (baixa les mans per parar)" if self.parada_automatica
                                              else "no (prem Para)"), ara)

    def _acabar(self, ara, tallada=False):
        """Retalla, valida i desa (o reconeix) la presa. tallada: s'ha arribat a la durada màxima."""
        fotogrames = retallar_repos(self.gravacio)
        # Només és dubtosa si en tallar-la encara s'estava signant (les mans no havien baixat)
        dubte = "Massa llarga" if tallada and fotogrames and fotogrames[-1] is self.gravacio[-1] else None
        self.gravacio = []
        motiu = motiu_descart(fotogrames, self.fps)
        if motiu:
            self.motiu = motiu
            self._canviar(Estat.DESCARTADA, ara)
            return
        if self.mode == Mode.PROVA:
            self._reconeixer(fotogrames)
            self._canviar(Estat.A_PUNT, ara)
        else:
            self._desar(fotogrames, ara, dubte)

    def _reconeixer(self, fotogrames):
        self.nota_prova = None
        if len(self.album) == 0:
            self.resultat_prova = []
            return
        files = [f.fila for f in fotogrames]
        classificador = self.album.classificador(config.VARIACIONS_EN_DIRECTE)
        top, distancia = classificador.classificar(files)
        # «No ho sé»: primer un «?» i després els més semblants
        self.resultat_prova = [("?", 0.0)] + top if classificador.no_reconegut(distancia) else top
        # Desglossament respecte a la referència del signe més semblant (de totes les persones)
        if top:
            ref = self.referencia_de(top[0][0], persona=None)
            nota = ref.nota(files) if ref else None
            self.nota_prova = (top[0][0], nota) if nota else None

    def _desar(self, fotogrames, ara, dubte=None):
        """Desa la presa. Si és dubtosa (dubte = motiu), es marca a les metadades i no compta:
        ni per al recompte ni per a l'àlbum (no s'aprèn d'un signe tallat)."""
        glosa = self.glosa
        files = [f.fila for f in fotogrames]
        # Abans d'afegir-la a l'àlbum: s'assembla més a un altre signe?
        semblant = (s_assembla_a_un_altre(self.album.classificador(config.VARIACIONS_EN_DIRECTE), files, glosa)
                    if len(self.album) else None)
        # Es compara amb la referència d'abans de desar-la (sense ella mateixa)
        ref = self.referencia_de(glosa)
        imatges = [f.imatge for f in fotogrames if getattr(f, "imatge", None) is not None]
        visibles = sum(f.hi_ha_mans for f in fotogrames) / len(fotogrames)
        presa = self.magatzem.desar_presa(glosa, self.persona, files, imatges, self.fps,
                                          durada=round(len(fotogrames) / self.fps, 2),
                                          mans_visibles=round(visibles, 2),
                                          qualitat="dubtosa" if dubte else "bona",
                                          dubtosa=dubte is not None, motiu=dubte)
        self.resultat = Resultat(glosa, presa, preparar(files), ref.punts if ref else None,
                                 ref.nota(files) if ref else None, dubte)
        if not dubte:
            self.album.afegir(files, glosa, self.persona)
            self.recompte[glosa] = self.fetes(glosa) + 1
        self._oblidar(glosa)
        self._canviar(Estat.DESADA, ara)
        if semblant:
            self.avisar(f"S'assembla més a {semblant}: revisa-la si cal", ara)
        self._signe_acabat = self.fetes(glosa) >= self.repeticions

    def continuar(self, ara):
        """ESPAI al resultat (o quan passa el temps): es torna a A punt o al signe següent."""
        if self.estat != Estat.DESADA:
            return
        self._canviar(Estat.A_PUNT, ara)
        if self._signe_acabat:
            self._signe_acabat = False
            self.index = self._pendent_des_de(self.index + 1)
            if self.glosa is not None:
                self.transicio_fins = ara + TEMPS_TRANSICIO_S

    def repetir_ultima(self, ara):
        """R al resultat: s'esborra la presa que s'acaba de desar i es torna a gravar."""
        if self.estat != Estat.DESADA or self.resultat is None:
            return
        self.magatzem.esborrar_presa(self.resultat.presa)
        self._refer_des_del_disc(self.resultat.glosa)
        self._signe_acabat = False
        self.resultat = None
        self._canviar(Estat.A_PUNT, ara)
        self.avisar("Esborrada: prem Comença per tornar-la a gravar", ara)

    # --- Referència ---

    def referencia_de(self, glosa=None, persona="aquesta"):
        """La Referencia d'un signe (vegeu referencia.py), o None si no té cap presa.

        persona: per defecte, la de qui grava; None = de totes les persones.
        """
        glosa = glosa or self.glosa
        persona = self.persona if persona == "aquesta" else persona
        if glosa is None:
            return None
        clau = (glosa, persona)
        if clau not in self._referencies:
            preses = [p for p in self.magatzem.preses(glosa, persona) if not es_dubtosa(p.ruta)]
            self._referencies[clau] = referencia([llegir_punts(p.ruta) for p in preses])
        return self._referencies[clau]

    def _oblidar(self, glosa):
        """Les preses d'aquest signe han canviat: cal tornar a calcular el resum i la referència."""
        self._resum = None
        self._referencies = {k: v for k, v in self._referencies.items() if k[0] != glosa}

    def _refer_des_del_disc(self, glosa):
        """Després d'esborrar: es refà l'àlbum i el recompte a partir del que queda al disc."""
        self.album = Album.des_de_carpeta(self.magatzem.punts, self.album.esquerrans)
        self.recompte = self.magatzem.recompte(self.persona)
        self._oblidar(glosa)

    # --- Triar signe i modes ---

    def triar_signe(self, glosa, ara=0.0):
        """Clic a la llista (o fletxes amunt i avall): passa a aquest signe."""
        if glosa in self.glosses and not self.gravant:
            self.index = self.glosses.index(glosa)
            self.transicio_fins = None
            self.seleccionada = 0
            if self.confirmacio and self.confirmacio[0] != "sortir":
                self.confirmacio = None

    def moure_signe(self, pas, ara=0.0):
        if self.glosses and not self.gravant:
            actual = self.index if self.index is not None else -pas
            self.triar_signe(self.glosses[(actual + pas) % len(self.glosses)], ara)

    def alternar_prova(self, ara):
        """P: Prova-ho (reconèixer) / tornar a gravar."""
        self.mode = Mode.GRAVAR if self.mode == Mode.PROVA else Mode.PROVA
        self.resultat_prova, self.nota_prova = [], None
        if self.mode == Mode.PROVA and self.index is None and self.glosses:
            self.index = 0  # a Prova-ho no cal cap signe, però així en sortir no es perd la llista
        self._aturar(ara)

    def alternar_revisa(self, ara):
        """G: veure les preses del signe actual / tornar a gravar (ESC també hi torna)."""
        if self.mode == Mode.REVISA:
            self.mode = Mode.GRAVAR
            if self._pendent_des_de(0) is None:
                self.index = None  # tot fet: es torna a la pantalla final
        else:
            self.mode = Mode.REVISA
            if self.index is None and self.glosses:
                self.index = 0  # des de la pantalla final: es comença pel primer signe
        self.seleccionada, self.confirmacio = 0, None
        self._aturar(ara)

    def enllac_referencia(self):
        """V: l'enllaç al vídeo del vocabulari del signe actual, o None."""
        return self.magatzem.enllac_referencia(self.glosa) if self.glosa else None

    # --- Revisa ---

    def preses_revisa(self):
        """Les preses d'aquesta persona per al signe actual (les del mode Revisa)."""
        return self.magatzem.preses(self.glosa, self.persona) if self.glosa else []

    def presa_triada(self):
        preses = self.preses_revisa()
        return preses[min(self.seleccionada, len(preses) - 1)] if preses else None

    def moure_seleccio(self, pas):
        preses = self.preses_revisa()
        if preses and self.confirmacio is None:
            self.seleccionada = (self.seleccionada + pas) % len(preses)

    def demanar_esborrar_presa(self):
        """X / «Esborra aquesta»."""
        if self.presa_triada():
            self.confirmacio = ("presa", self.presa_triada())

    def demanar_repetir_presa(self):
        """R / «Torna a gravar aquesta»: s'esborra i es torna a gravar amb el mateix número."""
        if self.presa_triada():
            self.confirmacio = ("repetir", self.presa_triada())

    def demanar_esborrar_signe(self):
        """B / «Esborra totes»."""
        if self.preses_revisa():
            self.confirmacio = ("signe", self.glosa)

    def demanar_sortir(self):
        """Q / «Surt»: si hi ha una presa en marxa es pregunta; si no, se surt directament."""
        if self.gravant:
            self.confirmacio = ("sortir", None)
        else:
            self.sortir = True

    def text_confirmacio(self):
        if self.confirmacio is None:
            return None
        tipus, que = self.confirmacio
        if tipus == "presa":
            return f"Esborrar la presa {numero_presa(que)}?"
        if tipus == "repetir":
            return f"Esborrar la presa {numero_presa(que)} i tornar-la a gravar?"
        if tipus == "signe":
            return f"Esborrar les {len(self.preses_revisa())} preses de {que}?"
        return "Sortir? Es perdrà la presa en curs"

    def confirmar(self, si, ara=0.0):
        """S (sí) / N (no) a la pregunta pendent."""
        if self.confirmacio is None:
            return
        tipus, que = self.confirmacio
        self.confirmacio = None
        if not si:
            return
        if tipus == "sortir":
            self.sortir = True
            return
        esborrades = self.preses_revisa() if tipus == "signe" else [que]
        for presa in esborrades:
            self.magatzem.esborrar_presa(presa)
        self._refer_des_del_disc(self.glosa)
        self.seleccionada = max(0, min(self.seleccionada, len(self.preses_revisa()) - 1))
        if tipus == "repetir":
            self.alternar_revisa(ara)  # torna a gravar, al mateix signe
            self.avisar("Prem Comença per tornar a gravar-la", ara)
        else:
            n = len(esborrades)
            self.avisar(f"{n} {'presa esborrada' if n == 1 else 'preses esborrades'}", ara)

    # --- Resum (pantalla final i en sortir) ---

    def resum(self):
        """[(glosa, preses fetes, preses dubtoses), ...] per a cada signe."""
        if self._resum is None:
            self._resum = []
            for glosa in self.glosses:
                preses = self.magatzem.preses(glosa, self.persona)
                dubtoses = sum(dubte_presa(p) is not None for p in preses)
                self._resum.append((glosa, self.fetes(glosa), dubtoses))
        return self._resum

    def que_falta(self):
        """Text curt amb els signes incomplets, o None si no en falta cap."""
        falten = [f"{g} {self.fetes(g)}/{self.repeticions}" for g in self.glosses if self.fetes(g) < self.repeticions]
        return ("Falten: " + ", ".join(falten)) if falten else None

    # --- Auxiliars ---

    def avisar(self, text, ara):
        """Missatge breu durant uns segons."""
        self.missatge = (text, ara + TEMPS_MISSATGE_S)

    def _aturar(self, ara):
        self.continuar(ara)  # si s'estava mostrant un resultat, es dona per vist
        self.gravacio = []
        self.transicio_fins = None
        self._canviar(Estat.A_PUNT, ara)

    def _canviar(self, estat, ara):
        self.estat, self.des_de = estat, ara

    def _pendent_des_de(self, inici):
        """El primer signe sense totes les repeticions, començant per `inici` i donant la volta."""
        n = len(self.glosses)
        for pas in range(n):
            i = (inici + pas) % n
            if self.fetes(self.glosses[i]) < self.repeticions:
                return i
        return None


def dubte_presa(presa):
    """Per què una presa desada és dubtosa, o None: primer el motiu desat a les metadades
    (p. ex. «Massa llarga»), si no, el control de qualitat dels punts (preses.qualitat)."""
    metadades = llegir_metadades(presa.ruta)
    if metadades.get("dubtosa"):
        return metadades.get("motiu") or "Dubtosa"
    return qualitat(llegir_punts(presa.ruta))


def numero_presa(presa):
    """«jon_07» -> 8 (el número que es mostra a la persona, començant per 1)."""
    try:
        return int(presa.nom.rsplit("_", 1)[1]) + 1
    except (IndexError, ValueError):
        return presa.nom
