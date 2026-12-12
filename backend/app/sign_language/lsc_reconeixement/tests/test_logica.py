"""Proves de la lògica de l'app de gravació: emmagatzematge, enquadrament i sessió (sense càmera)."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config, enquadrament
from lsc.album import Album
from lsc.avaluacio import s_assembla_a_un_altre
from lsc.classificador import carregar_carpeta
from lsc.emmagatzematge import (
    ARREL_PROJECTE,
    Magatzem,
    identificador,
    llegir_metadades,
    llegir_punts,
    normalitzar_glosa,
)
from sintetics import signe_sintetic


# --- Noms ---

def test_identificadors_i_glosses():
    assert identificador("  Àlex Núñez ") == "alex_nunez"
    assert normalitzar_glosa("cotxe vermell") == "COTXE_VERMELL"
    assert normalitzar_glosa("Telèfon") == "TELEFON"


# --- Emmagatzematge ---

def test_persones(tmp_path):
    magatzem = Magatzem(tmp_path)
    assert magatzem.persones() == []
    jon = magatzem.afegir_persona("Jon", "esquerra", True)
    assert jon.id == "jon" and magatzem.afegir_persona("JON").ma_dominant == "esquerra"  # no es duplica
    assert [p.id for p in Magatzem(tmp_path).persones()] == ["jon"]


def test_signes_comencen_amb_la_llista_de_prova(tmp_path):
    magatzem = Magatzem(tmp_path)
    # La llista inicial surt del fitxer de signes, sigui quina sigui: no es fixa aquí.
    ruta_llista = ARREL_PROJECTE / config.FITXER_SIGNES_INICIALS
    inicials = [
        normalitzar_glosa(linia)
        for linia in ruta_llista.read_text(encoding="utf-8").splitlines()
        if linia.strip()
    ]
    assert magatzem.signes() == inicials
    assert magatzem.afegir_signe("bon dia") == "BON_DIA"
    assert Magatzem(tmp_path).signes()[-1] == "BON_DIA"


def test_desar_llegir_i_esborrar_preses(tmp_path):
    magatzem = Magatzem(tmp_path)
    punts = signe_sintetic("SI", 30)
    imatges = [np.zeros((48, 64, 3), np.uint8)] * 5
    primera = magatzem.desar_presa("SI", "jon", punts, imatges, durada=1.2)
    segona = magatzem.desar_presa("SI", "jon", punts)
    assert (primera.nom, segona.nom) == ("jon_00", "jon_01")
    assert (tmp_path / "videos" / "SI" / "jon_00.mp4").exists()

    np.testing.assert_allclose(llegir_punts(primera.ruta), punts, atol=1e-2)  # float16
    assert llegir_metadades(primera.ruta)["durada"] == 1.2
    assert magatzem.recompte("jon") == {"SI": 2}

    magatzem.esborrar_presa(primera)
    assert magatzem.recompte("jon") == {"SI": 1}
    assert not (tmp_path / "videos" / "SI" / "jon_00.mp4").exists()
    assert magatzem.desar_presa("SI", "jon", punts).nom == "jon_00"  # es reaprofita el número


def test_es_llegeixen_els_npy_antics_i_els_npz_nous(tmp_path):
    magatzem = Magatzem(tmp_path)
    (tmp_path / "punts" / "NO").mkdir(parents=True)
    np.save(tmp_path / "punts" / "NO" / "isra_00.npy", signe_sintetic("NO", 30))
    magatzem.desar_presa("SI", "jon", signe_sintetic("SI", 30))
    exemples, glosses, persones = carregar_carpeta(tmp_path / "punts")
    assert sorted(zip(glosses, persones)) == [("NO", "isra"), ("SI", "jon")]


def test_les_preses_s_ordenen_pel_numero(tmp_path):
    magatzem = Magatzem(tmp_path)
    (tmp_path / "punts" / "SI").mkdir(parents=True)
    for numero in (9, 10, 100):
        np.save(tmp_path / "punts" / "SI" / f"jon_{numero:02d}.npy", signe_sintetic("SI", 30))
    assert [p.nom for p in magatzem.preses("SI", "jon")] == ["jon_09", "jon_10", "jon_100"]


# --- Enquadrament ---

def punt(x, y):
    return SimpleNamespace(x=x, y=y, z=0.0)


def fotograma_amb_cos(centre_x=0.5, amplada=0.17, espatlles_y=0.55, persones=1, llum=120):
    """Fotograma fals de 1280x720 amb el cos col·locat on es digui (coordenades de la imatge, 0-1)."""
    cos = [punt(centre_x, espatlles_y - 0.12) for _ in range(33)]  # el nas, una mica més amunt
    cos[11], cos[12] = punt(centre_x + amplada / 2, espatlles_y), punt(centre_x - amplada / 2, espatlles_y)
    return SimpleNamespace(imatge=np.zeros((720, 1280, 3), np.uint8), lluminositat=llum,
                           persones=persones, cos_principal=cos if persones else None)


def missatges(fotograma):
    return {c.nom: c.missatge for c in enquadrament.comprovar(fotograma) if not c.correcte}


def test_enquadrament_correcte():
    assert enquadrament.tot_correcte(enquadrament.comprovar(fotograma_amb_cos()))


def test_enquadrament_distancia_i_centre():
    assert missatges(fotograma_amb_cos(amplada=0.05))["Distància"] == "Apropa't a la càmera"
    assert missatges(fotograma_amb_cos(amplada=0.4))["Distància"] == "Allunya't de la càmera"
    # A la imatge original la x petita és la dreta de la pantalla (mirall): cal anar cap a l'esquerra
    assert missatges(fotograma_amb_cos(centre_x=0.25))["Centrat"] == "Mou-te cap a l'esquerra"
    assert missatges(fotograma_amb_cos(centre_x=0.75))["Centrat"] == "Mou-te cap a la dreta"


def test_enquadrament_espai_llum_i_persones():
    assert missatges(fotograma_amb_cos(espatlles_y=0.25))["Espai"].startswith("Puja la càmera")
    assert missatges(fotograma_amb_cos(espatlles_y=0.85))["Espai"].startswith("Baixa la càmera")
    assert "Llum" in missatges(fotograma_amb_cos(llum=10))
    assert "Una persona" in missatges(fotograma_amb_cos(persones=2))
    assert set(missatges(fotograma_amb_cos(persones=0))) == {"Una persona", "Distància", "Centrat", "Espai"}


# --- Avís de semblança ---

def test_avis_si_la_presa_s_assembla_a_un_altre_signe(carpeta_album):
    classificador = Album.des_de_carpeta(carpeta_album).classificador()
    assert s_assembla_a_un_altre(classificador, signe_sintetic("SI", 30, persona=8), "SI") is None
    assert s_assembla_a_un_altre(classificador, signe_sintetic("NO", 30, persona=8), "SI") == "NO"
    assert s_assembla_a_un_altre(classificador, signe_sintetic("NO", 30), "NOU_SIGNE") is None


def test_instruccio_curta_per_col_locar_se():
    assert enquadrament.instruccio(fotograma_amb_cos()) is None
    assert enquadrament.instruccio(fotograma_amb_cos(amplada=0.05)) == "Apropa't un pas"
    assert enquadrament.instruccio(fotograma_amb_cos(amplada=0.4)) == "Allunya't un pas"
    assert enquadrament.instruccio(fotograma_amb_cos(llum=10)) == "Més llum"
    assert enquadrament.instruccio(fotograma_amb_cos(espatlles_y=0.25)) == "Puja la càmera"
