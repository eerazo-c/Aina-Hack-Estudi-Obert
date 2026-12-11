"""Proves de la lectura del vocabulari de LSC (sense internet: HTML d'exemple)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # per poder importar lsc
from lsc import referencies
from lsc.emmagatzematge import Magatzem

PAGINA = """
<table><thead><tr><th>Terme</th><th>URL</th><th>Àmbit</th><th>Paraules clau</th></tr></thead>
<tbody>
<tr><td>Aigua</td><td>https://youtu.be/AAAAAAAAAAA</td><td>Llar</td><td>Beure</td></tr>
<tr><td>Cotxe</td>
    <td>https://youtu.be/5roKTBbIR8o</td><td>Transports i mobilitat</td><td>Vehicle</td></tr>
<tr><td>Cotxe (CL)</td><td>https://youtu.be/2BWA2Acy-SQ</td><td>Transports</td><td>Vehicle</td></tr>
<tr><td>Telèfon (1)</td><td><a href="https://www.youtube.com/watch?v=TTTTTTTTTTT">vídeo</a></td><td>-</td><td></td></tr>
<tr><td>Telèfon (2)</td><td>https://youtu.be/SEGONSEGONS</td><td>-</td><td></td></tr>
<tr><td>Gat / gata</td><td>https://youtu.be/kXZylIjwSJI</td><td>Animals</td><td>Mix&#44; animal</td></tr>
<tr><td>Sense vídeo</td><td></td><td>-</td><td></td></tr>
</tbody></table>
"""


def test_llegir_taula():
    files = referencies.llegir_taula(PAGINA)
    assert ("Cotxe", "https://youtu.be/5roKTBbIR8o") in files
    assert ("Telèfon (1)", "https://www.youtube.com/watch?v=TTTTTTTTTTT") in files
    assert len(files) == 6  # la capçalera i la fila sense vídeo no hi són


def test_glosses_i_primer_enllac():
    enllacos = referencies.enllacos_per_glosa(referencies.llegir_taula(PAGINA))
    assert enllacos["COTXE"] == "https://youtu.be/5roKTBbIR8o"
    assert enllacos["COTXE_CL"] == "https://youtu.be/2BWA2Acy-SQ"
    assert enllacos["TELEFON"].endswith("TTTTTTTTTTT")  # la variant (1), no la (2)
    assert enllacos["GAT"] == "https://youtu.be/kXZylIjwSJI"


def test_desar_i_llegir_des_del_magatzem(tmp_path):
    magatzem = Magatzem(tmp_path)
    referencies.desar_enllacos(magatzem.referencia, {"AIGUA": "https://youtu.be/AAAAAAAAAAA"})
    assert magatzem.enllac_referencia("AIGUA") == "https://youtu.be/AAAAAAAAAAA"
    assert magatzem.enllac_referencia("NO") is None
