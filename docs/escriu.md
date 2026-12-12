# Escriu (F03): del text a la publicació

Què fa el mode Escriu, com es converteix el text en segments i quina ruta nova
s'ha afegit per al llenguatge clar.

## Flux

1. A **Escriu**, la persona escriu o enganxa el text (i hi pot posar el títol).
2. **Fes-ho més clar** demana `POST /api/clar` i ensenya les propostes frase a
   frase. Pot descartar-ne o continuar amb el text original si el model falla.
3. L'**editor de frases** parteix el text per signes de puntuació.
4. **Continua a publicar** crea el projecte (`mode: "escriu"`), hi puja el text
   amb `POST /api/projectes/{id}/fitxer` (`{"text": "..."}`) i el worker el
   converteix en segments amb temps (`processos/escriu.py`).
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
| Crida HTTP | `frontend/src/api.js` (`clarificarText`) |
| Prompt i parseo | `backend/app/processos/llenguatge_clar.py` |
| Ruta | `backend/app/rutes/clar.py` |
| Text → segments | `backend/app/processos/escriu.py` |

## Proves

```bash
docker compose exec backend python -m pytest app/tests/test_clar.py app/tests/test_escriu.py -q
```
