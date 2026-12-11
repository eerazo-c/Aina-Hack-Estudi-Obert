# Genera els subtítols del projecte en .srt i .vtt a partir dels segments.
# Els temps surten de cada segment (segons amb 2 decimals) i el text s'ajusta
# a dues línies com demana la norma UNE 153010.

# Llargada màxima d'una línia de subtítol abans de partir-la en dues.
MAXIM_CARACTERS_LINIA = 42


def formata_temps(segons: float, separador: str = ",") -> str:
    """Segons -> HH:MM:SS,mmm (SRT) o HH:MM:SS.mmm (VTT)."""
    total = int(round(max(float(segons or 0.0), 0.0) * 1000))
    hores, resta = divmod(total, 3_600_000)
    minuts, resta = divmod(resta, 60_000)
    segs, mils = divmod(resta, 1000)
    return f"{hores:02d}:{minuts:02d}:{segs:02d}{separador}{mils:03d}"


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


def _segments_amb_text(segments) -> list[dict]:
    """Segments que tenen text (un subtítol buit no s'emet)."""
    return [segment for segment in segments if (segment.get("text") or "").strip()]


def genera_srt(segments) -> str:
    """Retorna el contingut del fitxer .srt."""
    blocs = []
    for numero, segment in enumerate(_segments_amb_text(segments), start=1):
        inici = formata_temps(segment.get("inici"), separador=",")
        fi = formata_temps(segment.get("fi"), separador=",")
        text = parteix_en_dues_linies(segment.get("text"))
        blocs.append(f"{numero}\n{inici} --> {fi}\n{text}\n")
    return "\n".join(blocs)


def _escapa_vtt(text: str) -> str:
    """El WebVTT interpreta `<` com a etiquetes: el text de l'usuari s'ha d'escapar."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def genera_vtt(segments) -> str:
    """Retorna el contingut del fitxer .vtt (el que reprodueix el navegador)."""
    blocs = ["WEBVTT\n"]
    for segment in _segments_amb_text(segments):
        inici = formata_temps(segment.get("inici"), separador=".")
        fi = formata_temps(segment.get("fi"), separador=".")
        text = _escapa_vtt(parteix_en_dues_linies(segment.get("text")))
        blocs.append(f"{inici} --> {fi}\n{text}\n")
    return "\n".join(blocs)
