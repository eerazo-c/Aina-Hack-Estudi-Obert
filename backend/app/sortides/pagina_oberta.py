# Construeix la Pàgina Oberta: un index.html estàtic amb el vídeo o l'àudio,
# els subtítols, la transcripció, les descàrregues i el QR cap a la seva URL pública.
# Tot el que ve de l'usuari (títol, text, variant) s'escapa amb html.escape().

from html import escape
from pathlib import Path
from urllib.parse import urlparse

# Mida del QR en píxels (escala de cada mòdul de segno).
ESCALA_QR = 4
MIDA_QR_HTML = 160

NOMS_VARIANT = {
    "central": "Central",
    "balear": "Balear",
    "valencia": "Valencià",
    "nord-occidental": "Nord-occidental",
}

# Símbol de la marca (la porta oberta) amb les tres peces de color, com al web.
SIMBOL_MARCA = (
    '<svg class="marca__simbol" viewBox="0 0 120 120" fill="none" '
    'aria-hidden="true" focusable="false">'
    '<path d="M95.0848 62.5424C99.1327 64.8795 102.681 67.991 105.526 71.6992C108.372 75.4075 110.459 79.6399 111.669 84.1548C112.878 88.6697 113.187 93.3787 112.577 98.0129C111.967 102.647 110.45 107.116 108.113 111.164L87.8566 99.4687C89.4749 96.6658 89.9134 93.3348 89.0757 90.2085C88.238 87.0823 86.1928 84.4168 83.3898 82.7986L95.0848 62.5424Z" fill="var(--menta)"/>'
    '<path d="M56.4407 98.1356C47.0008 98.1356 37.9475 94.3856 31.2725 87.7106C24.5975 81.0356 20.8475 71.9823 20.8475 62.5424H44.2373C44.2373 65.7789 45.523 68.8829 47.8116 71.1715C50.1002 73.4601 53.2042 74.7458 56.4407 74.7458V98.1356Z" fill="currentColor"/>'
    '<path d="M7.81941 10.8703C15.9946 6.15032 25.71 4.87127 34.8282 7.3145C43.9465 9.75773 51.7207 15.7231 56.4407 23.8983L36.1845 35.5932C34.5662 32.7903 31.9007 30.745 28.7745 29.9073C25.6482 29.0697 22.3173 29.5082 19.5143 31.1265L7.81941 10.8703Z" fill="var(--blau)"/>'
    '<path d="M59.4915 23.8983C61.8286 19.8504 64.9401 16.3024 68.6484 13.4569C72.3566 10.6115 76.589 8.52426 81.1039 7.3145C85.6188 6.10473 90.3278 5.79609 94.962 6.40619C99.5962 7.01629 104.065 8.53319 108.113 10.8703L96.4178 31.1265C93.6149 29.5082 90.2839 29.0697 87.1577 29.9073C84.0314 30.745 81.366 32.7903 79.7477 35.5932L59.4915 23.8983Z" fill="var(--coral)"/>'
    "</svg>"
)

ESTILS = """
:root {
  --fons: #ffffff;
  --fons-pagina: #f2f2ef;
  --superficie: #f2f2ef;
  --text: #15151a;
  --text-secundari: #55555e;
  --vora: #d5ddd9;
  --coral: #ff5b37;
  --blau: #2b4bf2;
  --menta: #7be0b0;
  --tinta: #15151a;
  --boira: #f2f2ef;
  --radi: 16px;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--fons-pagina);
  color: var(--text);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  font-size: 17px;
  line-height: 1.6;
}
.pagina {
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  background: var(--fons);
  min-height: 100vh;
  box-shadow: 0 0 0 1px var(--vora);
}
.barra {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 20px;
  background: var(--fons);
  border-bottom: 1px solid var(--vora);
}
.marca {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  font-size: 19px;
}
.marca__simbol {
  width: 34px;
  height: 34px;
  flex-shrink: 0;
}
/* Ajustos de lectura sense JavaScript (04.7.x) */
.ajustos {
  position: relative;
  margin-left: auto;
}
.ajustos summary {
  list-style: none;
  cursor: pointer;
  padding: 8px 12px;
  border: 1px solid var(--vora);
  border-radius: 999px;
  font-size: 15px;
  font-weight: 600;
}
.ajustos summary::-webkit-details-marker { display: none; }
.ajustos summary::marker { content: ""; }
.ajustos__opcions {
  position: absolute;
  right: 0;
  top: calc(100% + 8px);
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  background: var(--fons);
  border: 1px solid var(--vora);
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  white-space: nowrap;
}
.ajustos__opcions label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
}
body:has(#mida-gran:checked) .pagina { font-size: 19px; }
body:has(#mida-gran:checked) h1 { font-size: 44px; }
body:has(#mida-gran:checked) p,
body:has(#mida-gran:checked) .facil,
body:has(#mida-gran:checked) .avis-ia { font-size: 19px; }
body:has(#contrast-alt:checked) .pagina {
  --fons: #ffffff;
  --text: #000000;
  --text-secundari: #222222;
  --superficie: #f2f2ef;
  --vora: #000000;
}
.mitjans { background: var(--tinta); }
.video { display: block; width: 100%; aspect-ratio: 16 / 9; background: #000; }
.mitjans--audio { padding: 32px 20px; background: var(--menta); }
.veu { display: block; width: 100%; }
.contingut { padding: 0 20px 32px; }
h1 {
  font-size: 38px;
  line-height: 1.05;
  letter-spacing: -0.02em;
  margin: 24px 0 6px;
}
.meta { color: var(--text-secundari); font-size: 15px; margin: 0 0 18px; }
.variant {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  border: 1px solid var(--vora);
  border-radius: 999px;
  font-size: 15px;
  margin: 0 0 20px;
}
.variant span { color: var(--text-secundari); }
.variant strong { font-weight: 600; }
.avis-ia {
  padding: 16px;
  margin: 0 0 8px;
  border-radius: 14px;
  background: var(--superficie);
  border: 1px solid var(--vora);
  font-size: 15px;
  line-height: 1.55;
}
.avis-ia p { margin: 0; }
.bloc { border-top: 1px solid var(--vora); padding-top: 20px; margin-top: 24px; }
h2 { font-size: 24px; line-height: 1.2; margin: 0 0 12px; }
p { margin: 0 0 12px; }
a { color: var(--blau); }
a:focus-visible, video:focus-visible, audio:focus-visible {
  outline: 3px solid var(--text);
  outline-offset: 3px;
  border-radius: 4px;
}
.facil { margin: 0; padding-left: 1.2rem; font-size: 18px; }
.facil li { margin-bottom: 8px; }
.baixades {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.baixades a {
  display: block;
  padding: 12px 14px;
  border: 1px solid var(--vora);
  border-radius: 14px 0 14px 14px;
  color: var(--text);
  font-size: 15px;
  font-weight: 600;
  text-align: center;
  text-decoration: none;
}
.baixades a:hover { background: var(--superficie); }
.qr { display: block; margin: 0 0 8px; }
.enllac { font-size: 15px; word-break: break-all; }
.peu {
  color: var(--text-secundari);
  font-size: 14px;
  line-height: 1.5;
  margin: 32px 0 0;
  padding-top: 20px;
  border-top: 1px solid var(--vora);
}
@media (min-width: 640px) {
  .pagina {
    margin: 24px auto;
    min-height: calc(100vh - 48px);
    border-radius: 24px;
    overflow: hidden;
  }
}
"""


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


def _bloc_mitjans(video: str | None, subtitols: str | None, audio: str | None) -> str:
    """Vídeo amb subtítols o, si no n'hi ha, el reproductor d'àudio."""
    if video:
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
    if audio:
        return (
            '<div class="mitjans mitjans--audio">'
            f'<audio class="veu" controls preload="metadata" src="{escape(audio)}">'
            'El teu navegador no pot reproduir aquest àudio. '
            f'<a href="{escape(audio)}">Baixa\'t l\'àudio</a>.'
            "</audio>"
            "</div>"
        )
    return ""


def _bloc_veu(fitxer: str | None, te_video: bool) -> str:
    """Reproductor de la veu generada, quan el mitjà principal és el vídeo."""
    if not fitxer or not te_video:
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


def _bloc_baixades(carpeta: Path, subtitols: str | None, video: str | None,
                   audio: str | None, frases, lectura_facil_audio: str | None) -> str:
    """Enllaços només als fitxers que la publicació ha deixat de debò."""
    opcions: list[tuple[str, str]] = []
    if (carpeta / "subtitols.srt").is_file():
        opcions.append(("Subtítols · SRT", "subtitols.srt"))
    if subtitols and (carpeta / subtitols).is_file():
        opcions.append(("Subtítols · VTT", subtitols))
    if frases and (carpeta / "lectura_facil.txt").is_file():
        opcions.append(("Lectura fàcil · TXT", "lectura_facil.txt"))
    if audio and (carpeta / audio).is_file():
        opcions.append(("Àudio · MP3", audio))
    if video and (carpeta / video).is_file():
        opcions.append(("Vídeo · MP4", video))
    if lectura_facil_audio and (carpeta / lectura_facil_audio).is_file():
        opcions.append(("Lectura fàcil · MP3", lectura_facil_audio))
    if not opcions:
        return ""
    enllacos = "".join(
        f'<a href="{escape(fitxer)}" download>{escape(nom)}</a>'
        for nom, fitxer in opcions
    )
    return (
        '<section class="bloc" aria-labelledby="titol-baixa">'
        '<h2 id="titol-baixa">Baixa-ho</h2>'
        f'<div class="baixades">{enllacos}</div>'
        "</section>"
    )


def _bloc_qr(url: str) -> str:
    """QR i enllaç per compartir la pàgina."""
    return (
        '<section class="bloc" aria-labelledby="titol-comparteix">'
        '<h2 id="titol-comparteix">Comparteix</h2>'
        f'<img class="qr" src="qr.svg" alt="Codi QR per obrir aquesta pàgina" '
        f'width="{MIDA_QR_HTML}" height="{MIDA_QR_HTML}">'
        f'<p class="enllac"><a href="{escape(url)}">{escape(url)}</a></p>'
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
    # Base relativa: el vídeo i el QR funcionen igual per localhost, LAN o túnel.
    ruta_base = urlparse(url_publica).path.rstrip("/") + "/" or "/"
    etiquetes = []
    if variant:
        etiquetes.append(NOMS_VARIANT.get(variant, variant))
    if veu:
        etiquetes.append(f"Veu {veu}")
    meta = " · ".join(escape(etiqueta) for etiqueta in etiquetes)
    variant_html = ""
    if variant:
        variant_html = (
            f'<p class="variant" data-variant="{escape(variant)}">'
            '<span>Variant de la veu</span>'
            f"<strong>{escape(NOMS_VARIANT.get(variant, variant))}</strong></p>"
        )
    transcripcio_html = ""
    if transcripcio:
        transcripcio_html = (
            '<section class="bloc" aria-labelledby="titol-transcripcio">'
            '<h2 id="titol-transcripcio">Transcripció</h2>'
            f"<p>{escape(transcripcio)}</p>"
            "</section>"
        )

    html = f"""<!doctype html>
<html lang="ca">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{escape(titol)}</title>
<base href="{escape(ruta_base)}">
<style>{ESTILS}</style>
</head>
<body>
<div class="pagina">
<header class="barra">
<span class="marca">{SIMBOL_MARCA} estudi obert</span>
<details class="ajustos">
<summary>Aa Mida i contrast</summary>
<div class="ajustos__opcions">
<label><input type="checkbox" id="mida-gran"> Text més gran</label>
<label><input type="checkbox" id="contrast-alt"> Contrast alt</label>
</div>
</details>
</header>
{_bloc_mitjans(video, subtitols, audio)}
<main class="contingut">
<header>
<h1>{escape(titol)}</h1>
{f'<p class="meta">{meta}</p>' if meta else ''}
{variant_html}
</header>
<div class="avis-ia">
<p>Subtítols, veu i versió fàcil fets amb IA i revisats per qui ha publicat aquest contingut. Si hi veus o hi sents alguna cosa que no està bé, avisa-ho.</p>
</div>
{transcripcio_html}
{_bloc_veu(audio, bool(video))}
{_bloc_lectura_facil(lectura_facil, lectura_facil_audio)}
{_bloc_baixades(carpeta, subtitols, video, audio, lectura_facil, lectura_facil_audio)}
{_bloc_qr(url_publica)}
<p class="peu">Subtítols, veu i versió fàcil fets amb IA i revisats per qui ha publicat aquest contingut. Si hi veus o hi sents alguna cosa que no està bé, avisa-ho.</p>
</main>
</div>
</body>
</html>
"""

    ruta_index = carpeta / "index.html"
    ruta_index.write_text(html, encoding="utf-8")
    return ruta_index
