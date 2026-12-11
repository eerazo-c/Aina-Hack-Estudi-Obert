"""Proves dels avisos i del dibuix de la pantalla, amb resultats de MediaPipe inventats."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config, dibuix
from lsc.album import Album
from lsc.emmagatzematge import Magatzem
from lsc.estudi import Estat, Estudi, Mode
from lsc.suavitzat import SuavitzadorMans
from lsc.punts import Fotograma, persona_principal, sense_missatges_interns
sys.path.insert(0, str(Path(__file__).resolve().parent))


def punt(x, y):
    return SimpleNamespace(x=x, y=y, z=0.0)


def cos_fals(centre_x, amplada):
    """33 punts de cos amb les espatlles centrades a centre_x i separades `amplada`."""
    punts = [punt(centre_x, 0.3) for _ in range(33)]
    punts[11], punts[12] = punt(centre_x + amplada / 2, 0.4), punt(centre_x - amplada / 2, 0.4)
    return punts


def fotograma_fals(persones=1, mans=1, llum=120):
    ma = [punt(0.5 + 0.01 * i, 0.5 - 0.01 * i) for i in range(21)]
    return Fotograma(
        imatge=np.full((120, 160, 3), llum, np.uint8),
        fila=np.zeros(config.MIDA_FOTOGRAMA, np.float32),
        hi_ha_mans=mans > 0,
        mans=SimpleNamespace(hand_landmarks=[ma] * mans),
        cos=SimpleNamespace(pose_landmarks=[cos_fals(0.3 + 0.3 * i, 0.2) for i in range(persones)]),
        lluminositat=llum,
    )


def test_sense_avisos_quan_tot_esta_be():
    assert fotograma_fals().avisos() == []


def test_avisos():
    assert "Poca llum" in fotograma_fals(llum=10).avisos()
    assert "Hi ha mes d'una persona" in fotograma_fals(persones=2).avisos()
    assert "No es veuen les mans" in fotograma_fals(mans=0).avisos()
    assert fotograma_fals(persones=0, mans=0).avisos() == ["No es veuen les espatlles"]


def test_la_persona_principal_es_la_mes_propera():
    a_prop, lluny = cos_fals(0.3, 0.3), cos_fals(0.7, 0.1)
    assert persona_principal(SimpleNamespace(pose_landmarks=[lluny, a_prop])) is a_prop
    assert persona_principal(SimpleNamespace(pose_landmarks=[])) is None


def test_la_finestra_es_dibuixa_en_tots_els_estats(tmp_path):
    fotograma = fotograma_fals(persones=1, mans=2)
    fotograma.imatge = np.full((480, 640, 3), 120, np.uint8)
    original = fotograma.imatge.copy()
    estudi = Estudi(Magatzem(tmp_path), Album(), "jon", ["SI", "NO"], repeticions=2)
    mans = SuavitzadorMans().actualitzar([[(p.x, p.y) for p in ma] for ma in fotograma.mans.hand_landmarks])
    for estat in Estat:
        estudi.estat = estat
        pantalla, zones = dibuix.finestra(fotograma, estudi, 1.0, "Jon", mans, "Allunya't un pas", "Més llum")
        assert pantalla.shape == (dibuix.ALT, dibuix.AMPLE, 3)
        assert all(0 <= x0 < x1 <= dibuix.AMPLE and 0 <= y0 < y1 <= dibuix.ALT for x0, y0, x1, y1, _ in zones)
    estudi.estat = Estat.A_PUNT
    _, zones = dibuix.finestra(fotograma, estudi, 1.0, "Jon")
    assert ("tecla", ord(" ")) in [z[4] for z in zones]  # el botó Comença/Para
    assert ("tecla", ord("q")) in [z[4] for z in zones]  # el botó Surt
    assert ("signe", "NO") in [z[4] for z in zones]      # la llista de signes es pot clicar
    estudi.estat = Estat.A_PUNT
    _, zones = dibuix.finestra(fotograma, estudi, 1.0, "Jon", instruccio="Apropa't un pas")
    assert ("tecla", ord(" ")) in [z[4] for z in zones]  # mal col·locat: Comença també funciona
    estudi.comenca_o_para(1.0)
    estudi.demanar_sortir()
    _, zones = dibuix.finestra(fotograma, estudi, 1.0, "Jon")
    assert ("tecla", ord("s")) in [z[4] for z in zones]  # la pregunta de sortir
    estudi.confirmar(False)
    estudi.comenca_o_para(1.0)

    estudi.mode = Mode.PROVA
    estudi.resultat_prova = [("?", 0.0), ("SI", 0.6), ("NO", 0.4)]
    dibuix.finestra(fotograma, estudi, 1.0, "Jon")
    estudi.mode = Mode.REVISA
    dibuix.finestra(fotograma, estudi, 1.0, "Jon")
    estudi.mode, estudi.index = Mode.GRAVAR, None  # pantalla final
    _, zones = dibuix.finestra(fotograma, estudi, 1.0, "Jon")
    assert ("tecla", ord("c")) in [z[4] for z in zones]  # Comparteix
    assert (fotograma.imatge == original).all()


def test_les_mans_suavitzades_no_salten_i_es_mantenen_un_moment():
    suavitzador = SuavitzadorMans(suavitzat=0.5, maxim_perduda=2)
    ma = np.full((21, 2), 0.5)
    suavitzador.actualitzar([ma])
    (seguida,) = suavitzador.actualitzar([ma + 0.04])  # tremolor: es mou només la meitat
    assert np.allclose(seguida.punts, 0.52)
    for _ in range(2):  # MediaPipe la perd: es manté, cada cop més tènue
        (perduda,) = suavitzador.actualitzar([])
    assert perduda.opacitat < 1
    assert suavitzador.actualitzar([]) == []  # massa estona perduda
    assert len(suavitzador.actualitzar([ma, ma + 0.3])) == 2
    # Dues mans seguides i la segona es torna a trobar (abans petava en comparar matrius)
    assert len(suavitzador.actualitzar([ma + 0.3, ma])) == 2
    assert len(suavitzador.actualitzar([ma + 0.31])) == 2


def test_silenciar_no_trenca_la_terminal(capfd):
    with sense_missatges_interns():
        os.write(2, b"amagat (com ho escriu MediaPipe)\n")
    print("visible", file=sys.stderr)
    assert capfd.readouterr().err.strip() == "visible"


def test_es_dibuixen_el_resultat_la_referencia_i_la_nota_de_prova(tmp_path):
    from lsc.estudi import Resultat
    from lsc.referencia import Nota
    from sintetics import signe_sintetic
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    fotograma = fotograma_fals()
    estudi = Estudi(Magatzem(tmp_path), Album(), "jon", ["SI", "NO"], repeticions=2)
    punts = signe_sintetic("SI", 32)
    nota = Nota({"Forma": "Molt bé", "Ubicació": "Bé", "Moviment": "Diferent"}, True)
    estudi.estat, estudi.resultat = Estat.DESADA, Resultat("SI", None, punts, punts, nota)
    pantalla, zones = dibuix.finestra(fotograma, estudi, 1.0, "Jon")
    assert ("tecla", ord(" ")) in [z[4] for z in zones]  # Continua
    estudi.estat = Estat.A_PUNT
    dibuix.finestra(fotograma, estudi, 1.0, "Jon")  # sense preses: sense referència petita
    estudi.mode, estudi.resultat_prova, estudi.nota_prova = Mode.PROVA, [("SI", 0.7), ("NO", 0.3)], ("SI", nota)
    dibuix.finestra(fotograma, estudi, 1.0, "Jon")
