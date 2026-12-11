"""On es guarda tot el que es grava: persones, llista de signes i preses.

Estructura dins de la carpeta de dades (per defecte dades/):

    persones/<id>.json             qui ha gravat (nom, mà dominant...), un fitxer per persona
    signes.json                    la llista de signes que es graven
    punts/<GLOSA>/<persona>_<n>.npz   els punts de cada presa + les seves metadades
    videos/<GLOSA>/<persona>_<n>.mp4  el vídeo de cada presa (només en aquest ordinador)

Els .npz són petits (float16 comprimit): es poden compartir pel repositori.
Cada persona té el seu fitxer perquè, si dues persones es registren en ordinadors
diferents, en sincronitzar no hi hagi conflictes.
Els vídeos ocupen molt i es queden a l'ordinador de qui grava.
"""
import json
import re
import unicodedata
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from . import config

ARREL_PROJECTE = Path(__file__).resolve().parent.parent


# --- Noms ---

def sense_accents(text):
    """«Àlex Núñez» -> «Alex Nunez»."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def identificador(nom):
    """Nom de persona -> identificador per als fitxers: «Àlex Núñez» -> «alex_nunez»."""
    return re.sub(r"[^a-z0-9]+", "_", sense_accents(nom).lower()).strip("_")


def normalitzar_glosa(text):
    """Glosa en majúscules, sense accents ni espais: «cotxe vermell» -> «COTXE_VERMELL»."""
    return re.sub(r"[^A-Z0-9]+", "_", sense_accents(text).upper()).strip("_")


# --- Persones ---

@dataclass
class Persona:
    id: str                         # identificador dels fitxers (sense espais ni accents)
    nom: str                        # nom tal com s'escriu
    ma_dominant: str = "dreta"      # "dreta" o "esquerra"
    signant_habitual: bool = False  # si fa servir la LSC habitualment


@dataclass
class Presa:
    """Una presa desada (per llistar-les sense carregar els punts)."""
    glosa: str
    persona: str
    nom: str      # <persona>_<n>, el nom dels fitxers sense extensió
    ruta: Path    # el fitxer .npz (o .npy antic)


class Magatzem:
    """Llegeix i desa persones, signes i preses dins d'una carpeta de dades."""

    def __init__(self, carpeta=config.CARPETA_DADES):
        self.carpeta = Path(carpeta)
        self.punts = self.carpeta / "punts"
        self.videos = self.carpeta / "videos"
        self.referencia = self.carpeta / "referencia"

    # --- JSON ---

    def _llegir_json(self, nom, per_defecte):
        ruta = self.carpeta / nom
        if not ruta.exists():
            return per_defecte
        return json.loads(ruta.read_text(encoding="utf-8"))

    def _desar_json(self, nom, dades):
        ruta = self.carpeta / nom
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(dades, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # --- Persones ---

    def persones(self):
        """Totes les persones registrades, ordenades pel nom."""
        self._migrar_persones_antigues()
        carpeta = self.carpeta / "persones"
        persones = [Persona(**json.loads(ruta.read_text(encoding="utf-8"))) for ruta in carpeta.glob("*.json")]
        return sorted(persones, key=lambda p: p.nom.lower())

    def _desar_persona(self, persona):
        self._desar_json(f"persones/{persona.id}.json", asdict(persona))

    def _migrar_persones_antigues(self):
        """La primera versió ho guardava tot a persones.json: ho passem a un fitxer per persona."""
        antic = self.carpeta / "persones.json"
        if antic.exists():
            for dades in json.loads(antic.read_text(encoding="utf-8")):
                self._desar_persona(Persona(**dades))
            antic.unlink()

    def afegir_persona(self, nom, ma_dominant="dreta", signant_habitual=False):
        """Registra una persona nova (o retorna la que ja hi ha amb el mateix identificador)."""
        id_persona = identificador(nom)
        if not id_persona:
            raise ValueError("Cal escriure un nom.")
        persones = self.persones()
        for persona in persones:
            if persona.id == id_persona:
                return persona
        nova = Persona(id_persona, nom.strip(), ma_dominant, signant_habitual)
        self._desar_persona(nova)
        return nova

    # --- Signes ---

    def signes(self):
        """La llista de signes. La primera vegada es crea a partir de FITXER_SIGNES_INICIALS."""
        signes = self._llegir_json("signes.json", None)
        if signes is None:
            inicials = ARREL_PROJECTE / config.FITXER_SIGNES_INICIALS
            signes = [normalitzar_glosa(l) for l in inicials.read_text(encoding="utf-8").splitlines()
                      if l.strip()] if inicials.exists() else []
            self._desar_json("signes.json", signes)
        return signes

    def afegir_signe(self, text):
        """Afegeix una glosa a la llista. Retorna la glosa normalitzada."""
        glosa = normalitzar_glosa(text)
        if not glosa:
            raise ValueError("Cal escriure una glosa.")
        signes = self.signes()
        if glosa not in signes:
            self._desar_json("signes.json", signes + [glosa])
        return glosa

    # --- Preses ---

    def preses(self, glosa=None, persona=None):
        """Llista de Presa, ordenada, filtrada per glosa i/o persona."""
        patro_glosa = glosa or "*"
        patro_persona = f"{persona}_*" if persona else "*"
        rutes = sorted(self.punts.glob(f"{patro_glosa}/{patro_persona}.np[yz]"), key=_ordre)
        return [Presa(r.parent.name, r.stem.rsplit("_", 1)[0], r.stem, r) for r in rutes]

    def recompte(self, persona):
        """Quantes preses bones té cada signe d'aquesta persona: {glosa: n}.
        Les marcades com a dubtoses (p. ex. tallades per massa llargues) no compten."""
        recompte = {}
        for presa in self.preses(persona=persona):
            if not es_dubtosa(presa.ruta):
                recompte[presa.glosa] = recompte.get(presa.glosa, 0) + 1
        return recompte

    def _nom_lliure(self, glosa, persona):
        """Primer <persona>_<n> que no fa servir cap fitxer (punts o vídeo)."""
        numero = 0
        while any((carpeta / glosa / f"{persona}_{numero:02d}{ext}").exists()
                  for carpeta, ext in ((self.punts, ".npz"), (self.punts, ".npy"), (self.videos, ".mp4"))):
            numero += 1
        return f"{persona}_{numero:02d}"

    def desar_presa(self, glosa, persona, files, imatges=None, fps=config.FPS_CAMERA, **metadades):
        """Desa els punts (i, si n'hi ha, el vídeo) d'una presa. Retorna la Presa desada.

        files:      matriu (fotogrames, 150) amb els punts.
        imatges:    fotogrames BGR per al vídeo (opcional).
        metadades:  el que es vulgui guardar amb la presa (durada, qualitat...).
        """
        nom = self._nom_lliure(glosa, persona)
        (self.punts / glosa).mkdir(parents=True, exist_ok=True)
        metadades = {"persona": persona, "signe": glosa,
                     "data": datetime.now().isoformat(timespec="seconds"), **metadades}
        ruta = self.punts / glosa / f"{nom}.npz"
        np.savez_compressed(ruta, punts=np.asarray(files, np.float16),
                            metadades=json.dumps(metadades, ensure_ascii=False))
        if imatges:
            (self.videos / glosa).mkdir(parents=True, exist_ok=True)
            desar_video(self.videos / glosa / f"{nom}.mp4", imatges, fps)
        return Presa(glosa, persona, nom, ruta)

    def esborrar_presa(self, presa):
        """Esborra els punts i el vídeo d'una presa."""
        presa.ruta.unlink(missing_ok=True)
        (self.videos / presa.glosa / f"{presa.nom}.mp4").unlink(missing_ok=True)

    def ruta_referencia(self, glosa):
        """El vídeo de referència del signe, si n'hi ha (dades/referencia/<GLOSA>.mp4)."""
        ruta = self.referencia / f"{glosa}.mp4"
        return ruta if ruta.exists() else None

    def enllac_referencia(self, glosa):
        """L'enllaç al vídeo del vocabulari (eines/descarregar_referencies.py), o None."""
        from .referencies import llegir_enllacos  # aquí per evitar una importació circular
        return llegir_enllacos(self.referencia).get(glosa)


# --- Fitxers de punts ---

def _ordre(ruta):
    """Ordre de les preses: per glosa, per persona i pel número (jon_9 abans que jon_10)."""
    persona, _, numero = ruta.stem.rpartition("_")
    return ruta.parent.name, persona, int(numero) if numero.isdigit() else -1


def llegir_punts(ruta):
    """Punts (fotogrames, 150) d'un .npz (nou) o d'un .npy (antic)."""
    if Path(ruta).suffix == ".npz":
        with np.load(ruta) as dades:
            return dades["punts"].astype(np.float32)
    return np.load(ruta).astype(np.float32)


def llegir_metadades(ruta):
    """Metadades d'una presa .npz (diccionari buit per als .npy antics)."""
    if Path(ruta).suffix != ".npz":
        return {}
    with np.load(ruta) as dades:
        return json.loads(str(dades["metadades"]))


def es_dubtosa(ruta):
    """True si la presa es va desar marcada com a dubtosa (metadada «dubtosa»)."""
    return bool(llegir_metadades(ruta).get("dubtosa", False))


def desar_video(ruta, imatges, fps):
    """Desa una llista d'imatges (BGR) com a vídeo .mp4."""
    alt, ample = imatges[0].shape[:2]
    sortida = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"mp4v"), fps, (ample, alt))
    for imatge in imatges:
        sortida.write(imatge)
    sortida.release()
