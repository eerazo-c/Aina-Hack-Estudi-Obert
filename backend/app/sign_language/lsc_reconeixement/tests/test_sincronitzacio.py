"""Proves de «Sincronitza» amb repositoris git temporals (un servidor i dos ordinadors)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc.emmagatzematge import Magatzem
from lsc.sincronitzacio import sincronitzar
from sintetics import signe_sintetic


def git(*arguments, carpeta):
    return subprocess.run(["git", *arguments], cwd=carpeta, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def equip(tmp_path):
    """Un repositori «servidor» i dos clons (l'ordinador de jon i el d'isra)."""
    servidor = tmp_path / "servidor.git"
    git("init", "--bare", "-b", "main", str(servidor), carpeta=tmp_path)
    clons = {}
    for nom in ("jon", "isra"):
        clon = tmp_path / nom
        git("clone", str(servidor), str(clon), carpeta=tmp_path)
        git("config", "user.name", nom, carpeta=clon)
        git("config", "user.email", f"{nom}@exemple.cat", carpeta=clon)
        clons[nom] = clon
    (clons["jon"] / "LLEGEIX-ME.md").write_text("projecte\n")
    git("add", ".", carpeta=clons["jon"])
    git("commit", "-m", "inici", carpeta=clons["jon"])
    git("push", "-u", "origin", "main", carpeta=clons["jon"])
    git("pull", "origin", "main", carpeta=clons["isra"])
    git("branch", "--set-upstream-to=origin/main", carpeta=clons["isra"])
    return clons


def test_les_gravacions_passen_d_un_ordinador_a_l_altre(equip):
    jon = Magatzem(equip["jon"] / "dades")
    jon.afegir_persona("Jon")
    jon.desar_presa("SI", "jon", signe_sintetic("SI", 30))
    resultat = sincronitzar(jon.carpeta, "Jon")
    assert resultat.correcte, resultat.detalls

    isra = Magatzem(equip["isra"] / "dades")
    isra.afegir_persona("Isra")
    assert sincronitzar(isra.carpeta, "Isra").correcte
    assert isra.recompte("jon") == {"SI": 1}
    assert {p.id for p in isra.persones()} == {"jon", "isra"}
    assert "Noves gravacions de Isra" in git("log", "--oneline", carpeta=equip["isra"])


def test_els_videos_i_altres_fitxers_no_es_pugen(equip):
    (equip["jon"] / ".gitignore").write_text("dades/videos/\n")
    git("add", ".gitignore", carpeta=equip["jon"])
    git("commit", "-m", "ignora", carpeta=equip["jon"])
    (equip["jon"] / "altre.txt").write_text("no és de l'app\n")
    jon = Magatzem(equip["jon"] / "dades")
    jon.desar_presa("SI", "jon", signe_sintetic("SI", 30), [np.zeros((48, 64, 3), np.uint8)] * 3)
    assert (jon.videos / "SI" / "jon_00.mp4").exists()
    assert sincronitzar(jon.carpeta, "Jon").correcte
    pujats = git("ls-tree", "-r", "--name-only", "origin/main", carpeta=equip["jon"])
    assert "dades/punts/SI/jon_00.npz" in pujats
    assert "altre.txt" not in pujats and "videos" not in pujats


def test_un_conflicte_no_es_força(equip):
    for nom, signe in (("jon", "PA"), ("isra", "FORN")):
        Magatzem(equip[nom] / "dades").afegir_signe(signe)
    assert sincronitzar(equip["jon"] / "dades", "Jon").correcte
    resultat = sincronitzar(equip["isra"] / "dades", "Isra")
    assert not resultat.correcte and "conflicte" in resultat.missatge
    assert not (equip["isra"] / ".git" / "rebase-merge").exists()  # el rebase s'ha desfet
    assert "FORN" in json.loads((equip["isra"] / "dades" / "signes.json").read_text())


def test_fora_d_un_repositori(tmp_path):
    assert not sincronitzar(tmp_path / "dades", "Jon").correcte


def test_les_persones_antigues_es_migren(tmp_path):
    (tmp_path / "persones.json").write_text(json.dumps([{"id": "jon", "nom": "Jon", "ma_dominant": "dreta",
                                                         "signant_habitual": False}]))
    magatzem = Magatzem(tmp_path)
    assert [p.id for p in magatzem.persones()] == ["jon"]
    assert (tmp_path / "persones" / "jon.json").exists() and not (tmp_path / "persones.json").exists()
