# Estudi Obert — team ft_IA, AINA Hack 2026

Web app: a creator speaks (Parla), signs in Catalan Sign Language (Signa) or writes (Escriu),
reviews the result in an editor and publishes it accessibly (subtitles, voice in their Catalan
variant, easy-read text, and a public "Pàgina Oberta" with a QR code).
Hackathon: 11–12 Dec 2026. Goal: one demo that works end to end.

## Scope: build in this order

| Priority | Features | Rule |
|---|---|---|
| 1. Demo path | F01 Parla, F04 editor, F06 subtitles, F07 voice, F12 Pàgina Oberta; F02 Signa | Build first. Nothing else until this path works. |
| 2. Important | F03 Escriu, F08 choose voice, F09 easy-read, F10 "Prova-ho com…", F11 report + "Arregla-ho" | Only when the demo path works. |
| 3. Not now | F05 glossary, F13 embed, F14 vertical 9:16 video, F15 impact counter, F16–F18 | Do not build unless the person asking names it. |

Edge cases the demo never hits: no special handling; fail with a clear Catalan error message.

First task of day 1: make `processos/parla.py` return fixed segments for the example project
"Pa de pagès" (no model calls) so the editor (F04) and the outputs can be built in parallel with
the real pipeline. Replace the stub with the real pipeline as soon as it works end to end.

## Language rules (IMPORTANT)

Instructions here are in English. **Everything written into the product is in Catalan.**
Answer the team in Spanish.

| What | Language and form | Example |
|---|---|---|
| Python names | Catalan, snake_case, no accents/`ç` | `transcriure_audio`, `confianca` |
| Python constants / classes | UPPER_SNAKE / PascalCase | `TEMPS_MAXIM_S`, `Classificador` |
| JS variables and functions | Catalan, camelCase | `projecteActual`, `carregarSegments` |
| React components and their files | Catalan, PascalCase, file = component | `BotoPrincipal/BotoPrincipal.jsx` → `<BotoPrincipal>` |
| React props | Catalan, camelCase; callbacks start with `en` | `etiqueta`, `recorregut`, `enPremer`, `enCanviar` |
| Event handlers inside a component | `gestiona` + action | `gestionaDesa`, `gestionaCanviVeu` |
| Custom hooks | `use` (React requires it) + Catalan | `useProjecte`, `useEstatProces` |
| CSS classes and variables | Catalan, kebab-case, BEM | `.boto--principal`, `--color-text` |
| API routes, JSON fields, SQLite tables/columns | Catalan, snake_case, no accents | `/api/projectes`, `creat_el` |
| Comments, docstrings, commits, error messages, UI text, `aria-label` | Catalan with accents | `# Talla l'àudio per silencis` |
| Kept as is | Language keywords, library APIs (`useState`, `onPress`), existing env vars (`AI_API_KEY`) | |

Wrong: `handleClick`, `onSave` as our own prop, `def transcribe(path)`, `{"start": 1.2}`, `<PrimaryButton>`.

## Working rules

- **Dependencies:** ask before adding any package. If approved, add it to `backend/requirements.txt`
  (pinned) or via `make install-front pkg=<name>`, then `make build`. Never install only inside a
  running container.
- **Unclear contract:** if a route, field or behaviour is not defined below, propose it in one line
  and ask before implementing. Do not invent it silently.
- **Structure:** read files before changing them and follow their style. Use the layout below;
  create missing folders with these names; add no other layers. Isra (Technical Lead) decides
  architecture.
- **Comments:** logic files (`rutes/`, `processos/`, `sortides/`, `informe/`, `clients/`,
  `pantalles/`) start with a 1–3 line header saying what the file does. Comment decisions that are
  not obvious from the code, saying *why*. Skip headers on trivial files (`__init__.py`, CSS, small
  components).
- **Secrets:** keys live only in `.env`; `.env.example` lists the names with empty values. Never
  print a key or write it in code.
- **Accessibility is the product:** see skill `component-react`.
- **Git:** one branch per feature (`f04-editor`), small commits in Catalan imperative
  ("Afegeix la transcripció per trossos"). Only working code reaches `main`.

## Stack and commands

- Backend: Python 3.11 + FastAPI + httpx in Docker → `backend/app/`
- Frontend: React 19 + Vite + `react-aria-components`, JavaScript (no TypeScript) → `frontend/src/`.
  Plain CSS with Figma token variables. **No Tailwind, no CSS-in-JS, no UI kits.**
- Data: SQLite index at `dades/estudi.db` + one folder per project `dades/projectes/{id}/` (git-ignored)
- AI: Aina models via HTTP API → skill `models-aina`
- Voice (F07): Matxa via API for the central variant (default and fallback); Matxa multiaccent
  running locally for balear, nord-occidental and valencià, only if Isra's test passes (< 30 s per
  sentence). `sortides/veu.py` picks by variant; local client in `clients/matxa_local.py`.
- Signs: library `lsc` in `backend/app/sign_language/lsc_reconeixement/` (MediaPipe + DTW, LSC closed vocabulary).

| Task | Command (repo root) |
|---|---|
| First start, or after changing dependencies | `make build` |
| Start | `make up` → web http://localhost:5173, API http://localhost:8000 |
| Logs | `make logs-back` / `make logs-front` |
| Frontend lint | `docker compose exec frontend npm run lint` |
| Sign library tests | `docker compose run --rm backend python -m pytest app/sign_language/lsc_reconeixement/tests -q` |
| Backend tests | `docker compose exec backend python -m pytest -q` |

## Repository layout

```
backend/app/
  main.py          app + router registration
  rutes/           one FastAPI router per file (projectes.py, veus.py, pagina.py = only serves
                   the files already in publicat/, never builds HTML)
  processos/       parla.py · signa.py · escriu.py — input file → segments
  sortides/        subtitols.py · veu.py · lectura_facil.py · pagina_oberta.py (builds HTML + QR)
  informe/         indicators and automatic fixes (F11)
  clients/aina.py  the ONLY place that calls the Aina API
  clients/matxa_local.py  local Matxa multiaccent (non-central variants)
  dades.py         SQLite + project folders
frontend/src/
  components/<Nom>/<Nom>.jsx + <Nom>.css
  pantalles/<Nom>.jsx   one screen per file, named as in Figma
  hooks/           custom hooks (useProjecte.js)
  estils/          tokens.css (from Figma) + base.css
  api.js           the ONLY place that calls the backend
```

## API contract (confirm changes with Isra)

Slow processing runs as jobs in the Redis queue (`REDIS_URL`), executed by a separate worker
process; Isra picks the queue library (RQ recommended for its simplicity). Routes only enqueue and
return 202; the worker writes progress that `estat` reads. The frontend polls `estat` every second.

| Route | Body | Success | Response |
|---|---|---|---|
| `POST /api/projectes` | `{"mode": "parla"\|"signa"\|"escriu", "titol"}` | 201 | `Projecte` |
| `POST /api/projectes/{id}/fitxer` | multipart `fitxer` (video) or `{"text"}` (Escriu) | 202 | `{"estat": "processant"}` |
| `GET /api/projectes/{id}/estat` | — | 200 | `{"estat": "processant"\|"llest"\|"error", "pas", "total_passos", "missatge"}` |
| `GET /api/projectes/{id}/segments` | — | 200 | `[Segment]`, each with `signes: [Signe]` when mode is signa |
| `PATCH /api/projectes/{id}/segments/{segment_id}` | any of `text`, `text_veu`, `inici`, `fi` | 200 | `Segment`; server sets `editat=true`, `dubte=null` |
| `PATCH /api/projectes/{id}/signes/{signe_id}` | `{"triat": "<glosa>"}` | 200 | `Signe` |
| `GET /api/veus` | — | 200 | `[{"id", "nom", "variant", "mostra_url"}]` |
| `POST /api/clar` | `{"text"}` | 200 | `{"frases": [string]}`; 400 if the text is empty or too long, 502 if the model fails |
| `POST /api/importar` | multipart `fitxer` (`.txt`, `.docx`, `.odt`, `.pdf`, max 5 MB) | 200 | `{"text"}` |
| `POST /api/pronuncia` | `{"frases": [string]}` (max 60) | 200 | `{"frases": [string]}`, same order; how the voice should read numbers and dates |
| `POST /api/projectes/{id}/publica` | `{"sortides": ["srt","vtt","video","audio","lectura_facil"], "variant", "veu"}` (any subset) | 202 | `{"estat": "processant"}`. Always also generates the Pàgina Oberta and its QR (see below) |
| `GET /api/projectes/{id}/informe` | — | 200 | `[IndicadorInforme]` |
| `POST /api/projectes/{id}/informe/{indicador}/arregla` | — | 200 | `IndicadorInforme` |
| `GET /p/{id}` | — | 200 | Pàgina Oberta: **static HTML** generated at publish in `dades/projectes/{id}/publicat/`, served by the backend (not a React route) |

Outputs: `srt`/`vtt` subtitle files; `video` = original video with burned-in subtitles (F06);
`audio` = Matxa voice in the chosen variant (it reads `text_veu` when the segment has one);
`lectura_facil` = easy-read text + its audio. The
Pàgina Oberta (`pagina_oberta`) is generated on every publish into `dades/projectes/{id}/publicat/`
(`index.html`, the media files it plays and `qr.svg` pointing to its public URL). The QR library
needs approval like any dependency.

The Pàgina Oberta is public and shows user text: escape every user-provided value with
`html.escape()` when writing the HTML (titles, segments, easy-read text). Never insert user text
inside `<script>` or HTML attributes without escaping.

Errors: `{"error": "<missatge en català>"}` with 400 (bad input), 404 (not found), 502 (Aina model
failed after one retry and there is no cached result). If `lsc` finds no signs, it is not an error:
return the segment with `dubte: "confianca_baixa"`. Times are seconds with 2 decimals.

## Data model (SQLite)

Lists are stored as JSON text. `lsc.reconeixer()` already returns signs with these field names;
the adapter from its output to the tables lives in `processos/signa.py`.

```sql
projectes(id TEXT PK, mode TEXT, titol TEXT, creat_el TEXT, estat TEXT, ruta_origen TEXT)
segments(id INTEGER PK, projecte_id TEXT FK, ordre INTEGER, inici REAL, fi REAL, text TEXT,
         text_veu TEXT NULL,        -- how the voice reads it; null = use text
         dubte TEXT NULL,            -- null | 'audio_baix' | 'soroll' | 'confianca_baixa'
         editat INTEGER DEFAULT 0)
signes(id INTEGER PK, segment_id INTEGER FK, inici REAL, fi REAL, glosa TEXT, confianca REAL,
       revisar INTEGER, motiu TEXT NULL, alternatives TEXT, -- JSON [{"glosa","confianca"}]
       triat TEXT NULL)
sortides(id INTEGER PK, projecte_id TEXT FK, tipus TEXT, -- 'srt'|'vtt'|'video'|'audio'|'lectura_facil'|'pagina_oberta'
         variant TEXT NULL, veu TEXT NULL, ruta TEXT)
indicadors_informe(id INTEGER PK, projecte_id TEXT FK, indicador TEXT, abans REAL, despres REAL NULL,
                   arreglable INTEGER, arreglat INTEGER DEFAULT 0)
```

## When to use skills and subagents

| Situation | Use |
|---|---|
| Touching `clients/aina.py` or any code that calls an Aina model | skill `models-aina` |
| Any work in `frontend/src/` | skill `component-react` |
| Demo, pitch, rehearsal, video or submission | skill `preparar-demo` |
| Before merging any `fXX-*` branch into `main` | subagent `revisor-codi` |
| After changing `backend/app/sign_language/lsc_reconeixement/`, or when the pitch needs accuracy numbers | subagent `provador-signes` |

No orchestrators, no agents talking to each other. One person, one branch, one session.

## Before you say a change is done

- [ ] All new names follow the language table; no English or Spanish identifiers.
- [ ] Routes and fields match the contract above (or the change was agreed).
- [ ] No keys or `.env` content in the diff.
- [ ] UI: React Aria for interactive elements, visible focus, `var(--…)` only.
- [ ] Ran the relevant command from the table and it passed; say which one.
