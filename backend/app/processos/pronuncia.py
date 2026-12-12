# Pronúncia (mode Escriu): adapta cada frase perquè la veu la llegeixi bé
# (números, dates, símbols) sense canviar el text que surt als subtítols.
# El resultat es desa a `segments.text_veu` i només el fa servir `sortides/veu.py`.

from app.clients import aina
# Es reutilitza el parseo de respostes del model (JSON, blocs de codi o llistes).
from app.processos.llenguatge_clar import _extreure_frases

MAXIM_FRASES = 60

INSTRUCCIONS = (
    "Ets un assistent de veu en català. Per a cada frase que rebràs, escriu com "
    "s'ha de pronunciar en veu alta: desplega els números, les dates, les sigles "
    "i els símbols (per exemple «1/1/2027» → «l'u de gener de dos mil vint-i-set»). "
    "No canviïs cap altra paraula ni l'ordre. Retorna només un objecte JSON amb "
    'una llista de frases en el mateix ordre: {"frases": ["primera", "segona"]}'
)


def pronunciar(frases: list[str]) -> list[str]:
    """Retorna una versió per llegir en veu alta per a cada frase. ValueError si falla."""
    originals = [(frase or "").strip() for frase in frases]
    if not originals:
        raise ValueError("No hi ha cap frase per pronunciar.")
    if any(not frase for frase in originals):
        raise ValueError("Hi ha alguna frase buida.")

    resposta = aina.chat(
        [
            {"role": "system", "content": INSTRUCCIONS},
            {"role": "user", "content": "\n".join(originals)},
        ]
    )
    propostes = _extreure_frases(resposta)
    if len(propostes) != len(originals):
        raise ValueError("El model no ha tornat una frase per cada original.")
    return propostes
