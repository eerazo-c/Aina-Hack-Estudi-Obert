"""Pas 4: ho ajunta tot. Vídeo en LSC -> diccionari (JSON) amb els signes reconeguts.

És el que ha de retornar l'endpoint de FastAPI.
"""
from . import config
from .classificador import Classificador
from .frase import triar_amb_llm
from .punts import extreure_punts, fps_del_video
from .segmentacio import segmentar


def reconeixer(ruta_video, classificador, llindar=config.LLINDAR_REVISAR, usar_llm=False):
    """Reconeix els signes d'un vídeo.

    Args:
        ruta_video:    vídeo amb una persona signant (mans abaixades entre signes).
        classificador: un Classificador o la ruta d'un model desat (.npz).
        llindar:       per sota d'aquesta confiança, el signe es marca per revisar.
        usar_llm:      True -> un LLM tria la combinació de signes més coherent i fa la frase
                       (afegeix "glosses_corregides" i "frase"; vegeu frase.py).
    """
    if not isinstance(classificador, Classificador):
        classificador = Classificador.carregar(classificador)

    fps = fps_del_video(ruta_video)
    punts, visibles = extreure_punts(ruta_video)

    signes = []
    for numero, (inici, fi) in enumerate(segmentar(punts, visibles, fps)):
        top, distancia = classificador.classificar(punts[inici:fi])
        (glosa, confianca), *alternatives = top
        signe = {
            "id": numero,
            "inici": round(inici / fps, 2),  # en segons
            "fi": round(fi / fps, 2),
            "glosa": glosa,                  # el signe més probable
            "confianca": confianca,          # de 0 a 1
            "revisar": confianca < llindar,  # True -> targeta «Quin signe és?»
            "alternatives": [{"glosa": g, "confianca": c} for g, c in alternatives],
        }
        if classificador.no_reconegut(distancia):
            # «No ho sé»: no s'assembla prou a cap signe de la llista. Els 3 més semblants, com a alternatives.
            signe.update(glosa="?", confianca=0.0, revisar=True, motiu="no reconegut",
                         alternatives=[{"glosa": g, "confianca": c} for g, c in top])
        elif signe["revisar"]:
            signe["motiu"] = "confiança baixa"
        signes.append(signe)

    resultat = {
        "video": str(ruta_video),
        "durada": round(len(punts) / fps, 2),
        # Part del vídeo on es veuen les mans. Si és baixa (< 0,3): avís de llum o enquadrament.
        "mans_visibles": round(float(visibles.mean()), 2) if len(visibles) else 0.0,
        # Totes les glosses seguides: és el que s'envia al LLM d'Aina per fer la frase en català.
        "glosses": " ".join(s["glosa"] for s in signes),
        "signes": signes,
    }
    if usar_llm:
        triat = triar_amb_llm(signes)
        resultat["glosses_corregides"] = " ".join(g or "?" for g in triat["glosses_corregides"])
        resultat["frase"] = triat["frase"]
    return resultat
