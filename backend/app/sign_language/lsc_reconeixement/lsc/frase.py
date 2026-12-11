"""Triar els signes amb un LLM i fer la frase en català.

El reconeixement dona, per a cada signe, els 3 més probables. Un signe sol pot
dubtar entre AIGUA i BEURE, però dins d'una frase («JO AIGUA BEURE») només una
combinació té sentit. Aquí es demana a un LLM (amb una API compatible amb la
d'OpenAI: /chat/completions) que triï, per a cada signe, una de les seves
candidates i que digui la frase en català.

Es configura amb variables d'entorn:
    LSC_LLM_URL     per defecte https://api.helmcode.com/v1 (l'API d'Aina del hackathon)
    LSC_LLM_MODEL   nom del model (si no n'hi ha, no s'envia)
    LSC_LLM_CLAU    la clau de l'API (sense clau no es crida el LLM)

Mai falla: sense clau, si el LLM no respon, o si respon una cosa que no és vàlida
(per exemple, tria una glosa que no era entre les candidates), es fa servir el
signe més probable de cada posició i la frase és None.
"""
import json
import os
import re
import urllib.request

URL_PER_DEFECTE = "https://api.helmcode.com/v1"
TEMPS_MAXIM_S = 20

INSTRUCCIONS = """Ets un intèrpret de llengua de signes catalana (LSC).
Rebràs una seqüència de signes reconeguts per un sistema automàtic. Per a cada posició
hi ha unes glosses candidates, de la més probable a la menys probable.
Tria UNA glosa per a cada posició, de manera que la seqüència tingui sentit, i escriu la
frase en català que expressa. Recorda que l'ordre de l'LSC no és el del català.
Respon NOMÉS amb un JSON així, sense cap altre text:
{"glosses": ["GLOSA1", "GLOSA2", ...], "frase": "La frase en català."}
La llista "glosses" ha de tenir exactament una glosa per posició, triada d'entre les seves candidates."""


def candidates(signes):
    """Les glosses candidates de cada signe (la triada i les alternatives), sense «?» ni repeticions."""
    resultat = []
    for signe in signes:
        glosses = [signe.get("glosa")] + [a.get("glosa") for a in signe.get("alternatives", [])]
        resultat.append(list(dict.fromkeys(g for g in glosses if g and g != "?")))
    return resultat


def sense_llm(signes):
    """La resposta de reserva: el més probable de cada signe, sense frase."""
    return {"glosses_corregides": [s.get("glosa") for s in signes], "frase": None, "font": "top1"}


def missatge_usuari(signes):
    linies = [f"{posicio + 1}. " + " | ".join(opcions or ["?"]) for posicio, opcions in enumerate(candidates(signes))]
    return "Signes reconeguts (candidates per posició):\n" + "\n".join(linies)


def validar(resposta, signes):
    """Llegeix el JSON del LLM i comprova que sigui correcte. Retorna (glosses, frase) o None."""
    trobat = re.search(r"\{.*\}", resposta or "", re.DOTALL)  # per si hi posa text al voltant
    if not trobat:
        return None
    try:
        dades = json.loads(trobat.group(0))
    except json.JSONDecodeError:
        return None
    glosses, frase = dades.get("glosses"), dades.get("frase")
    if not isinstance(glosses, list) or len(glosses) != len(signes) or not isinstance(frase, str):
        return None
    for glosa, opcions in zip(glosses, candidates(signes)):
        if glosa not in opcions:
            return None  # s'ha inventat una glosa: no ens en fiem
    return glosses, frase.strip()


def enviar(url, clau, model, missatges):
    """Crida /chat/completions i retorna el text de la resposta (llença una excepció si falla)."""
    cos = {"messages": missatges, "temperature": 0}
    if model:
        cos["model"] = model
    peticio = urllib.request.Request(
        url.rstrip("/") + "/chat/completions",
        data=json.dumps(cos).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {clau}"},
    )
    with urllib.request.urlopen(peticio, timeout=TEMPS_MAXIM_S) as resposta:
        return json.loads(resposta.read().decode("utf-8"))["choices"][0]["message"]["content"]


def triar_amb_llm(signes, url=None, model=None, clau=None):
    """signes: la llista "signes" del JSON de reconeixer() (glosa + alternatives de cadascun).

    Retorna {"glosses_corregides": [...], "frase": "..." o None, "font": "llm" | "top1"}.
    """
    url = url or os.environ.get("LSC_LLM_URL", URL_PER_DEFECTE)
    model = model or os.environ.get("LSC_LLM_MODEL")
    clau = clau or os.environ.get("LSC_LLM_CLAU")
    if not signes or not clau:
        return sense_llm(signes)
    missatges = [{"role": "system", "content": INSTRUCCIONS},
                 {"role": "user", "content": missatge_usuari(signes)}]
    try:
        valid = validar(enviar(url, clau, model, missatges), signes)
    except Exception:  # noqa: BLE001 (xarxa, clau incorrecta, resposta estranya...: sempre hi ha reserva)
        valid = None
    if valid is None:
        return sense_llm(signes)
    glosses, frase = valid
    return {"glosses_corregides": glosses, "frase": frase, "font": "llm"}
