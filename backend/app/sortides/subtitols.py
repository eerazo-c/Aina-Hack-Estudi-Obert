# Genera els subtítols del projecte en .srt i .vtt a partir dels segments.
# El text llarg es parteix en blocs de com a màxim dues línies i el temps del
# segment es reparteix entre els blocs (com demana la norma UNE 153010).

import re
import textwrap

MAX_CARACTERS_LINIA = 37
MAX_LINIES_BLOC = 2

# Llargada màxima d'una línia abans de partir-la en dues (parteix_en_dues_linies).
MAXIM_CARACTERS_LINIA = 42


def formata_temps(segons: float, separador: str = ",") -> str:
    """Segons -> HH:MM:SS,mmm (SRT) o HH:MM:SS.mmm (VTT)."""
    total_ms = max(0, int(round(float(segons or 0.0) * 1000)))
    hores, resta = divmod(total_ms, 3_600_000)
    minuts, resta = divmod(resta, 60_000)
    segs, milisegons = divmod(resta, 1_000)
    return f"{hores:02d}:{minuts:02d}:{segs:02d}{separador}{milisegons:03d}"


def parteix_en_dues_linies(text: str, maxim: int = MAXIM_CARACTERS_LINIA) -> str:
    """Parteix un text llarg en dues línies pel punt més proper al mig.

    Si no hi ha cap espai, es deixa tal qual: és millor una línia llarga que
    tallar una paraula.
    """
    text = " ".join((text or "").split())
    if len(text) <= maxim:
        return text
    mig = len(text) // 2
    abans = text.rfind(" ", 0, mig)
    despres = text.find(" ", mig)
    candidats = [tall for tall in (abans, despres) if tall != -1]
    if not candidats:
        return text
    tall = min(candidats, key=lambda posicio: abs(posicio - mig))
    return f"{text[:tall].strip()}\n{text[tall:].strip()}"


def dividir_text_subtitols(text: str, max_caracters_linia: int = MAX_CARACTERS_LINIA,
                           max_linies: int = MAX_LINIES_BLOC) -> list[str]:
    """Neteja el text, l'embolcalla per paraules i l'agrupa en blocs de com a màxim 2 línies."""
    text_net = re.sub(r"\s+", " ", (text or "")).strip()
    if not text_net:
        return []
    # Una paraula sense espais que no cap a la línia es talla: el bloc no pot
    # superar mai el màxim de caràcters que demana la norma.
    linies = textwrap.wrap(text_net, width=max_caracters_linia, break_long_words=True,
                           break_on_hyphens=True)
    return ["\n".join(linies[i:i + max_linies]) for i in range(0, len(linies), max_linies)]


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


def _extreure_segments(resultat_json: dict | list) -> list[dict]:
    """Extreu la llista de segments tant si ve embolicada en un dict com en llista directa."""
    if isinstance(resultat_json, dict):
        return resultat_json.get("segments", [])
    if isinstance(resultat_json, list):
        return resultat_json
    return []


def genera_srt(segments: list[dict]) -> str:
    """Genera el contingut complet d'un fitxer de subtítols en format SRT."""
    sortida: list[str] = []
    for bloc in normalitzar_blocs_subtitols(_extreure_segments(segments)):
        inici = formata_temps(bloc["inici"], ",")
        fi = formata_temps(bloc["fi"], ",")
        sortida.append(f"{bloc['ordre']}\n{inici} --> {fi}\n{bloc['text']}")
    return "\n\n".join(sortida) + ("\n" if sortida else "")


def _escapa_vtt(text: str) -> str:
    """El WebVTT interpreta `<` com a etiquetes: el text de l'usuari s'ha d'escapar."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def genera_vtt(segments: list[dict]) -> str:
    """Genera el contingut complet d'un fitxer de subtítols en format WebVTT."""
    sortida: list[str] = []
    for bloc in normalitzar_blocs_subtitols(_extreure_segments(segments)):
        inici = formata_temps(bloc["inici"], ".")
        fi = formata_temps(bloc["fi"], ".")
        sortida.append(f"{inici} --> {fi}\n{_escapa_vtt(bloc['text'])}")

    if not sortida:
        return "WEBVTT\n\n"
    return "WEBVTT\n\n" + "\n\n".join(sortida) + "\n"


# Noms que fan servir les eines i les proves antigues.
generar_srt = genera_srt
generar_vtt = genera_vtt
_formatar_temps = formata_temps
