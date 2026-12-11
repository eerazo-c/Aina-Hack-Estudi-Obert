"""Reconeix els signes d'un vídeo i mostra el JSON resultant.

Ús:  .venv/bin/python eines/reconeixer.py model.npz video.mp4 [--llindar 0.5] [--llm]

Amb --llm, un LLM tria la combinació de signes més coherent i fa la frase en català
(cal la variable d'entorn LSC_LLM_CLAU; vegeu lsc/frase.py).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import config, reconeixer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="fitxer .npz creat amb eines/entrenar.py")
    parser.add_argument("video")
    parser.add_argument("--llindar", type=float, default=config.LLINDAR_REVISAR,
                        help="per sota d'aquesta confiança, el signe es marca per revisar")
    parser.add_argument("--llm", action="store_true", help="triar els signes i fer la frase amb el LLM")
    args = parser.parse_args()

    resultat = reconeixer(args.video, args.model, args.llindar, usar_llm=args.llm)
    print(json.dumps(resultat, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
