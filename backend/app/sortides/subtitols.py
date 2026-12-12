# Generació i exportació de subtítols en formats SRT i VTT amb límits de línies i caràcters.

import re
import textwrap

MAX_CARACTERS_LINIA = 37
MAX_LINIES_BLOC = 2


def dividir_text_subtitols(
    text: str,
    max_caracters_linia: int = MAX_CARACTERS_LINIA,
    max_linies: int = MAX_LINIES_BLOC,
) -> list[str]:
    """Neteja el text, l'embolcalla per paraules i l'agrupa en blocs de com a màxim 2 línies."""
    text_net = re.sub(r"\s+", " ", (text or "")).strip()
    if not text_net:
        return []

    linies = textwrap.wrap(
        text_net,
        width=max_caracters_linia,
        break_long_words=True,
        break_on_hyphens=True,
    )

    return [
        "\n".join(linies[i : i + max_linies])
        for i in range(0, len(linies), max_linies)
    ]


def normalitzar_blocs_subtitols(segments: list[dict]) -> list[dict]:
    """Transforma segments en blocs de subtítols amb temps continus i monotònics."""
    blocs_totals: list[dict] = []
    cursor_anterior = 0.0

    for segment in segments:
        inici = float(segment.get("inici", segment.get("start", 0.0)))
        fi = float(segment.get("fi", segment.get("end", inici)))
        inici = max(inici, cursor_anterior)
        fi = max(fi, inici)

        blocs_text = dividir_text_subtitols(segment.get("text", ""))
        if not blocs_text:
            continue

        pesos = [max(len(bloc.replace("\n", " ")), 1) for bloc in blocs_text]
        total_pes = sum(pesos)
        durada = fi - inici
        pes_acumulat = 0
        cursor_bloc = inici

        for idx, (bloc_text, pes) in enumerate(zip(blocs_text, pesos)):
            pes_acumulat += pes
            if idx == len(blocs_text) - 1:
                fi_bloc = fi
            else:
                fi_bloc = round(inici + durada * (pes_acumulat / total_pes), 3)
                fi_bloc = max(fi_bloc, cursor_bloc)

            blocs_totals.append(
                {
                    "ordre": len(blocs_totals) + 1,
                    "inici": round(cursor_bloc, 3),
                    "fi": round(fi_bloc, 3),
                    "text": bloc_text,
                }
            )
            cursor_bloc = fi_bloc

        cursor_anterior = fi

    return blocs_totals


def _formatar_temps(segons: float, separador_ms: str) -> str:
    """Formata un temps en segons a HH:MM:SS,mmm o HH:MM:SS.mmm."""
    total_ms = max(0, int(round(segons * 1000)))
    hores, resta = divmod(total_ms, 3_600_000)
    minuts, resta = divmod(resta, 60_000)
    segs, milisegons = divmod(resta, 1_000)
    return f"{hores:02d}:{minuts:02d}:{segs:02d}{separador_ms}{milisegons:03d}"


def _extreure_segments(resultat_json: dict | list) -> list[dict]:
    """Extreu la llista de segments tant si ve embolicada en un dict com en llista directa."""
    if isinstance(resultat_json, dict):
        return resultat_json.get("segments", [])
    if isinstance(resultat_json, list):
        return resultat_json
    return []


def generar_srt(resultat_json: dict | list) -> str:
    """Genera el contingut complet d'un fitxer de subtítols en format SRT."""
    blocs = normalitzar_blocs_subtitols(_extreure_segments(resultat_json))
    sortida: list[str] = []

    for bloc in blocs:
        inici_str = _formatar_temps(bloc["inici"], ",")
        fi_str = _formatar_temps(bloc["fi"], ",")
        sortida.append(f"{bloc['ordre']}\n{inici_str} --> {fi_str}\n{bloc['text']}")

    return "\n\n".join(sortida) + ("\n" if sortida else "")


def generar_vtt(resultat_json: dict | list) -> str:
    """Genera el contingut complet d'un fitxer de subtítols en format WebVTT."""
    blocs = normalitzar_blocs_subtitols(_extreure_segments(resultat_json))
    sortida: list[str] = []

    for bloc in blocs:
        inici_str = _formatar_temps(bloc["inici"], ".")
        fi_str = _formatar_temps(bloc["fi"], ".")
        sortida.append(f"{inici_str} --> {fi_str}\n{bloc['text']}")

    if not sortida:
        return "WEBVTT\n\n"
    return "WEBVTT\n\n" + "\n\n".join(sortida) + "\n"
