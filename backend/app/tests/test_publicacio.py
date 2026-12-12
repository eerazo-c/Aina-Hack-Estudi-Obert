"""Proves de la publicació: subtítols, Pàgina Oberta amb QR i les rutes /publica i /p."""

from pathlib import Path

import app.dades as dades
from app.dades import Projecte, Sortida, desar_segments
from app.sortides import publica_projecte
from app.sortides.pagina_oberta import genera_pagina_oberta
from app.sortides.subtitols import (
    formata_temps,
    genera_srt,
    genera_vtt,
    parteix_en_dues_linies,
)

SEGMENTS = [
    {"id": 1, "inici": 0.0, "fi": 2.5, "text": "Bon dia a tothom.", "dubte": None},
    {"id": 2, "inici": 2.5, "fi": 4.25, "text": "   ", "dubte": None},
    {
        "id": 3,
        "inici": 61.5,
        "fi": 64.0,
        "text": "Això és el pa de pagès, fet amb massa mare i molta paciència.",
        "dubte": None,
    },
]


def test_formata_temps_en_srt_i_vtt():
    assert formata_temps(0) == "00:00:00,000"
    assert formata_temps(61.5, separador=".") == "00:01:01.500"
    assert formata_temps(3725.049) == "01:02:05,049"


def test_parteix_els_texts_llargs_en_dues_linies():
    assert parteix_en_dues_linies("Bon dia") == "Bon dia"

    llarg = "Això és el pa de pagès, fet amb massa mare i molta paciència."
    dues = parteix_en_dues_linies(llarg)

    assert dues.count("\n") == 1
    assert dues.replace("\n", " ") == llarg
    assert "\n" not in parteix_en_dues_linies("x" * 60)  # sense espais no es talla


def test_genera_srt_amb_temps_i_sense_segments_buits():
    srt = genera_srt(SEGMENTS)

    assert srt.startswith("1\n00:00:00,000 --> 00:00:02,500\nBon dia a tothom.\n")
    assert "\n2\n" in srt
    assert "00:01:01,500 --> 00:01:04,000" in srt
    assert "3\n" not in srt  # només dos cues: el segment sense text no s'emet


def test_genera_vtt_amb_capcalera_i_text_escapat():
    vtt = genera_vtt([{"inici": 0.0, "fi": 1.0, "text": "5 < 6 & això"}])

    assert vtt.startswith("WEBVTT")
    assert "00:00:00.000 --> 00:00:01.000" in vtt
    assert "5 &lt; 6 &amp; això" in vtt


def test_la_pagina_escapa_el_text_de_l_usuari_i_porta_el_qr(tmp_path):
    ruta = genera_pagina_oberta(
        tmp_path,
        "<script>alert('x')</script>",
        SEGMENTS,
        "http://exemple.test/p/abc",
        variant="central",
        veu="matxa",
        video="video.mp4",
        subtitols="subtitols.vtt",
    )

    html = ruta.read_text(encoding="utf-8")
    assert "&lt;script&gt;" in html
    assert "<script>" not in html
    assert (tmp_path / "qr.svg").is_file()
    assert 'src="subtitols.vtt"' in html
    assert 'src="video.mp4"' in html
    assert "Això és el pa de pagès" in html


def test_publica_genera_els_fitxers_i_les_sortides(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")

    bd = sessio()
    projecte = Projecte(id="p1", titol="Prova", mode="parla", estat="llest")
    bd.add(projecte)
    bd.commit()

    generades, pendents = publica_projecte(
        bd, projecte, SEGMENTS, ["srt", "vtt", "audio"], variant="central", veu="matxa"
    )

    assert set(generades) == {"srt", "vtt", "pagina_oberta"}
    assert pendents == ["audio"]
    tipus = {sortida.tipus for sortida in bd.query(Sortida).filter(Sortida.projecte_id == "p1")}
    assert tipus == {"srt", "vtt", "pagina_oberta"}

    carpeta = dades.directori_publicat("p1")
    assert (carpeta / "index.html").is_file()
    assert (carpeta / "subtitols.srt").is_file()
    assert (carpeta / "subtitols.vtt").is_file()
    assert (carpeta / "qr.svg").is_file()
    bd.close()


def test_publica_genera_la_veu_quan_matxa_esta_configurat(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    monkeypatch.setenv("MATXA_URL", "https://matxa.exemple/v1/audio/speech")
    crides = []

    def sintetitza_fals(text, veu=None, variant=None):
        crides.append((text, veu))
        return b"ID3-audio-de-prova"

    monkeypatch.setattr("app.clients.matxa.sintetitza", sintetitza_fals)

    bd = sessio()
    projecte = Projecte(id="p2", titol="Amb veu", mode="parla", estat="llest")
    bd.add(projecte)
    bd.commit()

    generades, pendents = publica_projecte(bd, projecte, SEGMENTS, ["srt", "audio"],
                                           variant="balear", veu=None)

    assert "audio" in generades and "audio" not in pendents
    # La variant balear resol la seva veu per defecte (2).
    assert crides == [("Bon dia a tothom. Això és el pa de pagès, fet amb massa mare i molta paciència.", "2")]
    carpeta = dades.directori_publicat("p2")
    assert (carpeta / "veu.mp3").read_bytes() == b"ID3-audio-de-prova"
    assert 'src="veu.mp3"' in (carpeta / "index.html").read_text(encoding="utf-8")
    assert "audio" in {sortida.tipus for sortida in bd.query(Sortida).filter_by(projecte_id="p2")}
    bd.close()


def test_sense_matxa_la_veu_queda_pendent(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    monkeypatch.delenv("MATXA_URL", raising=False)

    bd = sessio()
    projecte = Projecte(id="p3", titol="Sense veu", mode="parla", estat="llest")
    bd.add(projecte)
    bd.commit()

    generades, pendents = publica_projecte(bd, projecte, SEGMENTS, ["audio"])

    assert "audio" not in generades and pendents == ["audio"]
    assert not (dades.directori_publicat("p3") / "veu.mp3").exists()
    bd.close()


def test_publica_crema_els_subtitols_al_video(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    original = tmp_path / "original.mp4"
    original.write_bytes(b"video-original")
    escrits = {}

    def cremar_fals(ruta_video, ruta_subtitols, ruta_sortida):
        escrits["vtt"] = Path(ruta_subtitols).read_text(encoding="utf-8")
        Path(ruta_sortida).write_bytes(b"video-amb-subtitols")
        return Path(ruta_sortida)

    monkeypatch.setattr("app.sortides.cremar_subtitols", cremar_fals)

    bd = sessio()
    projecte = Projecte(
        id="pv", titol="Amb vídeo", mode="parla", estat="llest",
        ruta_fitxer=str(original),
    )
    bd.add(projecte)
    bd.commit()

    generades, pendents = publica_projecte(
        bd, projecte, SEGMENTS, ["srt", "vtt", "video"], variant="central"
    )

    assert "video" in generades and pendents == []
    assert escrits["vtt"].startswith("WEBVTT")
    assert (dades.directori_publicat("pv") / "video.mp4").read_bytes() == b"video-amb-subtitols"
    assert "video" in {sortida.tipus for sortida in bd.query(Sortida).filter_by(projecte_id="pv")}
    bd.close()


def test_si_no_es_pot_cremar_el_video_queda_pendent(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    original = tmp_path / "original.mp4"
    original.write_bytes(b"video-original")

    def cremar_peta(*_args, **_kwargs):
        raise ValueError("Falta ffmpeg al servidor.")

    monkeypatch.setattr("app.sortides.cremar_subtitols", cremar_peta)

    bd = sessio()
    projecte = Projecte(
        id="pv2", titol="Sense ffmpeg", mode="parla", estat="llest",
        ruta_fitxer=str(original),
    )
    bd.add(projecte)
    bd.commit()

    generades, pendents = publica_projecte(bd, projecte, SEGMENTS, ["srt", "video"])

    assert "video" not in generades and "video" in pendents
    # Encara que no s'hagi pogut cremar, la pàgina pot reproduir l'original.
    assert (dades.directori_publicat("pv2") / "video.mp4").read_bytes() == b"video-original"
    bd.close()


def test_un_projecte_d_audio_no_crea_video(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    original = tmp_path / "gravacio.mp3"
    original.write_bytes(b"ID3-audio")

    bd = sessio()
    projecte = Projecte(
        id="pa", titol="Només àudio", mode="parla", estat="llest",
        ruta_fitxer=str(original),
    )
    bd.add(projecte)
    bd.commit()

    generades, pendents = publica_projecte(bd, projecte, SEGMENTS, ["srt", "video"])

    assert "video" not in generades and "video" in pendents
    carpeta = dades.directori_publicat("pa")
    assert not (carpeta / "video.mp4").exists()
    assert "<video" not in (carpeta / "index.html").read_text(encoding="utf-8")
    bd.close()


def test_la_veu_llegeix_el_text_de_veu(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    monkeypatch.setenv("MATXA_URL", "https://matxa.exemple/tts")
    crides = []

    def sintetitza_fals(text, veu=None, variant=None):
        crides.append(text)
        return b"ID3-audio"

    monkeypatch.setattr("app.clients.matxa.sintetitza", sintetitza_fals)

    bd = sessio()
    projecte = Projecte(id="pveu", titol="Amb text de veu", mode="parla", estat="llest")
    bd.add(projecte)
    bd.commit()

    segments = [
        {
            "inici": 0.0,
            "fi": 2.0,
            "text": "El mercat obre l'1/1/2027.",
            "text_veu": "El mercat obre l'u de gener de dos mil vint-i-set.",
        }
    ]
    generades, pendents = publica_projecte(bd, projecte, segments, ["audio"], variant="central")

    assert "audio" in generades and pendents == []
    assert crides == ["El mercat obre l'u de gener de dos mil vint-i-set."]
    bd.close()


def test_el_client_de_veu_te_dues_formes_de_peticio(monkeypatch):
    from app.clients import matxa

    monkeypatch.setenv("MATXA_URL", "https://exemple/tts")
    monkeypatch.setenv("MATXA_VEU", "central")
    monkeypatch.setenv("MATXA_MODEL", "matxa")
    monkeypatch.delenv("MATXA_FORMAT", raising=False)

    assert matxa.esta_configurat()
    assert matxa._construeix_peticio("Hola", None, "balear") == {
        "input": "Hola",
        "voice": "central",
        "response_format": "mp3",
        "model": "matxa",
    }

    monkeypatch.setenv("MATXA_FORMAT", "simple")
    assert matxa._construeix_peticio("Hola", "v1", "balear") == {
        "text": "Hola",
        "variant": "balear",
        "voice": "v1",
    }


def test_el_client_usa_l_endpoint_multiaccent_per_a_les_variants(monkeypatch):
    from app.clients import matxa

    monkeypatch.setenv("MATXA_URL", "https://central/tts")
    monkeypatch.setenv("MATXA_URL_MULTIACCENT", "http://localhost:9000/tts")

    assert matxa._url("balear") == "http://localhost:9000/tts"
    assert matxa._url("central") == "https://central/tts"

    monkeypatch.delenv("MATXA_URL_MULTIACCENT")
    assert matxa._url("balear") == "https://central/tts"


def test_cada_variant_del_catala_te_la_seva_veu(monkeypatch):
    from app.sortides import veu

    monkeypatch.delenv("MATXA_VEU_BALEAR", raising=False)
    assert veu._veu_per_variant("central") == "0"
    assert veu._veu_per_variant("balear") == "2"
    assert veu._veu_per_variant("valencia") == "6"
    assert veu._veu_per_variant(None) is None
    assert veu._veu_per_variant("balear", "5") == "5"

    monkeypatch.setenv("MATXA_VEU_BALEAR", "7")
    assert veu._veu_per_variant("balear") == "7"


def test_frases_curtes_talla_els_textos_llargs():
    from app.sortides.lectura_facil import frases_curtes

    llarg = ("El mercat municipal obrirà els diumenges a partir del gener, d'acord amb la "
             "resolució aprovada pel ple, amb l'objectiu de dinamitzar el comerç de proximitat.")
    frases = frases_curtes(llarg, maxim=8)

    assert len(frases) >= 3
    assert all(len(frase.split()) <= 10 for frase in frases)


def test_genera_lectura_facil_amb_el_model(monkeypatch, tmp_path):
    from app.sortides import lectura_facil

    monkeypatch.setattr("app.clients.aina.chat",
                        lambda *_a, **_k: "1. El mercat obrirà els diumenges.\n2. Comença al gener.")

    ruta, frases = lectura_facil.genera_lectura_facil(SEGMENTS, tmp_path)

    assert frases == ["El mercat obrirà els diumenges.", "Comença al gener."]
    assert ruta.read_text(encoding="utf-8").splitlines() == frases


def test_genera_lectura_facil_si_el_model_falla(monkeypatch, tmp_path):
    from app.sortides import lectura_facil

    def peta(*_args, **_kwargs):
        raise ValueError("API morta")

    monkeypatch.setattr("app.clients.aina.chat", peta)

    ruta, frases = lectura_facil.genera_lectura_facil(SEGMENTS, tmp_path)

    assert frases and ruta.is_file()


def test_publica_lectura_facil_amb_text_i_audio(entorn, tmp_path, monkeypatch):
    _client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    monkeypatch.setenv("MATXA_URL", "https://matxa.exemple/tts")
    monkeypatch.setattr("app.clients.aina.chat", lambda *_a, **_k: "Bon dia a tothom.\nAixò és pa de pagès.")
    monkeypatch.setattr("app.clients.matxa.sintetitza",
                        lambda text, veu=None, variant=None: b"ID3")

    bd = sessio()
    projecte = Projecte(id="p4", titol="Amb lectura fàcil", mode="parla", estat="llest")
    bd.add(projecte)
    bd.commit()

    generades, pendents = publica_projecte(bd, projecte, SEGMENTS, ["lectura_facil"])

    assert "lectura_facil" in generades and not pendents
    carpeta = dades.directori_publicat("p4")
    assert (carpeta / "lectura_facil.txt").read_text(encoding="utf-8").splitlines() == [
        "Bon dia a tothom.", "Això és pa de pagès.",
    ]
    assert (carpeta / "lectura_facil.mp3").is_file()
    html = (carpeta / "index.html").read_text(encoding="utf-8")
    assert "Versió fàcil" in html and 'src="lectura_facil.mp3"' in html
    assert "lectura_facil" in {s.tipus for s in bd.query(Sortida).filter_by(projecte_id="p4")}
    bd.close()


def _crea_projecte_amb_segments(client, sessio) -> str:
    """Crea un projecte per l'API i hi desa els segments de prova."""
    resposta = client.post("/api/projectes", json={"mode": "parla", "titol": "Prova publicació"})
    assert resposta.status_code == 201
    projecte_id = resposta.json()["id"]
    bd = sessio()
    try:
        desar_segments(bd, projecte_id, SEGMENTS)
    finally:
        bd.close()
    return projecte_id


def test_api_publica_encua_i_retorna_202(entorn, monkeypatch):
    client, sessio = entorn
    projecte_id = _crea_projecte_amb_segments(client, sessio)
    encuats = []

    class CuaFalsa:
        def enqueue(self, funcio, *args):
            encuats.append((funcio.__name__, args))

    monkeypatch.setattr("app.rutes.projectes.obtenir_cua", lambda: CuaFalsa())

    resposta = client.post(
        f"/api/projectes/{projecte_id}/publica",
        json={"sortides": ["srt", "vtt"], "variant": "central", "veu": "matxa"},
    )

    assert resposta.status_code == 202
    assert resposta.json() == {"estat": "processant"}
    assert encuats == [("publicar_projecte", (projecte_id, ["srt", "vtt"], "central", "matxa"))]


def test_api_publica_valida_les_sortides(entorn):
    client, sessio = entorn
    projecte_id = _crea_projecte_amb_segments(client, sessio)

    for cos in ({}, {"sortides": ["mp3"]}):
        resposta = client.post(f"/api/projectes/{projecte_id}/publica", json=cos)
        assert resposta.status_code == 400
        assert "error" in resposta.json()


def test_api_publica_sense_segments(entorn):
    client, _sessio = entorn
    resposta = client.post("/api/projectes", json={"mode": "parla", "titol": "Buit"})
    projecte_id = resposta.json()["id"]

    resposta = client.post(f"/api/projectes/{projecte_id}/publica", json={"sortides": ["srt"]})

    assert resposta.status_code == 400
    assert "segments" in resposta.json()["error"]


def test_api_publica_projecte_inexistent(entorn):
    client, _sessio = entorn
    resposta = client.post("/api/projectes/que-no-existeix/publica", json={"sortides": ["srt"]})
    assert resposta.status_code == 404


def test_la_pagina_publicada_es_serveix_amb_els_seus_fitxers(entorn, tmp_path, monkeypatch):
    client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    projecte_id = _crea_projecte_amb_segments(client, sessio)

    assert client.get(f"/p/{projecte_id}").status_code == 404

    bd = sessio()
    try:
        projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
        publica_projecte(bd, projecte, SEGMENTS, ["srt", "vtt"], variant="balear")
    finally:
        bd.close()

    pagina = client.get(f"/p/{projecte_id}")
    assert pagina.status_code == 200
    assert "Prova publicació" in pagina.text
    assert '<base href="/p/' in pagina.text
    assert "balear" in pagina.text

    subtitols = client.get(f"/p/{projecte_id}/subtitols.vtt")
    assert subtitols.status_code == 200
    assert subtitols.headers["content-type"].startswith("text/vtt")
    assert subtitols.text.startswith("WEBVTT")

    qr = client.get(f"/p/{projecte_id}/qr.svg")
    assert qr.status_code == 200
    assert qr.headers["content-type"].startswith("image/svg+xml")

    assert client.get(f"/p/{projecte_id}/fitxer-estrany").status_code == 404


def test_api_serveix_la_veu_publicada(entorn, tmp_path, monkeypatch):
    client, sessio = entorn
    monkeypatch.setattr(dades, "DIRECTORI_PROJECTES", tmp_path / "projectes")
    monkeypatch.setenv("MATXA_URL", "https://matxa.exemple/v1/audio/speech")
    monkeypatch.setattr("app.clients.matxa.sintetitza", lambda text, veu=None, variant=None: b"ID3")
    projecte_id = _crea_projecte_amb_segments(client, sessio)

    bd = sessio()
    try:
        projecte = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
        publica_projecte(bd, projecte, SEGMENTS, ["audio"], variant="central")
    finally:
        bd.close()

    resposta = client.get(f"/p/{projecte_id}/veu.mp3")

    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("audio/mpeg")
    assert resposta.content == b"ID3"
