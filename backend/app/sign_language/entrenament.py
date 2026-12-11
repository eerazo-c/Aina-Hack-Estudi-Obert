"""Construeix el model DTW amb les gravacions processades i n'avalua la generalització."""
import argparse
import json
from collections import Counter
from pathlib import Path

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
    """Avalua deixant fora una persona quan cada signe està gravat per dues persones."""
    persones_per_signe = {
        signe: set(album.persones[album.glosses == signe].tolist())
        for signe in set(album.glosses.tolist())
    }
    if len(persones_per_signe) < 2 or any(len(persones) < 2 for persones in persones_per_signe.values()):
        return {"estat": "dades_insuficients",
                "missatge": "Per calcular mètriques calen almenys dues persones per a cada signe.",
                "persones_per_signe": {signe: len(persones) for signe, persones in persones_per_signe.items()}}
    resultat = avaluar(album.exemples, album.glosses, album.persones)
    return {"estat": "avaluat", "precisio_top1": round(resultat.top1, 4),
            "precisio_top3": round(resultat.top3, 4),
            "per_persona": [vars(mostra) for mostra in resultat.per_persona],
            "confusions": [{"real": real, "predita": predita, "quantitat": quantitat}
                           for (real, predita), quantitat in resultat.confusions.most_common()]}


def entrena(ruta_dades=RUTA_PROCESSADES, ruta_models=RUTA_MODELS, ruta_vocabulari=RUTA_VOCABULARI, variacions=3):
    """Desa un àlbum DTW només quan cada categoria del vocabulari té punts reals."""
    vocabulari = carrega_vocabulari(ruta_vocabulari)
    mostres = compta_mostres(ruta_dades, vocabulari)
    sense_mostres = [signe for signe, total in mostres.items() if total == 0]
    if sense_mostres:
        raise ValueError(f"Falten vídeos processats per a: {', '.join(sense_mostres)}. No s'ha creat cap model.")

    album = Album.des_de_carpeta(ruta_dades)
    if not len(album):
        raise ValueError("No hi ha mostres processades vàlides. Processa vídeos abans d'entrenar.")
    if set(album.glosses.tolist()) != set(vocabulari):
        raise ValueError("Les etiquetes processades no coincideixen amb el vocabulari configurat.")
    persones_per_signe = {
        signe: set(album.persones[album.glosses == signe].tolist())
        for signe in vocabulari
    }
    amb_poca_diversitat = [signe for signe, persones in persones_per_signe.items() if len(persones) < 2]
    if amb_poca_diversitat:
        raise ValueError(
            "Calen gravacions d'almenys dues persones per a cada signe per entrenar i calibrar el rebuig: "
            + ", ".join(amb_poca_diversitat)
        )

    classificador = album.classificador(variacions=variacions)
    ruta_models = Path(ruta_models)
    ruta_models.mkdir(parents=True, exist_ok=True)
    classificador.desar(ruta_models / "model_lsc.npz")
    (ruta_models / "vocabulari.json").write_text(
        json.dumps({signe: vocabulari[signe] for signe in sorted(vocabulari)}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    informe = avalua_dades(album)
    (ruta_models / "avaluacio.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"estat": "model_desar", "signes": len(vocabulari), "gravacions_per_signe": mostres,
            "model": str(ruta_models / "model_lsc.npz"), "avaluacio": informe}


def _main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variacions", type=int, default=3, help="variacions augmentades per gravació; 0 per desactivar")
    arguments = parser.parse_args()
    try:
        print(json.dumps(entrena(variacions=arguments.variacions), ensure_ascii=False, indent=2))
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    _main()
