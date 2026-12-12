# Importació de documents per al mode Escriu: converteix .txt, .docx i .odt en
# text pla. Fa servir només la llibreria estàndard (zipfile + XML): el PDF
# necessita una dependència que l'equip ha d'aprovar abans d'afegir-la.

import io
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

from pypdf import PdfReader
from pypdf.errors import PdfReadError

EXTENSIONS_PERMESES = (".txt", ".docx", ".odt", ".pdf")

# Els documents són text: més enllà d'això, o és un error o és un atac.
MAXIM_DESCOMPRIMIT = 20 * 1024 * 1024

NS_WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NS_TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"


def _text_de_txt(contingut: bytes) -> str:
    """Decodifica el text provant UTF-8 (amb BOM) i, si no, l'alfabet occidental."""
    for codificacio in ("utf-8-sig", "latin-1"):
        try:
            return contingut.decode(codificacio).strip()
        except UnicodeDecodeError:
            continue
    raise ValueError("No hem pogut llegir el text del fitxer.")


def _obre_zip(contingut: bytes, extensio: str) -> zipfile.ZipFile:
    """Obre el document com a ZIP comprovant que no descomprimeixi massa."""
    try:
        document = zipfile.ZipFile(io.BytesIO(contingut))
    except zipfile.BadZipFile as error:
        raise ValueError(f"El fitxer {extensio} està malmès o no és un document.") from error

    mida = sum(info.file_size for info in document.infolist())
    if mida > MAXIM_DESCOMPRIMIT:
        document.close()
        raise ValueError("El document és massa gran per llegir-lo.")
    return document


def _text_de_docx(contingut: bytes) -> str:
    """Extreu els paràgrafs de word/document.xml."""
    document = _obre_zip(contingut, ".docx")
    try:
        with document.open("word/document.xml") as fitxer:
            arbre = ET.parse(fitxer)
    except KeyError as error:
        raise ValueError("Aquest .docx no sembla un document de Word.") from error
    except ET.ParseError as error:
        raise ValueError("No hem pogut llegir el contingut del .docx.") from error
    finally:
        document.close()

    paragrafs = []
    for paragraf in arbre.iter(f"{NS_WORD}p"):
        text = "".join(node.text or "" for node in paragraf.iter(f"{NS_WORD}t")).strip()
        if text:
            paragrafs.append(text)
    return "\n".join(paragrafs).strip()


def _text_del_paragraf_odt(paragraf) -> str:
    """Reconstrueix un paràgraf ODT: els espais i els salts són elements buits.

    En XML, el text que va després d'un element fill és el `tail` d'aquell fill:
    si no es recorre, `<text:p>A<text:s/>tothom</text:p>` perdria «tothom».
    """
    trossos = []

    def recorre(node):
        if node.text:
            trossos.append(node.text)
        if node.tag == f"{NS_TEXT}s":
            trossos.append(" " * int(node.get(f"{NS_TEXT}c", "1")))
        elif node.tag == f"{NS_TEXT}tab":
            trossos.append("\t")
        elif node.tag == f"{NS_TEXT}line-break":
            trossos.append("\n")
        for fill in node:
            recorre(fill)
            if fill.tail:
                trossos.append(fill.tail)

    recorre(paragraf)
    return "".join(trossos).strip()


def _text_de_odt(contingut: bytes) -> str:
    """Extreu els paràgrafs i títols de content.xml."""
    document = _obre_zip(contingut, ".odt")
    try:
        with document.open("content.xml") as fitxer:
            arbre = ET.parse(fitxer)
    except KeyError as error:
        raise ValueError("Aquest .odt no sembla un document de text.") from error
    except ET.ParseError as error:
        raise ValueError("No hem pogut llegir el contingut del .odt.") from error
    finally:
        document.close()

    paragrafs = []
    for node in arbre.iter():
        if node.tag in (f"{NS_TEXT}p", f"{NS_TEXT}h"):
            text = _text_del_paragraf_odt(node)
            if text:
                paragrafs.append(text)
    return "\n".join(paragrafs).strip()


def _text_de_pdf(contingut: bytes) -> str:
    """Extreu el text de cada pàgina del PDF (pypdf)."""
    try:
        lector = PdfReader(io.BytesIO(contingut))
    except (PdfReadError, ValueError, OSError) as error:
        raise ValueError("No hem pogut llegir el PDF.") from error

    if lector.is_encrypted:
        raise ValueError("El PDF està protegit amb contrasenya i no el podem llegir.")

    pagines = []
    for pagina in lector.pages:
        text = (pagina.extract_text() or "").strip()
        if text:
            pagines.append(text)
    return "\n".join(pagines).strip()


def text_del_fitxer(nom: str, contingut: bytes) -> str:
    """Retorna el text pla del document. Llança ValueError amb un missatge en català."""
    extensio = Path(nom or "").suffix.lower()
    if extensio not in EXTENSIONS_PERMESES:
        raise ValueError("Format no suportat: puja un .txt, .docx, .odt o .pdf.")

    if extensio == ".txt":
        text = _text_de_txt(contingut)
    elif extensio == ".docx":
        text = _text_de_docx(contingut)
    elif extensio == ".odt":
        text = _text_de_odt(contingut)
    else:
        text = _text_de_pdf(contingut)

    if not text:
        raise ValueError("El document no té cap text que es pugui llegir.")
    return text
