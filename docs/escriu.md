# Escriu (F03): del text a la publicació

Què fa el mode Escriu, com es converteix el text en segments i quina ruta nova
s'ha afegit per al llenguatge clar.

## Flux

1. A **Escriu**, la persona escriu, enganxa o puja un document (`.txt`, `.docx`
   o `.odt`) i hi pot posar el títol. El `.docx` i l'`.odt` es llegeixen amb la
   llibreria estàndard; el **PDF** necessita una dependència que l'equip encara
   no ha aprovat.
2. **Fes-ho més clar** demana `POST /api/clar` i ensenya les propostes frase a
   frase. Pot descartar-ne o continuar amb el text original si el model falla.
3. L'**editor de frases** parteix el text per signes de puntuació.
4. **Continua a publicar** crea el projecte (`mode: "escriu"`), hi puja el text
   amb `POST /api/projectes/{id}/fitxer` (`{"text": "..."}`), espera que el
   worker el deixi en estat `llest` i llavors obre Publicar. Així no es pot
   publicar abans que existeixin els segments.
5. Publicar genera les sortides triades (substítols, veu, lectura fàcil) i la
   Pàgina Oberta amb el QR.

## POST /api/clar (ruta afegida per a la demo)

| Camp | Valor |
|---|---|
| Cos | `{"text": "..."}` (màxim 6.000 caràcters) |
| Resposta 200 | `{"frases": ["primera frase", "segona frase"]}` |
| Errors | 400 si el text és buit o massa llarg; 502 si el model d'Aina falla |

Fa servir `clients/aina.chat` amb `AINA_MODEL_CLAR`. El prompt i el parseo
(JSON, blocs de codi o llistes numerades) viuen a
`processos/llenguatge_clar.py`.

> **Pendent de confirmar amb Isra:** aquesta ruta no és al contracte de
> l'`AGENTS.md`. Cal validar-la i afegir-la-hi si l'equip la dona per bona.

## On és cada part

| Part | Fitxers |
|---|---|
| Pantalla i passos | `frontend/src/pantalles/Escriu.jsx` |
| Propostes de llenguatge clar | `frontend/src/components/EscriuClar/EscriuClar.jsx` |
| Crida HTTP | `frontend/src/api.js` (`clarificarText`, `importarDocument`) |
| Prompt i parseo | `backend/app/processos/llenguatge_clar.py` |
| Ruta | `backend/app/rutes/clar.py` |
| Importació de documents | `backend/app/processos/documents.py`, `backend/app/rutes/importar.py` |
| Text → segments | `backend/app/processos/escriu.py` |

## POST /api/importar (ruta afegida per a la demo)

| Camp | Valor |
|---|---|
| Cos | `multipart/form-data` amb `fitxer` (.txt, .docx o .odt, màxim 5 MB) |
| Resposta 200 | `{"text": "..."}` |
| Errors | 400 si el format no és dels tres, si el fitxer és buit o massa gran, o si el document no es pot llegir |

El parseo viu a `processos/documents.py` i fa servir només la llibreria
estàndard (`zipfile` + XML), amb un límit de 20 MB descomprimits per evitar
fitxers maliciosos. **El PDF queda fora** fins que l'equip aprovi `pypdf` o
equivalent i s'afegeixi a `requirements.txt`.

> **Pendent de confirmar amb Isra:** igual que `/api/clar`, aquesta ruta no és
> al contracte de l'`AGENTS.md`.

## Limitacions conegudes

- **PDF**: no es pot llegir sense una dependència nova (pendent d'aprovació).
- L'editor de frases no proposa com ha de sonar cada número: la proposta de veu
  que hi ha a `EscriuEditor` és de la maqueta i només surt amb les frases
  d'exemple. El text editat sí que passa al projecte i a la veu final.
- Els temps que ensenya l'editor són orientatius (15 caràcters per segon); el
  backend els recalcula en generar els segments.

## Proves

```bash
docker compose exec backend python -m pytest app/tests/test_clar.py app/tests/test_escriu.py -q
```
