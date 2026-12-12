# Client de veu (Matxa). És l'ÚNIC lloc que crida el servei de síntesi de veu.
# Configuració per entorn:
#   MATXA_URL              endpoint de síntesi (p. ex. https://el-servei/v1/audio/speech)
#   MATXA_CLAU             clau de l'API (si el servei en demana)
#   MATXA_MODEL            nom del model (si el servei en demana)
#   MATXA_VEU              veu per defecte; es pot concretar per variant amb MATXA_VEU_BALEAR…
#   MATXA_FORMAT           forma del cos: `openai` (per defecte) o `simple`
#   MATXA_URL_MULTIACCENT  endpoint per a balear/valencià/nord-occidental (Matxa local), opcional
#
# `openai`: POST {model, input, voice, response_format} -> bytes d'àudio (com l'API d'OpenAI).
# `simple`: POST {text, variant, voice} -> bytes d'àudio (per a un servei propi).
# Si el servei fa una altra cosa, només cal canviar `_construeix_peticio` aquí.

import os

import httpx

TEMPS_MAXIM_S = 60
FORMAT_AUDIO = "mp3"
FORMATS = ("openai", "simple")
MODEL_PER_DEFECTE = "matxa-tts-ca"
VEU_PER_DEFECTE = "0"
MISSATGE_SENSE_CONFIGURAR = (
    "La veu encara no està configurada: falten MATXA_URL i la clau (MATXA_CLAU o AINA_API_KEY)."
)


def _entorn(nom, per_defecte=""):
    return os.getenv(nom, per_defecte).strip()


def _clau() -> str:
    """Clau de l'API: MATXA_CLAU, o AINA_API_KEY/AI_API_KEY si no se n'ha posat cap."""
    return (_entorn("MATXA_CLAU") or _entorn("AINA_API_KEY") or _entorn("AI_API_KEY"))


def esta_configurat() -> bool:
    """True si hi ha endpoint de veu configurat."""
    return bool(_entorn("MATXA_URL"))


def _format() -> str:
    """Forma del cos de la petició: `openai` o `simple` (per defecte, `openai`)."""
    valor = _entorn("MATXA_FORMAT", "openai").lower()
    return valor if valor in FORMATS else "openai"


def _url(variant: str | None = None) -> str:
    """Endpoint a fer servir: el multiaccent per a les variants no centrals, si n'hi ha."""
    if variant and variant != "central":
        propi = _entorn("MATXA_URL_MULTIACCENT")
        if propi:
            return propi
    return _entorn("MATXA_URL")


def _construeix_peticio(text, veu, variant=None):
    """Cos de la petició de síntesi (aquí és on s'adapta el servei de Matxa)."""
    if _format() == "simple":
        cos = {"text": text}
        if variant:
            cos["variant"] = variant
        veu = veu or _entorn("MATXA_VEU")
        if veu:
            cos["voice"] = veu
        return cos

    cos = {
        "input": text,
        "voice": veu or _entorn("MATXA_VEU", VEU_PER_DEFECTE),
        "response_format": FORMAT_AUDIO,
        "model": _entorn("MATXA_MODEL", MODEL_PER_DEFECTE),
    }
    return cos


def sintetitza(text: str, veu: str | None = None, variant: str | None = None) -> bytes:
    """Retorna l'àudio (bytes) del text. Llança ValueError amb missatge en català."""
    text = (text or "").strip()
    if not text:
        raise ValueError("No hi ha text per llegir en veu alta.")
    if not esta_configurat():
        raise ValueError(MISSATGE_SENSE_CONFIGURAR)

    capçaleres = {"Accept": f"audio/{FORMAT_AUDIO}"}
    clau = _clau()
    if clau:
        capçaleres["Authorization"] = f"Bearer {clau}"

    try:
        resposta = httpx.post(
            _url(variant),
            json=_construeix_peticio(text, veu, variant),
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


def _main():
    """Prova ràpida del servei de veu:

    python -m app.clients.matxa "Bon dia" /app/data/prova.mp3 [--variant balear] [--veu 2]
    python -m app.clients.matxa --mostra-veus /app/data   (una mostra de cada veu 0-7)
    """
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Genera un àudio amb Matxa per provar l'endpoint.")
    parser.add_argument("text", nargs="?", default="Bon dia, això és una prova de veu.")
    parser.add_argument("sortida", nargs="?", default="/app/data/matxa.mp3")
    parser.add_argument("--variant", default=None)
    parser.add_argument("--veu", default=None)
    parser.add_argument("--mostra-veus", action="store_true",
                        help="desa una mostra de cada veu (0-7) per triar els dialectes")
    arguments = parser.parse_args()

    if arguments.mostra_veus:
        carpeta = Path(arguments.sortida)
        if carpeta.suffix:
            carpeta = carpeta.parent
        for veu in range(8):
            try:
                audio = sintetitza(arguments.text, str(veu))
            except ValueError as error:
                raise SystemExit(f"Veu {veu}: {error}") from error
            ruta = carpeta / f"veu_{veu}.mp3"
            ruta.write_bytes(audio)
            print(f"Desat {ruta} ({len(audio)} bytes)")
        return

    try:
        audio = sintetitza(arguments.text, arguments.veu, arguments.variant)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    with open(arguments.sortida, "wb") as fitxer:
        fitxer.write(audio)
    print(f"Desat {arguments.sortida} ({len(audio)} bytes)")


if __name__ == "__main__":
    _main()
