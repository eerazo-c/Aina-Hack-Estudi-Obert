"""Proves de POST /api/importar: .txt, .docx i .odt cap a text pla."""

import io
import zipfile

from app.processos.documents import _text_de_txt, text_del_fitxer


def _docx(*paragrafs: str) -> bytes:
    """Un .docx mínim amb un paràgraf per element."""
    xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        + "".join(f"<w:p><w:r><w:t>{paragraf}</w:t></w:r></w:p>" for paragraf in paragrafs)
        + "</w:body></w:document>"
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as document:
        document.writestr("word/document.xml", xml)
    return buffer.getvalue()


def _odt_amb_cos(cos: str) -> bytes:
    """Un .odt mínim amb el cos XML que li passin (paràgrafs, espais…)."""
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content '
        'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">'
        f"<office:body><office:text>{cos}</office:text></office:body>"
        "</office:document-content>"
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as document:
        document.writestr("content.xml", xml)
    return buffer.getvalue()


def _odt(*paragrafs: str) -> bytes:
    """Un .odt mínim amb un paràgraf per element."""
    return _odt_amb_cos("".join(f"<text:p>{paragraf}</text:p>" for paragraf in paragrafs))


def test_el_txt_accepta_utf8_i_latin1():
    assert _text_de_txt("Bon dia, cafè.".encode("utf-8")) == "Bon dia, cafè."
    assert _text_de_txt("Bon dia, cafè.".encode("latin-1")) == "Bon dia, cafè."


def test_el_docx_retorna_els_paragrafs():
    text = text_del_fitxer("prova.docx", _docx("Bon dia.", "Com va?"))

    assert text == "Bon dia.\nCom va?"


def test_l_odt_retorna_els_paragrafs_i_els_espais():
    contingut = _odt_amb_cos("<text:p>Bon dia.</text:p><text:p>A<text:s/>tothom</text:p>")

    text = text_del_fitxer("prova.odt", contingut)

    assert text == "Bon dia.\nA tothom"


def test_un_format_no_suportat_dona_error_en_catala():
    try:
        text_del_fitxer("prova.pdf", b"%PDF-1.4")
    except ValueError as error:
        assert "Format no suportat" in str(error)
    else:
        raise AssertionError("Un PDF hauria de fallar fins que s'aprovi la dependència.")


def test_api_importa_un_txt(entorn):
    client, _sessio = entorn

    resposta = client.post(
        "/api/importar",
        files={"fitxer": ("prova.txt", "Bon dia.".encode("utf-8"), "text/plain")},
    )

    assert resposta.status_code == 200
    assert resposta.json() == {"text": "Bon dia."}


def test_api_importa_un_docx(entorn):
    client, _sessio = entorn

    resposta = client.post(
        "/api/importar",
        files={
            "fitxer": (
                "prova.docx",
                _docx("Bon dia.", "Com va?"),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert resposta.status_code == 200
    assert resposta.json()["text"] == "Bon dia.\nCom va?"


def test_api_importa_un_odt(entorn):
    client, _sessio = entorn

    resposta = client.post(
        "/api/importar",
        files={"fitxer": ("prova.odt", _odt("Bon dia."), "application/vnd.oasis.opendocument.text")},
    )

    assert resposta.status_code == 200
    assert resposta.json()["text"] == "Bon dia."


def test_api_rebutja_un_pdf(entorn):
    client, _sessio = entorn

    resposta = client.post(
        "/api/importar",
        files={"fitxer": ("prova.pdf", b"%PDF-1.4", "application/pdf")},
    )

    assert resposta.status_code == 400
    assert "Format no suportat" in resposta.json()["error"]


def test_api_rebutja_un_fitxer_buit(entorn):
    client, _sessio = entorn

    resposta = client.post(
        "/api/importar",
        files={"fitxer": ("buit.txt", b"", "text/plain")},
    )

    assert resposta.status_code == 400
    assert "buit" in resposta.json()["error"]


def test_api_rebutja_un_docx_malmes(entorn):
    client, _sessio = entorn

    resposta = client.post(
        "/api/importar",
        files={"fitxer": ("trencat.docx", b"aixo no es un zip", "application/octet-stream")},
    )

    assert resposta.status_code == 400
    assert "malmès" in resposta.json()["error"]


def test_api_rebutja_un_fitxer_massa_gran(entorn, monkeypatch):
    client, _sessio = entorn
    monkeypatch.setattr("app.rutes.importar.MAXIM_FITXER", 10)

    resposta = client.post(
        "/api/importar",
        files={"fitxer": ("gran.txt", b"a" * 20, "text/plain")},
    )

    assert resposta.status_code == 400
    assert "massa gran" in resposta.json()["error"]


def test_un_document_sense_text_dona_error(entorn):
    client, _sessio = entorn

    resposta = client.post(
        "/api/importar",
        files={"fitxer": ("buit.docx", _docx(), "application/octet-stream")},
    )

    assert resposta.status_code == 400
    assert "cap text" in resposta.json()["error"]
