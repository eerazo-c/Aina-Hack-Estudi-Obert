# Transcripció real en català amb tall per silencis, exportació WAV mono 16 kHz i glosari.

from pathlib import Path
import re
import tempfile

from pydub import AudioSegment
from pydub.silence import detect_nonsilent

from app.clients.aina import obtenir_client_aina, transcriure_fragment_aina

DURADA_MAXIMA_MS = 8 * 60 * 1000
SILENCI_MINIM_MS = 500
LLINDAR_SILENCI_PER_DEFECTE_DB = -40
# Per sota d'aquest nivell la veu no s'ha sentit prou bé: el segment es marca.
LLINDAR_DUBTE_AUDIO_DB = -38.0


def _calcular_llindar_silenci(audio: AudioSegment) -> float:
    """Calcula un llindar de silenci adaptat al volum mitjà de l'àudio."""
    if audio.dBFS == float("-inf"):
        return LLINDAR_SILENCI_PER_DEFECTE_DB
    return min(audio.dBFS - 16, -35)


def tallar_per_silencis(ruta_audio: str) -> list[dict]:
    """Divideix un fitxer d'àudio en fragments amb veu respectant el límit de 8 minuts."""
    try:
        audio = AudioSegment.from_file(ruta_audio)
    except Exception as error:
        # Un vídeo sense pista d'àudio fa fallar ffmpeg/pydub amb un IndexError poc clar.
        raise ValueError(
            "El fitxer no té cap pista d'àudio. Puja un vídeo amb so o grava la veu."
        ) from error
    if len(audio) == 0:
        return []

    llindar = _calcular_llindar_silenci(audio)
    intervals = detect_nonsilent(
        audio,
        min_silence_len=SILENCI_MINIM_MS,
        silence_thresh=llindar,
    )

    fragments: list[dict] = []
    for inici_ms, fi_ms in intervals:
        if fi_ms <= inici_ms:
            continue

        # Subdividim fragments continus llargs per evitar errors 400 (límit de 10 minuts a l'API).
        cursor_ms = inici_ms
        while cursor_ms < fi_ms:
            tall_fi_ms = min(cursor_ms + DURADA_MAXIMA_MS, fi_ms)
            fragments.append(
                {
                    "inici_ms": cursor_ms,
                    "fi_ms": tall_fi_ms,
                    "inici": round(cursor_ms / 1000.0, 2),
                    "fi": round(tall_fi_ms / 1000.0, 2),
                }
            )
            cursor_ms = tall_fi_ms

    return fragments


def aplicar_glossari(text: str, glossari: dict[str, str] | None) -> str:
    """Substitueix termes del glosari respectant límits de paraula sense distingir majúscules."""
    if not text or not glossari:
        return text

    resultat = text
    termes_ordenats = sorted(
        ((k.strip(), v) for k, v in glossari.items() if k and k.strip()),
        key=lambda parell: len(parell[0]),
        reverse=True,
    )
    for terme, substitucio in termes_ordenats:
        patro = re.compile(rf"\b{re.escape(terme)}\b", flags=re.IGNORECASE)
        resultat = patro.sub(lambda _coincidencia, rep=substitucio: rep, resultat)

    return resultat


def transcriure_audio(
    ruta_audio: str,
    glossari: dict[str, str] | None = None,
) -> dict:
    """Transcriu un àudio en català per fragments de silenci i aplica el glosari."""
    fragments = tallar_per_silencis(ruta_audio)
    if not fragments:
        return {"idioma": "ca", "segments": []}

    audio = AudioSegment.from_file(ruta_audio)
    client = obtenir_client_aina()
    segments: list[dict] = []

    with tempfile.TemporaryDirectory() as directori_temp:
        for idx, fragment in enumerate(fragments, start=1):
            tros = (
                audio[fragment["inici_ms"] : fragment["fi_ms"]]
                .set_frame_rate(16000)
                .set_channels(1)
            )
            ruta_wav = str(Path(directori_temp) / f"fragment_{idx}.wav")
            tros.export(ruta_wav, format="wav")

            text_brut = transcriure_fragment_aina(ruta_wav, client=client)
            text_net = aplicar_glossari(text_brut, glossari)

            # El dubte surt del so del fragment, no del text: l'editor ha de poder
            # assenyalar les frases que la persona haurà de revisar sí o sí.
            nivell = tros.dBFS
            dubte = None
            if not text_net:
                dubte = "soroll"
            elif nivell != float("-inf") and nivell < LLINDAR_DUBTE_AUDIO_DB:
                dubte = "audio_baix"

            segments.append(
                {
                    "id": idx,
                    "ordre": idx,
                    "inici": fragment["inici"],
                    "fi": fragment["fi"],
                    "text": text_net,
                    "dubte": dubte,
                    "editat": False,
                }
            )

    return {"idioma": "ca", "segments": segments}
