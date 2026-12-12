# Client de l'API d'Aina: ÚNIC lloc que crida els models de text (xat) d'Aina.
# La veu té el seu propi client (clients/matxa.py) perquè pot apuntar a un Matxa local.
#
# Configuració per entorn:
#   AINA_URL          base de l'API (per defecte, la del hackató)
#   AINA_API_KEY      clau (o MATXA_CLAU / AI_API_KEY com a alternativa)
#   AINA_MODEL_CLAR   model per a la lectura fàcil (per defecte, gemma4)

import os

import httpx

URL_PER_DEFECTE = "https://hackathon-api.applied-intelligence.bsc.es/v1"
MODEL_CLAR_PER_DEFECTE = "qwen3.6"
# Els models generatius de l'API raonen abans de respondre (camp `reasoning_content`):
# amb pocs tokens es queden a mitges i tornen `content: null` amb `finish_reason=length`.
MAX_TOKENS_PER_DEFECTE = 2500
TEMPS_MAXIM_S = 120
MISSATGE_SENSE_CLAU = "L'API d'Aina no està configurada: falta AINA_API_KEY a l'entorn."


def _entorn(nom, per_defecte=""):
    return os.getenv(nom, per_defecte).strip()


def url_base() -> str:
    return (_entorn("AINA_URL") or URL_PER_DEFECTE).rstrip("/")


def clau() -> str:
    """Clau de l'API: AINA_API_KEY, o MATXA_CLAU / AI_API_KEY si no n'hi ha."""
    return (_entorn("AINA_API_KEY") or _entorn("MATXA_CLAU") or _entorn("AI_API_KEY"))


def esta_configurat() -> bool:
    return bool(clau())


def chat(missatges, model=None, temperatura=0.1, max_tokens=MAX_TOKENS_PER_DEFECTE) -> str:
    """Retorna el text de resposta del model. Llança ValueError en català si falla."""
    if not esta_configurat():
        raise ValueError(MISSATGE_SENSE_CLAU)

    cos = {
        "model": model or _entorn("AINA_MODEL_CLAR", MODEL_CLAR_PER_DEFECTE),
        "messages": missatges,
        "temperature": temperatura,
        "max_tokens": max_tokens,
    }
    try:
        resposta = httpx.post(
            f"{url_base()}/chat/completions",
            json=cos,
            headers={"Authorization": f"Bearer {clau()}"},
            timeout=TEMPS_MAXIM_S,
        )
    except httpx.HTTPError as error:
        raise ValueError(f"No s'ha pogut contactar amb l'API d'Aina: {error}") from error

    if resposta.status_code >= 400:
        raise ValueError(f"L'API d'Aina ha respost amb un error {resposta.status_code}.")

    try:
        return (resposta.json()["choices"][0]["message"]["content"] or "").strip()
    except (KeyError, IndexError, ValueError) as error:
        raise ValueError("L'API d'Aina ha tornat una resposta que no s'entén.") from error
