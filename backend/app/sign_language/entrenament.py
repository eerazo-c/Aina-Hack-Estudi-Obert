"""Construeix el model DTW amb les gravacions processades i n'avalua la generalització."""
import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from .configuracio import RUTA_MODELS, RUTA_PROCESSADES, RUTA_VOCABULARI
from .processament import carrega_vocabulari
from .lsc_reconeixement.lsc.album import Album
from .lsc_reconeixement.lsc.avaluacio import avaluar


def compta_mostres(ruta_processades=RUTA_PROCESSADES, vocabulari=None):
    """Compta les preses processades per etiqueta, sense obrir ni inventar exemples."""
    vocabulari = vocabulari or carrega_vocabulari()
    ruta_processades = Path(ruta_processades)
    return {etiqueta: sum(1 for ruta in (ruta_processades / etiqueta).glob("*.npz") if ruta.is_file())
            for etiqueta in vocabulari}


def avalua_dades(album):
    """Avalua deixant fora una persona, amb els signes que tenen dues persones o més.

    Els signes gravats per una sola persona no es poden avaluar (no hi ha ningú
    «nou» per provar-los), però no han d'amagar la precisió de la resta: es diu
    quins queden fora i es calcula la mètrica amb els altres.
    """
    glosses = np.asarray(album.glosses)
    persones = np.asarray(album.persones)
    signes = sorted(set(glosses.tolist()))
    persones_per_signe = {signe: len(set(persones[glosses == signe].tolist())) for signe in signes}
    avaluables = [signe for signe in signes if persones_per_signe[signe] >= 2]

    if not avaluables:
        return {"estat": "dades_insuficients",
                "missatge": "Per calcular mètriques calen almenys dues persones per a cada signe.",
                "persones_per_signe": persones_per_signe}

    queden = np.isin(glosses, avaluables)
    resultat = avaluar(album.exemples[queden], glosses[queden], persones[queden])
    if resultat is None:
        return {"estat": "dades_insuficients",
                "missatge": "Per calcular mètriques calen almenys dues persones per a cada signe.",
                "persones_per_signe": persones_per_signe}
    return {"estat": "avaluat",
            "precisio_top1": round(resultat.top1, 4),
            "precisio_top3": round(resultat.top3, 4),
            "per_persona": [vars(mostra) for mostra in resultat.per_persona],
            "confusions": [{"real": real, "predita": predita, "quantitat": quantitat}
                           for (real, predita), quantitat in resultat.confusions.most_common()],
            "signes_avaluats": avaluables,
            "signes_fora_avaluacio": [signe for signe in signes if signe not in avaluables]}


def entrena(ruta_dades=RUTA_PROCESSADES, ruta_models=RUTA_MODELS, ruta_vocabulari=RUTA_VOCABULARI, variacions=3, estricte=False):
    """Desa un àlbum DTW amb les gravacions processades.

    Per defecte entrena amb el que hi ha gravat i ho deixa dit a l'informe: així
    es pot provar el flux amb mig vocabulari o amb una sola persona. Amb
    `estricte=True` no crea cap model si falta algun signe del vocabulari o si
    algun signe no té gravacions de dues persones, que és el mínim per mesurar
    com anirà amb algú que no ha participat en l'àlbum.
    """
    vocabulari = carrega_vocabulari(ruta_vocabulari)
    mostres = compta_mostres(ruta_dades, vocabulari)
    sense_mostres = [signe for signe, total in mostres.items() if total == 0]
    if len(sense_mostres) == len(vocabulari):
        raise ValueError(f"Falten vídeos processats per a: {', '.join(sense_mostres)}. No s'ha creat cap model.")

    album = Album.des_de_carpeta(ruta_dades)
    if not len(album):
        raise ValueError("No hi ha mostres processades vàlides. Processa vídeos abans d'entrenar.")

    glosses_extra = sorted(set(album.glosses.tolist()) - set(vocabulari))
    if glosses_extra:
        raise ValueError(
            "Hi ha gravacions de signes que no consten al vocabulari configurat: "
            + ", ".join(glosses_extra)
        )

    entretinguts = sorted(set(album.glosses.tolist()))
    persones_per_signe = {
        signe: set(album.persones[album.glosses == signe].tolist())
        for signe in entretinguts
    }
    amb_una_sola_persona = [signe for signe, persones in persones_per_signe.items() if len(persones) < 2]

    if estricte:
        if sense_mostres:
            raise ValueError(
                f"Falten vídeos processats per a: {', '.join(sense_mostres)}. No s'ha creat cap model."
            )
        if amb_una_sola_persona:
            raise ValueError(
                "Calen gravacions d'almenys dues persones per a cada signe per entrenar i calibrar el rebuig: "
                + ", ".join(amb_una_sola_persona)
            )

    classificador = album.classificador(variacions=variacions)
    ruta_models = Path(ruta_models)
    ruta_models.mkdir(parents=True, exist_ok=True)
    classificador.desar(ruta_models / "model_lsc.npz")
    # Només els signes que s'han entrenat: la resta no es poden reconèixer.
    (ruta_models / "vocabulari.json").write_text(
        json.dumps({signe: vocabulari[signe] for signe in entretinguts}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    informe = avalua_dades(album)
    informe["sense_gravacions"] = sense_mostres
    informe["amb_una_sola_persona"] = amb_una_sola_persona
    (ruta_models / "avaluacio.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"estat": "model_desar", "signes": len(entretinguts),
            "sense_gravacions": sense_mostres, "amb_una_sola_persona": amb_una_sola_persona,
            "gravacions_per_signe": mostres,
            "model": str(ruta_models / "model_lsc.npz"), "avaluacio": informe}


def _main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variacions", type=int, default=3, help="variacions augmentades per gravació; 0 per desactivar")
    parser.add_argument("--estricte", action="store_true",
                        help="no crea cap model si falta algun signe o una segona persona")
    parser.add_argument("--dades", default=None,
                        help="carpeta amb <GLOSA>/*.npz; per defecte data/processed "
                             "(si grabes amb eines/estudi.py, és .../lsc_reconeixement/dades/punts)")
    parser.add_argument("--models", default=None, help="on desar el model; per defecte models/")
    parser.add_argument("--vocabulari", default=None, help="vocabulari.json alternatiu")
    arguments = parser.parse_args()

    opcions = {"variacions": arguments.variacions, "estricte": arguments.estricte}
    if arguments.dades:
        opcions["ruta_dades"] = arguments.dades
    if arguments.models:
        opcions["ruta_models"] = arguments.models
    if arguments.vocabulari:
        opcions["ruta_vocabulari"] = arguments.vocabulari

    try:
        print(json.dumps(entrena(**opcions), ensure_ascii=False, indent=2))
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    _main()
