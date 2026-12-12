# Client de veu (Matxa). És l'ÚNIC lloc que crida el servei de síntesi de veu.
# Configuració per entorn:
#   MATXA_URL    endpoint de síntesi (p. ex. https://el-servei/v1/audio/speech)
#   MATXA_CLAU   clau de l'API (si el servei en demana)
#   MATXA_MODEL  nom del model (si el servei en demana)
#   MATXA_VEU    veu per defecte; es pot concretar per variant amb MATXA_VEU_BALEAR…
#
# El servei s'espera compatible amb l'API d'OpenAI: POST amb {model, input, voice,
# response_format} que retorna els bytes d'àudio. Si el servei de Matxa fa servir
# una altra forma, només cal canviar `_construeix_peticio` aquí.

import os

import httpx

TEMPS_MAXIM_S = 60
FORMAT_AUDIO = "mp3"
MISSATGE_SENSE_CONFIGURAR = (
    "La veu encara no està configurada: falten MATXA_URL i (si cal) MATXA_CLAU a l'entorn."
)


def _entorn(nom, per_defecte=""):
    return os.getenv(nom, per_defecte).strip()


def esta_configurat() -> bool:
    """True si hi ha endpoint de veu configurat."""
    return bool(_entorn("MATXA_URL"))


def _construeix_peticio(text, veu):
    """Cos de la petició de síntesi (aquí és on s'adapta el servei de Matxa)."""
    cos = {
        "input": text,
        "voice": veu or _entorn("MATXA_VEU", "central"),
        "response_format": FORMAT_AUDIO,
    }
    model = _entorn("MATXA_MODEL")
    if model:
        cos["model"] = model
    return cos


def sintetitza(text: str, veu: str | None = None) -> bytes:
    """Retorna l'àudio (bytes) del text. Llança ValueError amb missatge en català."""
    text = (text or "").strip()
    if not text:
        raise ValueError("No hi ha text per llegir en veu alta.")
    if not esta_configurat():
        raise ValueError(MISSATGE_SENSE_CONFIGURAR)

    capçaleres = {"Accept": f"audio/{FORMAT_AUDIO}"}
    clau = _entorn("MATXA_CLAU")
    if clau:
        capçaleres["Authorization"] = f"Bearer {clau}"

    try:
        resposta = httpx.post(
            _entorn("MATXA_URL"),
            json=_construeix_peticio(text, veu),
            headers=capçaleres,
            timeout=TEMPS_MAXIM_S,
        )
    except httpx.HTTPError as error:
        raise ValueError(f"No s'ha pogut contactar amb el servei de veu: {error}") from error

    if resposta.status_code >= 400:
        raise ValueError(
            f"El servei de veu ha respost amb un error {resposta.status_code}."
        )
    if not resposta.content:
        raise ValueError("El servei de veu ha tornat un àudio buit.")
    return resposta.content
