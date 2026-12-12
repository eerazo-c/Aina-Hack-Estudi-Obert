# Informe d'accessibilitat (F11): indicadors calculats dels segments i de les
# sortides publicades, i els arranjaments que el sistema pot fer sol (generar
# subtítols, veu o lectura fàcil). El que necessita una persona es marca com a
# no arreglable: el botó no ha de prometre el que no pot fer.

from app.dades import IndicadorInforme, Segment, Sortida, segment_a_diccionari
from app.sortides import publica_projecte

# UNE 153010: velocitat de lectura còmoda i dues línies de 42 caràcters.
MAXIM_CPS = 17.0
MAXIM_CARACTERS = 84
MAXIM_PARAULES_FRASE = 12

NOMS = {
    "subtitols": "Subtítols per a persones sordes",
    "velocitat": "Velocitat de lectura",
    "llargada": "Llargada de línia",
    "dubtes": "Dubtes revisats",
    "audio": "Versió en àudio",
    "facil": "Lectura fàcil",
    "clar": "Llenguatge clar",
}

# El que podem generar sols quan es prem «Arregla-ho».
ARRANGEMENTS = {
    "subtitols": ["srt", "vtt"],
    "audio": ["audio"],
    "facil": ["lectura_facil"],
}


def _segments(bd, projecte_id: str) -> list[Segment]:
    return (bd.query(Segment).filter(Segment.projecte_id == projecte_id)
            .order_by(Segment.ordre).all())


def _te_sortida(bd, projecte_id: str, tipus: str) -> bool:
    return (bd.query(Sortida).filter(Sortida.projecte_id == projecte_id)
            .filter(Sortida.tipus == tipus).first()) is not None


def _cps(segment: Segment) -> float:
    """Caràcters per segon del segment (0 si no té durada)."""
    durada = max(float(segment.fi) - float(segment.inici), 0.0)
    return len(segment.text or "") / durada if durada > 0 else 0.0


def calcula_indicadors(bd, projecte_id: str) -> list[dict]:
    """Retorna els indicadors de l'informe, calculats de les dades del projecte."""
    segments = _segments(bd, projecte_id)
    amb_text = [s for s in segments if (s.text or "").strip()]
    sense_text = len(segments) - len(amb_text)
    cps_maxim = round(max((_cps(s) for s in amb_text), default=0.0), 1)
    caracters_maxim = max((len(s.text or "") for s in amb_text), default=0)
    dubtes = sum(1 for s in segments if s.dubte or not (s.text or "").strip())
    te_veu = _te_sortida(bd, projecte_id, "audio")
    te_facil = _te_sortida(bd, projecte_id, "lectura_facil")
    te_subtitols = _te_sortida(bd, projecte_id, "srt") and _te_sortida(bd, projecte_id, "vtt")
    curtes = sum(1 for s in amb_text if len((s.text or "").split()) <= MAXIM_PARAULES_FRASE)
    part_curtes = round(curtes / len(amb_text), 3) if amb_text else 0.0

    files = [
        {
            "indicador": "subtitols",
            "abans": 1.0 if te_subtitols else 0.0,
            "arreglable": True,
            "correcte": te_subtitols,
            "valor": "Correcte" if te_subtitols else "Falta generar els subtítols",
        },
        {
            "indicador": "velocitat",
            "abans": cps_maxim,
            "arreglable": False,
            "correcte": cps_maxim <= MAXIM_CPS,
            "valor": ("Correcte" if cps_maxim <= MAXIM_CPS
                      else f"Revisa · {cps_maxim:.0f} caràcters per segon"),
        },
        {
            "indicador": "llargada",
            "abans": float(caracters_maxim),
            "arreglable": False,
            "correcte": caracters_maxim <= MAXIM_CARACTERS,
            "valor": ("Correcte" if caracters_maxim <= MAXIM_CARACTERS
                      else f"Revisa · fins a {caracters_maxim} caràcters"),
        },
        {
            "indicador": "dubtes",
            "abans": float(dubtes),
            "arreglable": False,
            "correcte": dubtes == 0,
            "valor": "Correcte" if dubtes == 0 else f"Revisa · {dubtes}",
        },
        {
            "indicador": "audio",
            "abans": 1.0 if te_veu else 0.0,
            "arreglable": True,
            "correcte": te_veu,
            "valor": "Correcte" if te_veu else "Falta la veu",
        },
        {
            "indicador": "facil",
            "abans": 1.0 if te_facil else 0.0,
            "arreglable": True,
            "correcte": te_facil,
            "valor": "Correcte" if te_facil else "Falta la lectura fàcil",
        },
        {
            "indicador": "clar",
            "abans": part_curtes,
            "arreglable": False,
            "correcte": part_curtes >= 0.7,
            "valor": f"Clar · {round(part_curtes * 100)}%",
        },
    ]
    for fila in files:
        fila["nom"] = NOMS[fila["indicador"]]
        fila["estat"] = "correcte" if fila["correcte"] else "revisa"
    return files


def desa_indicadors(bd, projecte_id: str, indicadors: list[dict]) -> None:
    """Substitueix les files de l'informe per les que s'han calculat ara."""
    for anterior in bd.query(IndicadorInforme).filter(IndicadorInforme.projecte_id == projecte_id):
        bd.delete(anterior)
    bd.flush()
    for indicador in indicadors:
        bd.add(IndicadorInforme(
            projecte_id=projecte_id,
            indicador=indicador["indicador"],
            abans=indicador["abans"],
            arreglable=1 if indicador["arreglable"] else 0,
        ))
    bd.commit()


def informe(bd, projecte_id: str) -> list[dict]:
    """Calcula els indicadors i els desa: l'informe sempre és actual."""
    indicadors = calcula_indicadors(bd, projecte_id)
    desa_indicadors(bd, projecte_id, indicadors)
    return indicadors


def arregla_indicador(bd, projecte, indicador: str, variant=None, veu=None) -> dict:
    """Genera la sortida que falta per arreglar l'indicador i el torna calculat."""
    if indicador not in NOMS:
        raise ValueError("Aquest indicador no existeix.")
    if indicador not in ARRANGEMENTS:
        raise ValueError("Aquest indicador no es pot arreglar sol: cal revisar-lo a mà.")

    segments = [segment_a_diccionari(segment) for segment in _segments(bd, projecte.id)]
    generades, _pendents = publica_projecte(bd, projecte, segments,
                                            ARRANGEMENTS[indicador], variant, veu)
    if not set(generades) - {"pagina_oberta"}:
        raise ValueError("No s'ha pogut generar el que cal per arreglar-ho.")

    nou = next(fila for fila in calcula_indicadors(bd, projecte.id)
               if fila["indicador"] == indicador)
    bd.query(IndicadorInforme).filter(
        IndicadorInforme.projecte_id == projecte.id,
        IndicadorInforme.indicador == indicador,
    ).update({"despres": nou["abans"], "arreglat": 1}, synchronize_session=False)
    bd.commit()
    nou["despres"] = nou["abans"]
    nou["arreglat"] = True
    return nou

