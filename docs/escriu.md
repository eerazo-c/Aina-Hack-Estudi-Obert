# Escriu (F03): del text a la publicació

Què fa el mode Escriu, com es converteix el text en segments i quines rutes noves
s'han afegit per al llenguatge clar, la importació i la pronunciació.

## Flux

1. A **Escriu**, la persona escriu, enganxa o puja un document (`.txt`, `.docx`,
   `.odt` o `.pdf`) i hi pot posar el títol. Tots quatre formats es llegeixen al
   backend; el PDF fa servir `pypdf`.
2. **Fes-ho més clar** demana `POST /api/clar` i ensenya les propostes frase a
   frase. Pot descartar-ne o continuar amb el text original si el model falla.
3. L'**editor de frases** parteix el text per signes de puntuació i proposa com
   ha de llegir la veu els números i les dates (per exemple «1/1/2027» →
   «l'u de gener…»). Si s'accepta, es desa a `segments.text_veu`: el subtítol no
   canvia, només com sona.
4. **Continua a publicar** crea el projecte (`mode: "escriu"`), hi puja el text
   amb `POST /api/projectes/{id}/fitxer` (`{"text": "..."}`), espera que el
   worker el deixi en estat `llest` i llavors obre Publicar. Així no es pot
   publicar abans que existeixin els segments.
5. Publicar genera les sortides triades (substítols, veu, lectura fàcil) i la
   Pàgina Oberta amb el QR.

## POST /api/clar

| Camp | Valor |
|---|---|
| Cos | `{"text": "..."}` (màxim 6.000 caràcters) |
| Resposta 200 | `{"frases": ["primera frase", "segona frase"]}` |
| Errors | 400 si el text és buit o massa llarg; 502 si el model d'Aina falla |

Fa servir `clients/aina.chat` amb `AINA_MODEL_CLAR`. El prompt i el parseo
(JSON, blocs de codi o llistes numerades) viuen a
`processos/llenguatge_clar.py`.

> **Confirmat amb Isra:** la ruta és al contracte de l'`AGENTS.md`.

## On és cada part

| Part | Fitxers |
|---|---|
| Pantalla i passos | `frontend/src/pantalles/Escriu.jsx` |
| Propostes de llenguatge clar | `frontend/src/components/EscriuClar/EscriuClar.jsx` |
| Pronúncia de les frases | `frontend/src/components/EscriuEditor/EscriuEditor.jsx` |
| Crida HTTP | `frontend/src/api.js` (`clarificarText`, `importarDocument`, `pronunciarFrases`) |
| Prompt i parseo | `backend/app/processos/llenguatge_clar.py`, `backend/app/processos/pronuncia.py` |
| Rutes | `backend/app/rutes/clar.py`, `backend/app/rutes/pronuncia.py` |
| Importació de documents | `backend/app/processos/documents.py`, `backend/app/rutes/importar.py` |
| Text → segments | `backend/app/processos/escriu.py` |

## POST /api/importar

| Camp | Valor |
|---|---|
| Cos | `multipart/form-data` amb `fitxer` (.txt, .docx, .odt o .pdf, màxim 5 MB) |
| Resposta 200 | `{"text": "..."}` |
| Errors | 400 si el format no és dels quatre, si el fitxer és buit o massa gran, o si el document no es pot llegir |

El parseo viu a `processos/documents.py`: `.docx` i `.odt` amb `zipfile` + XML
de la llibreria estàndard, i `.pdf` amb `pypdf`. Hi ha un límit de 20 MB
descomprimits per evitar fitxers maliciosos.

> **Confirmat amb Isra:** la ruta és al contracte de l'`AGENTS.md`.

## POST /api/pronuncia

| Camp | Valor |
|---|---|
| Cos | `{"frases": ["...", "..."]}` (màxim 60 frases i 6.000 caràcters) |
| Resposta 200 | `{"frases": ["...", "..."]}`, una per original i en el mateix ordre |
| Errors | 400 si no hi ha frases o el text és massa llarg; 502 si el model falla o no torna una frase per cada original |

El prompt viu a `processos/pronuncia.py`. El resultat es desa a
`segments.text_veu`; `sortides/veu.py` el fa servir per a Matxa i els subtítols
segueixen llegint `segments.text`.

> **Confirmat amb Isra:** la ruta és al contracte de l'`AGENTS.md`.

## Limitacions conegudes

- Els temps que ensenya l'editor són orientatius (15 caràcters per segon); el
  backend els recalcula en generar els segments.

## Proves

```bash
docker compose exec backend python -m pytest app/tests/test_clar.py app/tests/test_importar.py app/tests/test_pronuncia.py app/tests/test_escriu.py -q
```
