# Construeix la Pàgina Oberta: un index.html estàtic amb el vídeo, els subtítols,
# la transcripció i el QR cap a la seva pròpia URL pública, a més del qr.svg.
# Tot el que ve de l'usuari (títol, text, variant) s'escapa amb html.escape().

from html import escape
from pathlib import Path

# Mida del QR en píxels (escala de cada mòdul de segno).
ESCALA_QR = 4
MIDA_QR_HTML = 160


def genera_qr(url: str, ruta: Path) -> Path:
    """Escriu el QR de la URL pública com a SVG (sense dependències gràfiques)."""
    import segno  # només cal quan es publica

    segno.make(url, error="m").save(ruta, kind="svg", scale=ESCALA_QR, border=2,
                                    dark="#12211c", light="#ffffff")
    return ruta


def _text_transcripcio(segments) -> str:
    """Uneix el text dels segments en un sol paràgraf."""
    trossos = [(segment.get("text") or "").strip() for segment in segments]
    return " ".join(tros for tros in trossos if tros)


def _bloc_mitjans(video: str | None, subtitols: str | None) -> str:
    """Vídeo amb la pista de subtítols (o res si el projecte no en té)."""
    if not video:
        return ""
    pista = ""
    if subtitols:
        pista = (
            f'<track kind="subtitles" src="{escape(subtitols)}" srclang="ca" '
            'label="Català" default>'
        )
    return (
        '<div class="mitjans">'
        '<video class="video" controls preload="metadata" playsinline>'
        f'<source src="{escape(video)}" type="video/mp4">'
        f"{pista}"
        'El teu navegador no pot reproduir aquest vídeo. '
        f'<a href="{escape(video)}">Baixa\'t el vídeo</a>.'
        "</video>"
        "</div>"
    )


def _bloc_lectura_facil(frases, audio: str | None = None) -> str:
    """Versió de lectura fàcil en frases curtes (i el seu àudio, si n'hi ha)."""
    if not frases:
        return ""
    elements = "".join(f"<li>{escape(frase)}</li>" for frase in frases)
    reproductor = ""
    if audio:
        reproductor = (
            f'<audio class="veu" controls preload="metadata" src="{escape(audio)}">'
            'El teu navegador no pot reproduir aquest àudio.</audio>'
        )
    return (
        '<section class="bloc" aria-labelledby="titol-facil">'
        '<h2 id="titol-facil">Versió fàcil</h2>'
        f"{reproductor}"
        f'<ul class="facil">{elements}</ul>'
        "</section>"
    )


def _bloc_veu(fitxer: str | None) -> str:
    """Reproductor de la veu generada (F07), si n'hi ha."""
    if not fitxer:
        return ""
    return (
        '<section class="bloc" aria-labelledby="titol-veu">'
        '<h2 id="titol-veu">Escolta-ho</h2>'
        f'<audio class="veu" controls preload="metadata" src="{escape(fitxer)}">'
        'El teu navegador no pot reproduir aquest àudio. '
        f'<a href="{escape(fitxer)}">Baixa\'t l\'àudio</a>.'
        "</audio>"
        "</section>"
    )


def _bloc_qr(url: str) -> str:
    """QR i enllaç per compartir la pàgina."""
    return (
        '<section class="bloc" aria-labelledby="titol-comparteix">'
        '<h2 id="titol-comparteix">Comparteix</h2>'
        f'<img class="qr" src="qr.svg" alt="Codi QR per obrir aquesta pàgina" '
        f'width="{MIDA_QR_HTML}" height="{MIDA_QR_HTML}">'
        f'<p><a href="{escape(url)}">{escape(url)}</a></p>'
        "</section>"
    )


def genera_pagina_oberta(carpeta: Path, titol: str, segments, url_publica: str, *,
                         variant: str | None = None, veu: str | None = None,
                         video: str | None = None, subtitols: str | None = None,
                         audio: str | None = None,
                         lectura_facil: list[str] | None = None,
                         lectura_facil_audio: str | None = None) -> Path:
    """Escriu index.html i qr.svg a `carpeta` i retorna la ruta de l'HTML."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    genera_qr(url_publica, carpeta / "qr.svg")

    transcripcio = _text_transcripcio(segments)
    meta_trossos = [escape(tros) for tros in (variant, veu) if tros]
    meta = " · ".join(meta_trossos)

    html = f"""<!doctype html>
<html lang="ca">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{escape(titol)}</title>
<style>
:root {{
  --color-fons: #ffffff;
  --color-text: #12211c;
  --color-text-secundari: #4a5a54;
  --color-vora: #d5ddd9;
  --color-focus: #0b3d91;
  --font-cos: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  --radi: 12px;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  background: var(--color-fons);
  color: var(--color-text);
  font-family: var(--font-cos);
  font-size: 18px;
  line-height: 1.6;
}}
main {{ max-width: 46rem; margin: 0 auto; padding: 24px 20px 64px; }}
h1 {{ font-size: 1.6rem; line-height: 1.25; margin: 0 0 4px; }}
h2 {{ font-size: 1.15rem; margin: 0 0 8px; }}
p {{ margin: 0 0 12px; }}
a {{ color: var(--color-focus); }}
a:focus-visible, video:focus-visible {{ outline: 3px solid var(--color-focus); outline-offset: 2px; }}
.meta {{ color: var(--color-text-secundari); margin: 0 0 20px; }}
.mitjans {{ margin: 0 0 24px; }}
.video {{ width: 100%; border-radius: var(--radi); background: #000; }}
.veu {{ width: 100%; }}
.bloc {{ border-top: 1px solid var(--color-vora); padding-top: 20px; margin-top: 24px; }}
.facil {{ margin: 0; padding-left: 1.2rem; }}
.facil li {{ margin-bottom: 6px; }}
.qr {{ display: block; margin: 0 0 8px; }}
.peu {{ color: var(--color-text-secundari); font-size: 0.9rem; margin-top: 32px; }}
</style>
</head>
<body>
<main>
<header>
<h1>{escape(titol)}</h1>
{f'<p class="meta">{meta}</p>' if meta else ''}
</header>
{_bloc_mitjans(video, subtitols)}
{_bloc_veu(audio)}
<section class="bloc" aria-labelledby="titol-transcripcio">
<h2 id="titol-transcripcio">Transcripció</h2>
<p>{escape(transcripcio)}</p>
</section>
{_bloc_lectura_facil(lectura_facil, lectura_facil_audio)}
{_bloc_qr(url_publica)}
<p class="peu">Subtítols, veu i versió fàcil fets amb IA i revisats per qui ha publicat
aquest contingut. Si hi veus o hi sents alguna cosa que no està bé, avisa-ho.</p>
</main>
</body>
</html>
"""

    ruta_index = carpeta / "index.html"
    ruta_index.write_text(html, encoding="utf-8")
    return ruta_index
