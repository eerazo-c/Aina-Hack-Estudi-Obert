# Client únic per a les crides als models d'AINA mitjançant l'API compatible amb OpenAI.

import os

from openai import OpenAI

URL_BASE_AINA = "https://hackathon-api.applied-intelligence.bsc.es/v1"
MODEL_TRANSCRIPCIO = "whisper-large-v3-ca"
TEMPS_ESPERA_S = 180
REINTENTS_MAXIMS = 3


def obtenir_client_aina() -> OpenAI:
    """Crea i retorna un client OpenAI configurat per a l'API d'AINA."""
    clau_aina = os.environ.get("AINA_API_KEY", "").strip()
    if not clau_aina:
        raise RuntimeError("Falta la variable d'entorn AINA_API_KEY per cridar l'API d'AINA.")

    return OpenAI(
        base_url=URL_BASE_AINA,
        api_key=clau_aina,
        timeout=TEMPS_ESPERA_S,
        max_retries=REINTENTS_MAXIMS,
    )


def transcriure_fragment_aina(ruta_wav: str, client: OpenAI | None = None) -> str:
    """Envia un fragment WAV al model whisper-large-v3-ca i en retorna el text."""
    client_actiu = client or obtenir_client_aina()
    with open(ruta_wav, "rb") as fitxer_audio:
        resposta = client_actiu.audio.transcriptions.create(
            model=MODEL_TRANSCRIPCIO,
            file=fitxer_audio,
            language="ca",
        )
    return (resposta.text or "").strip()
