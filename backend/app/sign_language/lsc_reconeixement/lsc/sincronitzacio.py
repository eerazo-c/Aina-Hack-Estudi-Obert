"""Sincronitzar les gravacions amb el repositori (botó «Sincronitza» de l'app).

Només es comparteix el que és petit i útil per a tothom: els punts de cada presa,
les persones, la llista de signes i els pesos ajustats. Els vídeos no (vegeu .gitignore).

Passos (mai es força res):
  1. git add + commit NOMÉS de les dades compartides («Noves gravacions de <persona>»).
  2. git pull --rebase --autostash: porta les gravacions de la resta de l'equip.
  3. git push.
Si hi ha un conflicte, s'atura el rebase (git rebase --abort) i es diu què passa.
"""
import subprocess
from dataclasses import dataclass
from pathlib import Path

# Què es comparteix, dins de la carpeta de dades
COMPARTIT = ("punts", "persones", "signes.json", "config_ajustada.json")


@dataclass
class ResultatSincronitzacio:
    correcte: bool
    missatge: str       # frase curta per a la persona
    detalls: str = ""   # sortida de git, per si cal ajuda


def _git(arguments, carpeta):
    """Executa git i retorna (correcte, sortida)."""
    proces = subprocess.run(["git", *arguments], cwd=carpeta, capture_output=True, text=True)
    return proces.returncode == 0, (proces.stdout + proces.stderr).strip()


def sincronitzar(carpeta_dades, nom_persona):
    """Puja les gravacions d'aquest ordinador i baixa les de la resta. Retorna un ResultatSincronitzacio."""
    carpeta = Path(carpeta_dades).resolve()
    carpeta.mkdir(parents=True, exist_ok=True)
    correcte, arrel = _git(["rev-parse", "--show-toplevel"], carpeta)
    if not correcte:
        return ResultatSincronitzacio(False, "Aquesta carpeta no és dins d'un repositori git.", arrel)

    # 1. Desar les dades compartides en un commit (només aquests camins, res més)
    camins = [str(carpeta / nom) for nom in COMPARTIT if (carpeta / nom).exists()]
    noves = 0
    if camins:
        _git(["add", "-A", "--", *camins], carpeta)
        _, canvis = _git(["diff", "--cached", "--name-only", "--", *camins], carpeta)
        noves = len([linia for linia in canvis.splitlines() if linia.strip()])
        if noves:
            correcte, sortida = _git(["commit", "-m", f"Noves gravacions de {nom_persona}", "--", *camins], carpeta)
            if not correcte:
                return ResultatSincronitzacio(False, "No s'han pogut desar els canvis (git commit).", sortida)

    # 2. Portar el que han pujat els altres
    correcte, sortida = _git(["pull", "--rebase", "--autostash"], carpeta)
    if not correcte:
        if "CONFLICT" in sortida or "conflict" in sortida:
            _git(["rebase", "--abort"], carpeta)
            return ResultatSincronitzacio(
                False, "Hi ha un conflicte amb els canvis d'una altra persona. No s'ha forçat res: "
                       "les teves gravacions continuen desades en aquest ordinador. Demana ajuda a l'equip.",
                sortida)
        return ResultatSincronitzacio(False, "No s'han pogut baixar els canvis (git pull). "
                                             "Comprova la connexió a internet.", sortida)

    # 3. Pujar les nostres
    correcte, sortida = _git(["push"], carpeta)
    if not correcte:
        return ResultatSincronitzacio(False, "No s'han pogut pujar les gravacions (git push).", sortida)

    if noves:
        return ResultatSincronitzacio(True, f"Fet! S'han pujat {noves} fitxers nous i s'han baixat els de l'equip.")
    return ResultatSincronitzacio(True, "Fet! No hi havia res nou per pujar; s'han baixat els canvis de l'equip.")
