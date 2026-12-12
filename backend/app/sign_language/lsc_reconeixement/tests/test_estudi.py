"""Proves de les peces de l'estudi (preses, àlbum, avaluació i la finestra) sense càmera."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config
from lsc.album import Album
from lsc.avaluacio import avaluar
from lsc.classificador import carregar_carpeta
from lsc.emmagatzematge import Magatzem, llegir_metadades, llegir_punts
from lsc.estudi import Estat, Estudi, Mode, dubte_presa
from lsc.preses import Y_NAS, motiu_descart, qualitat, retallar_repos
from lsc.segmentacio import Y_CANELL_DRET
from sintetics import GLOSSES, signe_sintetic


def fotograma_fals(mans=True, fila=None, imatge=None):
    """Un Fotograma fals: només el que fa servir la lògica de l'estudi."""
    if fila is None:
        fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
        fila[Y_CANELL_DRET] = 0.5 if mans else 0.0
    return SimpleNamespace(fila=fila, hi_ha_mans=mans, imatge=imatge)


# --- Preses gravades a mà ---

def test_retallar_els_trossos_sense_mans():
    fotogrames = [fotograma_fals(False)] * 5 + [fotograma_fals(True)] * 10 + [fotograma_fals(False)] * 3
    assert len(retallar_repos(fotogrames)) == 10
    assert retallar_repos([fotograma_fals(False)] * 4) == []
    en_repos = fotograma_fals(True)
    en_repos.fila = en_repos.fila.copy()
    en_repos.fila[Y_CANELL_DRET] = config.ALTURA_REPOS + 0.5  # la mà es veu però és avall
    assert len(retallar_repos([en_repos] * 5 + [fotograma_fals(True)] * 10 + [en_repos] * 5)) == 10


def test_motiu_descart():
    def presa(segons, part_visible=1.0):
        n = int(segons * 30)
        return [fotograma_fals(i < part_visible * n) for i in range(n)]

    assert motiu_descart(presa(1.0)) is None
    assert motiu_descart([]) == "No s'ha vist cap signe"
    assert motiu_descart(presa(0.3)) == "Massa curta"
    assert motiu_descart(presa(config.DURADA_MAXIMA_PRESA_S + 1)) is None  # llarga no es descarta: es talla
    assert motiu_descart(presa(1.0, part_visible=0.3)) == "No es veuen bé les mans"


# --- Àlbum ---

def test_album_buit_si_no_hi_ha_carpeta(tmp_path):
    assert len(Album.des_de_carpeta(tmp_path / "no_existeix")) == 0


def test_album_afegir_reconeixer_i_treure(carpeta_album):
    album = Album.des_de_carpeta(carpeta_album)
    abans = len(album)
    posicio = album.afegir(signe_sintetic("SI", 30, persona=7), "SI", "nova")
    assert len(album) == abans + 1
    assert album.classificador().top(signe_sintetic("SI", 35, persona=8))[0][0] == "SI"
    assert len(album.classificador(variacions=2).exemples) == 3 * len(album)

    album.treure(posicio)
    assert len(album) == abans and "nova" not in album.persones


# --- Avaluació ---

def test_avaluacio_deixant_fora_cada_persona(carpeta_album):
    album = Album.des_de_carpeta(carpeta_album)
    resultat = avaluar(album.exemples, album.glosses, album.persones)
    assert [r.persona for r in resultat.per_persona] == ["p0", "p1", "p2"]
    assert all(r.top1 >= 0.9 and r.mostres == 4 * len(GLOSSES) for r in resultat.per_persona)
    assert any("top-1" in linia for linia in resultat.linies())


def test_avaluacio_amb_una_sola_persona():
    exemples = [signe_sintetic(g) for g in GLOSSES]
    assert avaluar(np.array(exemples), GLOSSES, ["jon"] * len(GLOSSES)) is None


# --- Estudi: gravació a mà amb Comença / Para ---

class Temps:
    """Rellotge fals: passa fotogrames a l'estudi a 30 per segon."""

    def __init__(self, estudi, col_locat=True):
        self.estudi, self.ara, self.col_locat = estudi, 0.0, col_locat

    def passar(self, segons, mans=True):
        imatge = np.zeros((48, 64, 3), np.uint8)
        for _ in range(int(round(segons * 30))):
            self.ara += 1 / 30
            self.estudi.actualitzar(fotograma_fals(mans, imatge=imatge), self.col_locat, self.ara)

    def una_presa(self, segons=1.0):
        """Comença, espera el compte enrere, signa `segons` i para."""
        self.passar(0.1)
        self.estudi.comenca_o_para(self.ara)
        self.passar(config.COMPTE_ENRERE_S + 0.1)
        self.passar(segons)
        self.estudi.comenca_o_para(self.ara)
        self.passar(max(config.TEMPS_DESCARTADA_S, config.TEMPS_RESULTAT_S) + 0.1)


def estudi_nou(tmp_path, repeticions=2, album=None):
    return Estudi(Magatzem(tmp_path), album or Album(), "jon", ["SI", "NO"], repeticions)


def test_comenca_compte_enrere_gravant_i_para(tmp_path):
    estudi = estudi_nou(tmp_path)
    temps = Temps(estudi)
    temps.passar(0.1)
    assert estudi.estat == Estat.A_PUNT and estudi.pot_comencar
    estudi.comenca_o_para(temps.ara)
    temps.passar(0.5)
    assert estudi.indicador(temps.ara) == (str(config.COMPTE_ENRERE_S), "groc")
    temps.passar(config.COMPTE_ENRERE_S)
    assert estudi.estat == Estat.GRAVANT and estudi.indicador(temps.ara)[1] == "vermell"
    temps.passar(1.0)
    estudi.comenca_o_para(temps.ara)
    assert estudi.estat == Estat.DESADA and estudi.fetes("SI") == 1 and len(estudi.album) == 1
    assert (tmp_path / "punts" / "SI" / "jon_00.npz").exists()
    assert (tmp_path / "videos" / "SI" / "jon_00.mp4").exists()
    temps.passar(config.TEMPS_RESULTAT_S + 0.1)
    assert estudi.estat == Estat.A_PUNT


def test_sense_comenca_no_es_grava_res(tmp_path):
    estudi = estudi_nou(tmp_path)
    Temps(estudi).passar(5)
    assert estudi.fetes("SI") == 0 and estudi.estat == Estat.A_PUNT


def test_comenca_sempre_i_espera_que_et_col_loquis(tmp_path):
    estudi = estudi_nou(tmp_path)
    temps = Temps(estudi, col_locat=False)  # massa lluny
    temps.passar(0.2)
    assert estudi.pot_comencar  # Comença funciona encara que estigui mal col·locat
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 2)
    assert estudi.estat == Estat.COL_LOCA_T and estudi.indicador(temps.ara)[0] == "Col·loca't"
    temps.col_locat = True  # s'ha apropat: comença a gravar sola
    temps.passar(0.1)
    assert estudi.estat == Estat.GRAVANT


def test_si_no_es_col_loca_es_deixa_estar(tmp_path):
    estudi = estudi_nou(tmp_path)
    temps = Temps(estudi, col_locat=False)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + config.ESPERA_MAXIMA_COL_LOCAR_S + 0.5)
    assert estudi.estat == Estat.A_PUNT and "No t'has pogut col·locar" in estudi.text_missatge(temps.ara)


def test_parada_automatica_en_baixar_les_mans(tmp_path):
    estudi = estudi_nou(tmp_path)
    temps = Temps(estudi)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 0.1)
    temps.passar(1.0, mans=True)                                # signa
    temps.passar(config.TEMPS_REPOS_PARADA_S + 0.1, mans=False)  # baixa les mans
    assert estudi.estat == Estat.DESADA and estudi.fetes("SI") == 1
    # Sense parada automàtica, cal prémer Para
    estudi.alternar_parada_automatica(temps.ara)
    temps.passar(config.TEMPS_RESULTAT_S + 0.1)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 0.1)
    temps.passar(1.0, mans=True)
    temps.passar(2.0, mans=False)
    assert estudi.estat == Estat.GRAVANT
    estudi.comenca_o_para(temps.ara)
    assert estudi.estat == Estat.DESADA and estudi.fetes("SI") == 2


def test_parada_en_quiet_amb_les_mans_aturades(tmp_path):
    """Signes continus (HOLA, MERCAT): si les mans s'aturen amb el signe fet, s'acaba sola."""
    estudi = Estudi(Magatzem(tmp_path), Album(), "jon", ["SI"], 2, parada_en_quiet=True)
    temps = Temps(estudi)
    estudi.comenca_o_para(temps.ara)
    for _ in range(int(round((config.COMPTE_ENRERE_S + 0.1) * 30))):
        temps.ara += 1 / 30
        fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
        fila[Y_CANELL_DRET] = 0.5
        estudi.actualitzar(fotograma_fals(True, fila=fila), True, temps.ara)
    for i in range(30):  # 1 s movent el canell: això és el signe
        temps.ara += 1 / 30
        fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
        fila[Y_CANELL_DRET] = 0.4 if i % 2 else 0.9
        estudi.actualitzar(fotograma_fals(True, fila=fila), True, temps.ara)
    assert estudi.estat == Estat.GRAVANT
    temps.passar(config.TEMPS_QUIET_FINAL_S + 0.2, mans=True)  # deixa les mans quietes
    assert estudi.estat == Estat.DESADA and estudi.fetes("SI") == 1


def test_sense_moure_les_mans_no_es_guarda_res(tmp_path):
    """Si no s'ha mogut res, deixar les mans quietes no ha de desar una presa buida."""
    estudi = Estudi(Magatzem(tmp_path), Album(), "jon", ["SI"], 2, parada_en_quiet=True)
    temps = Temps(estudi)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 0.1, mans=True)
    temps.passar(config.TEMPS_QUIET_FINAL_S + 1.0, mans=True)
    assert estudi.estat == Estat.GRAVANT and estudi.fetes("SI") == 0


def test_amb_moviment_no_s_atura_per_quietud(tmp_path):
    """Mentre les mans es mouen (signe continu) no s'atura: cal parar o baixar-les."""
    estudi = Estudi(Magatzem(tmp_path), Album(), "jon", ["SI"], 2, parada_en_quiet=True)
    temps = Temps(estudi)
    estudi.comenca_o_para(temps.ara)
    for _ in range(int(round((config.COMPTE_ENRERE_S + 0.1) * 30))):
        temps.ara += 1 / 30
        fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
        fila[Y_CANELL_DRET] = 0.5
        estudi.actualitzar(fotograma_fals(True, fila=fila), True, temps.ara)
    assert estudi.estat == Estat.GRAVANT
    for i in range(90):  # 3 s movent el canell amunt i avall
        temps.ara += 1 / 30
        fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
        fila[Y_CANELL_DRET] = 0.4 if i % 2 else 0.9
        estudi.actualitzar(fotograma_fals(True, fila=fila), True, temps.ara)
    assert estudi.estat == Estat.GRAVANT


def test_cancel_lar_el_compte_enrere(tmp_path):
    estudi = estudi_nou(tmp_path)
    temps = Temps(estudi)
    estudi.comenca_o_para(temps.ara)
    temps.passar(1)
    estudi.comenca_o_para(temps.ara)
    assert estudi.estat == Estat.A_PUNT


def test_presa_curta_o_sense_mans_es_descarta(tmp_path):
    estudi = estudi_nou(tmp_path)
    temps = Temps(estudi)
    temps.passar(0.1)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 0.1)
    temps.passar(0.2)
    estudi.comenca_o_para(temps.ara)
    assert estudi.estat == Estat.DESCARTADA and estudi.motiu == "Massa curta" and estudi.fetes("SI") == 0
    assert estudi.indicador(temps.ara)[0] == "Descartada: massa curta"


def test_massa_llarga_es_talla_i_es_desa_com_a_dubtosa(tmp_path):
    estudi = estudi_nou(tmp_path)
    temps = Temps(estudi)
    temps.passar(0.1)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + config.DURADA_MAXIMA_PRESA_S + 0.5)  # signant tota l'estona
    # Es desa (punts i vídeo), marcada com a dubtosa, i espera resposta (R o ESPAI)
    assert estudi.estat == Estat.DESADA and estudi.esperant_resposta
    assert estudi.resultat.dubte == "Massa llarga"
    presa = estudi.resultat.presa
    metadades = llegir_metadades(presa.ruta)
    assert metadades["dubtosa"] is True and metadades["motiu"] == "Massa llarga"
    assert (tmp_path / "videos" / "SI" / f"{presa.nom}.mp4").exists()
    assert len(llegir_punts(presa.ruta)) <= (config.DURADA_MAXIMA_PRESA_S + 0.1) * 30
    # No compta ni s'aprèn: ni al recompte, ni a l'àlbum, ni en tornar a carregar la carpeta
    assert estudi.fetes("SI") == 0 and len(estudi.album) == 0
    assert Magatzem(tmp_path).recompte("jon") == {} and len(carregar_carpeta(tmp_path / "punts")[0]) == 0
    assert dubte_presa(presa) == "Massa llarga"  # és el que es veu a Revisa
    estudi.comenca_o_para(temps.ara)  # ESPAI: continua i la presa es queda al disc
    assert estudi.estat == Estat.A_PUNT and presa.ruta.exists()


def test_tallada_amb_les_mans_baixades_no_es_dubtosa(tmp_path):
    estudi = estudi_nou(tmp_path)
    estudi.parada_automatica = False
    temps = Temps(estudi)
    temps.passar(0.1)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 0.1)
    temps.passar(1.0)                                         # signa
    temps.passar(config.DURADA_MAXIMA_PRESA_S, mans=False)    # i s'oblida de prémer Para
    assert estudi.estat == Estat.DESADA and estudi.resultat.dubte is None and estudi.fetes("SI") == 1


def test_signe_acabat_passa_al_seguent_i_continua_on_ho_havia_deixat(tmp_path):
    estudi = estudi_nou(tmp_path, repeticions=2)
    temps = Temps(estudi)
    temps.una_presa()
    temps.una_presa()
    temps.passar(2)  # «Fet! Següent» surt després del resultat
    assert estudi.glosa == "NO" and estudi.en_transicio is False  # «Fet! Següent» ja ha passat
    temps.una_presa()
    tornat_a_obrir = estudi_nou(tmp_path, repeticions=2)
    assert tornat_a_obrir.glosa == "NO" and tornat_a_obrir.text_missatge(0) == "Continues: NO, 1 de 2"


def test_triar_signe_de_la_llista(tmp_path):
    estudi = estudi_nou(tmp_path)
    estudi.triar_signe("NO")
    assert estudi.glosa == "NO"
    estudi.moure_signe(1)
    assert estudi.glosa == "SI"


def test_prova_ho_reconeix_sense_desar(carpeta_album, tmp_path):
    estudi = estudi_nou(tmp_path, album=Album.des_de_carpeta(carpeta_album))
    estudi.alternar_prova(0)
    assert estudi.mode == Mode.PROVA
    temps = Temps(estudi)
    temps.passar(0.1)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 0.1)
    signe = signe_sintetic("NO", 30, persona=8)
    signe[:, Y_NAS] = -1.0  # el nas on toca (els signes sintètics no en tenen)
    for i, fila in enumerate(signe):
        estudi.actualitzar(fotograma_fals(True, fila=fila), True, temps.ara + i / 30)
    estudi.comenca_o_para(temps.ara + 1)
    assert estudi.resultat_prova[0][0] in ("NO", "?") and estudi.fetes("NO") == 0
    estudi.alternar_prova(5)
    assert estudi.mode == Mode.GRAVAR and estudi.resultat_prova == []


def test_avisa_si_s_assembla_a_un_altre(carpeta_album, tmp_path, monkeypatch):
    estudi = estudi_nou(tmp_path, album=Album.des_de_carpeta(carpeta_album))
    monkeypatch.setattr("lsc.estudi.s_assembla_a_un_altre", lambda *_: "NO")
    temps = Temps(estudi)
    temps.passar(0.1)
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 1.2)
    estudi.comenca_o_para(temps.ara)
    assert "NO" in estudi.text_missatge(temps.ara)


# --- Revisa ---

def test_revisa_esborra_una_presa_amb_confirmacio(tmp_path):
    estudi = estudi_nou(tmp_path, repeticions=5)
    temps = Temps(estudi)
    for _ in range(3):
        temps.una_presa()
    estudi.alternar_revisa(temps.ara)
    assert estudi.mode == Mode.REVISA and len(estudi.preses_revisa()) == 3
    estudi.moure_seleccio(1)
    estudi.demanar_esborrar_presa()
    assert estudi.text_confirmacio() == "Esborrar la presa 2?"
    estudi.confirmar(False)
    assert len(estudi.preses_revisa()) == 3
    estudi.demanar_esborrar_presa()
    estudi.confirmar(True)
    assert [p.nom for p in estudi.preses_revisa()] == ["jon_00", "jon_02"]
    assert not (tmp_path / "videos" / "SI" / "jon_01.mp4").exists()
    assert estudi.fetes("SI") == 2 and len(estudi.album) == 2


def test_revisa_esborra_tot_el_signe(tmp_path):
    estudi = estudi_nou(tmp_path, repeticions=5)
    temps = Temps(estudi)
    temps.una_presa()
    temps.una_presa()
    estudi.alternar_revisa(temps.ara)
    estudi.demanar_esborrar_signe()
    assert estudi.text_confirmacio() == "Esborrar les 2 preses de SI?"
    estudi.confirmar(True)
    assert estudi.preses_revisa() == [] and estudi.fetes("SI") == 0 and len(estudi.album) == 0
    estudi.alternar_revisa(temps.ara)
    assert estudi.mode == Mode.GRAVAR


def test_album_treure_ultima_d_un_signe_i_persona():
    album = Album()
    for glosa, persona in [("SI", "jon"), ("SI", "isra"), ("SI", "jon"), ("NO", "jon")]:
        album.afegir(signe_sintetic(glosa, 30), glosa, persona)
    assert album.treure_ultima("SI", "jon")
    assert list(zip(album.glosses, album.persones)) == [("SI", "jon"), ("SI", "isra"), ("NO", "jon")]
    assert not album.treure_ultima("AIGUA", "jon")



def test_es_descarten_les_preses_amb_les_espatlles_estranyes():
    from lsc.preses import Y_NAS, espatlles_estranyes
    fila = np.zeros(config.MIDA_FOTOGRAMA, np.float32)
    assert not espatlles_estranyes(fila)  # sense cos no se sap
    fila[config.INICI_COS:] = 0.1
    fila[Y_NAS] = -1.0
    assert not espatlles_estranyes(fila)
    fila[Y_NAS] = -4.0  # espatlles massa juntes: la càmera és massa a prop
    assert espatlles_estranyes(fila)
    assert motiu_descart([fotograma_fals(True, fila=fila)] * 30) == "No es veuen bé les espatlles"


def test_revisa_torna_a_gravar_una_presa_amb_el_mateix_numero(tmp_path):
    estudi = estudi_nou(tmp_path, repeticions=5)
    temps = Temps(estudi)
    for _ in range(3):
        temps.una_presa()
    estudi.alternar_revisa(temps.ara)
    estudi.moure_seleccio(1)
    estudi.demanar_repetir_presa()
    assert estudi.text_confirmacio() == "Esborrar la presa 2 i tornar-la a gravar?"
    estudi.confirmar(True, temps.ara)
    assert estudi.mode == Mode.GRAVAR and estudi.glosa == "SI" and estudi.fetes("SI") == 2
    temps.una_presa()
    assert [p.nom for p in estudi.preses_revisa()] == ["jon_00", "jon_01", "jon_02"]


def test_sortir_pregunta_nomes_si_es_grava(tmp_path):
    estudi = estudi_nou(tmp_path)
    estudi.comenca_o_para(0)
    estudi.demanar_sortir()
    assert not estudi.sortir and estudi.text_confirmacio() == "Sortir? Es perdrà la presa en curs"
    estudi.confirmar(False)
    assert not estudi.sortir
    estudi.comenca_o_para(1)  # cancel·la
    estudi.demanar_sortir()
    assert estudi.sortir


def test_pantalla_final_i_resum(tmp_path):
    estudi = estudi_nou(tmp_path, repeticions=1)
    temps = Temps(estudi)
    assert estudi.que_falta() == "Falten: SI 0/1, NO 0/1"
    temps.una_presa()
    temps.passar(2)
    temps.una_presa()
    assert estudi.acabat and estudi.que_falta() is None and not estudi.pot_comencar
    assert [(g, n) for g, n, _ in estudi.resum()] == [("SI", 1), ("NO", 1)]
    estudi.alternar_revisa(temps.ara)  # des de la pantalla final: el primer signe
    assert estudi.glosa == "SI" and len(estudi.preses_revisa()) == 1
    estudi.alternar_revisa(temps.ara)
    assert estudi.acabat


def test_qualitat_d_una_presa_desada():
    bona = np.zeros((30, config.MIDA_FOTOGRAMA), np.float32)
    bona[:, Y_CANELL_DRET] = 0.5
    assert qualitat(bona) is None
    assert qualitat(bona[:5]) == "Massa curta"


def test_resultat_amb_referencia_nota_i_repetir(tmp_path):
    estudi = estudi_nou(tmp_path, repeticions=10)
    temps = Temps(estudi)
    temps.una_presa()
    assert estudi.resultat.referencia is None and estudi.resultat.nota is None  # la primera
    for _ in range(3):
        temps.una_presa()
    assert estudi.resultat.referencia is not None and estudi.resultat.nota is not None
    assert estudi.referencia_de("SI") is not None and estudi.referencia_de("NO") is None
    # R al resultat: s'esborra la presa que s'acaba de desar
    estudi.comenca_o_para(temps.ara)
    temps.passar(config.COMPTE_ENRERE_S + 0.1)
    temps.passar(1.0)
    estudi.comenca_o_para(temps.ara)
    assert estudi.estat == Estat.DESADA and estudi.fetes("SI") == 5
    estudi.repetir_ultima(temps.ara)
    assert estudi.estat == Estat.A_PUNT and estudi.fetes("SI") == 4


def test_presa_molt_diferent_espera_resposta(tmp_path, monkeypatch):
    estudi = estudi_nou(tmp_path, repeticions=10)
    temps = Temps(estudi)
    for _ in range(3):
        temps.una_presa()
    monkeypatch.setattr("lsc.referencia.Referencia.nota",
                        lambda self, punts: SimpleNamespace(grups={}, molt_diferent=True))
    temps.una_presa()
    assert estudi.estat == Estat.DESADA and estudi.esperant_resposta  # no continua sola
    estudi.comenca_o_para(temps.ara)  # ESPAI: continua i la presa es queda
    assert estudi.estat == Estat.A_PUNT and estudi.fetes("SI") == 4
