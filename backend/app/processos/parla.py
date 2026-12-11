# Stub del mode "Parla": retorna segments fixos per a la demo "Pa de pagès".
# Reemplazar amb el pipeline real quan funcioni end-to-end.

from datetime import datetime, timezone

SEGMENTS_DEMO = [
    {
        "inici": 0.00,
        "fi": 4.50,
        "text": "Benvinguts i benvingudes a aquest programa.",
        "dubte": None,
    },
    {
        "inici": 4.50,
        "fi": 9.20,
        "text": "Avui parlarem del pa de pagès, un producte tradicional català.",
        "dubte": None,
    },
    {
        "inici": 9.20,
        "fi": 14.80,
        "text": "El pa de pagès es fa amb massa mare i es cou al forn de llenya.",
        "dubte": None,
    },
    {
        "inici": 14.80,
        "fi": 19.00,
        "text": "Aquest mètode de coccion li dona un sabor únic.",
        "dubte": "confianca_baixa",
    },
    {
        "inici": 19.00,
        "fi": 23.50,
        "text": "Els pagesos el fabricen des de fa generacions.",
        "dubte": None,
    },
]


def processar_parla(id_projecte: str) -> list[dict]:
    """
    Processa un projecte en mode 'parla'.
    Retorna la llista de segments amb els camps necessaris.
    """
    from .. import dades

    segments: list[dict] = []
    for ordre, d in enumerate(SEGMENTS_DEMO, start=1):
        seg = dades.crear_segment(
            id_projecte,
            ordre=ordre,
            inici=d["inici"],
            fi=d["fi"],
            text=d["text"],
            dubte=d["dubte"],
        )
        segments.append(seg)
    return segments