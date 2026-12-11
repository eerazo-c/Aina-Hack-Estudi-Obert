"""Carrega l'àlbum DTW local i adapta les seves prediccions al model de segments de PONT."""
import json
from pathlib import Path

from .configuracio import LLINDAR_CONFIANCA, RUTA_MODELS
from .lsc_reconeixement.lsc.classificador import Classificador
from .lsc_reconeixement.lsc.reconeixement import reconeixer as reconeixer_video


class ReconeixedorLSC:
    def __init__(self, ruta_models=RUTA_MODELS, ruta_vocabulari=None, llindar=LLINDAR_CONFIANCA):
        self.ruta_models = Path(ruta_models)
        ruta_model = self.ruta_models / "model_lsc.npz"
        ruta_vocabulari = Path(ruta_vocabulari) if ruta_vocabulari else self.ruta_models / "vocabulari.json"
        if not ruta_model.exists() or not ruta_vocabulari.exists():
            raise FileNotFoundError("El model LSC encara no està entrenat. Afegeix gravacions i executa l'entrenament.")
        self.classificador = Classificador.carregar(ruta_model)
        self.vocabulari = json.loads(ruta_vocabulari.read_text(encoding="utf-8"))
        self.llindar = llindar

    def prediu_video(self, ruta_video):
        """Segmenta el clip, reconoce cada signo y devuelve el contrato de segmentos de PONT."""
        resultat = reconeixer_video(ruta_video, self.classificador, llindar=self.llindar, usar_llm=False)
        return adapta_resultat(resultat, self.vocabulari)


def adapta_resultat(resultat, vocabulari):
    """Adapta la sortida del motor DTW als camps de segments i signes de PONT."""
    segments = []
    for signe in resultat["signes"]:
        identificador = signe["glosa"] if signe["glosa"] != "?" else None
        alternatives = [
            {"glosa": opcio["glosa"], "confianca": opcio["confianca"]}
            for opcio in signe.get("alternatives", [])
        ]
        text = vocabulari.get(identificador) if identificador else None
        dubte = "confianca_baixa" if signe["revisar"] else None
        signe_pont = {
            "glosa": signe["glosa"],
            "confianca": signe["confianca"],
            "revisar": signe["revisar"],
            "motiu": "confianca_baixa" if signe.get("motiu") else None,
            "alternatives": alternatives,
            "triat": None,
        }
        segments.append({
            "inici": signe["inici"],
            "fi": signe["fi"],
            "text": text or "",
            "dubte": dubte,
            "signes": [signe_pont],
            "signe_id": identificador,
            "text_catala": text,
            "confianca": signe["confianca"],
            "estat": "no_reconegut" if signe["glosa"] == "?" else "revisar" if signe["revisar"] else "reconegut",
        })
    if not segments:
        estat = "sense_signes"
    elif any(segment["estat"] != "reconegut" for segment in segments):
        estat = "revisar"
    else:
        estat = "reconegut"
    return {
        "estat": estat,
        "durada": resultat["durada"],
        "mans_visibles": resultat["mans_visibles"],
        "segments": segments,
    }
