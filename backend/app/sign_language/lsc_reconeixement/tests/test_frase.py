"""Proves de la tria amb el LLM, amb un LLM simulat (no surt res a internet)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config, frase, reconeixement
from lsc.album import Album
from sintetics import signe_sintetic

SIGNES = [
    {"glosa": "JO", "alternatives": [{"glosa": "TU"}, {"glosa": "ELL"}]},
    {"glosa": "BEURE", "alternatives": [{"glosa": "AIGUA"}, {"glosa": "CAFE"}]},
    {"glosa": "?", "alternatives": [{"glosa": "VOLER"}, {"glosa": "PODER"}, {"glosa": "FER"}]},
]


def llm_simulat(monkeypatch, resposta):
    """Substitueix la crida a l'API: apunta què s'hi envia i retorna `resposta`."""
    enviats = []

    def enviar(url, clau, model, missatges):
        enviats.append((url, clau, model, missatges))
        if isinstance(resposta, Exception):
            raise resposta
        return resposta

    monkeypatch.setattr(frase, "enviar", enviar)
    return enviats


def test_sense_clau_dona_el_top1_i_no_crida_res(monkeypatch):
    monkeypatch.delenv("LSC_LLM_CLAU", raising=False)
    enviats = llm_simulat(monkeypatch, "no s'hauria de cridar")
    resultat = frase.triar_amb_llm(SIGNES)
    assert resultat == {"glosses_corregides": ["JO", "BEURE", "?"], "frase": None, "font": "top1"}
    assert enviats == []


def test_el_llm_tria_entre_les_candidates(monkeypatch):
    resposta = 'Aquí ho tens: {"glosses": ["JO", "AIGUA", "VOLER"], "frase": "Vull aigua."}'
    enviats = llm_simulat(monkeypatch, resposta)
    resultat = frase.triar_amb_llm(SIGNES, clau="prova", model="model-prova")
    assert resultat == {"glosses_corregides": ["JO", "AIGUA", "VOLER"], "frase": "Vull aigua.", "font": "llm"}
    url, clau, model, missatges = enviats[0]
    assert url == frase.URL_PER_DEFECTE and clau == "prova" and model == "model-prova"
    assert "2. BEURE | AIGUA | CAFE" in missatges[1]["content"]
    assert "3. VOLER | PODER | FER" in missatges[1]["content"]  # el «?» no és candidat


def test_respostes_no_valides_tornen_al_top1(monkeypatch):
    dolentes = [
        '{"glosses": ["JO", "CERVESA", "VOLER"], "frase": "Vull cervesa."}',  # CERVESA no era candidata
        '{"glosses": ["JO", "AIGUA"], "frase": "Aigua."}',                     # en falta una
        "no és JSON",
        '{"glosses": ["JO", "AIGUA", "VOLER"]}',                               # sense frase
        ConnectionError("sense xarxa"),
    ]
    for resposta in dolentes:
        llm_simulat(monkeypatch, resposta)
        assert frase.triar_amb_llm(SIGNES, clau="prova")["font"] == "top1"


def test_la_configuracio_ve_de_l_entorn(monkeypatch):
    monkeypatch.setenv("LSC_LLM_URL", "https://exemple.cat/v1")
    monkeypatch.setenv("LSC_LLM_CLAU", "clau-entorn")
    enviats = llm_simulat(monkeypatch, '{"glosses": ["JO", "BEURE", "FER"], "frase": "Jo bec."}')
    frase.triar_amb_llm(SIGNES)
    assert enviats[0][:2] == ("https://exemple.cat/v1", "clau-entorn")


def test_la_peticio_es_compatible_amb_openai(monkeypatch):
    capturat = {}

    class Resposta:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self):
            return json.dumps({"choices": [{"message": {"content": "hola"}}]}).encode()

    def urlopen(peticio, timeout):
        capturat["url"], capturat["cos"] = peticio.full_url, json.loads(peticio.data)
        capturat["autoritzacio"] = peticio.get_header("Authorization")
        return Resposta()

    monkeypatch.setattr(frase.urllib.request, "urlopen", urlopen)
    assert frase.enviar("https://api.exemple.cat/v1/", "secreta", None, [{"role": "user", "content": "x"}]) == "hola"
    assert capturat["url"] == "https://api.exemple.cat/v1/chat/completions"
    assert capturat["autoritzacio"] == "Bearer secreta" and "model" not in capturat["cos"]


def test_reconeixer_amb_llm(carpeta_album, monkeypatch):
    repos = np.zeros((20, config.MIDA_FOTOGRAMA), np.float32)
    repos[:, 1] = 2.5
    punts = np.concatenate([repos, signe_sintetic("NO", 30, persona=8), repos])
    monkeypatch.setattr(reconeixement, "extreure_punts", lambda ruta: (punts, np.ones(len(punts), bool)))
    monkeypatch.setattr(reconeixement, "fps_del_video", lambda ruta: 30)
    llm_simulat(monkeypatch, '{"glosses": ["NO"], "frase": "No."}')
    monkeypatch.setenv("LSC_LLM_CLAU", "prova")
    classificador = Album.des_de_carpeta(carpeta_album).classificador()
    resultat = reconeixement.reconeixer("video.mp4", classificador, usar_llm=True)
    assert resultat["glosses_corregides"] == "NO" and resultat["frase"] == "No."
    assert "frase" not in reconeixement.reconeixer("video.mp4", classificador)
