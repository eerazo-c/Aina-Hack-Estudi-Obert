# Estudi Obert — AINA Hack 2026

**Una creator/a parla, signa o escriu en català, i el resultat es publica accessible:**
subtítols, veu sintetitzada en la variant catalana que correspongui, text en lectura fàcil
i una Pàgina Oberta pública amb codi QR.

## Funcionalitats

| Prioritat | Funció | Descripció |
|---|---|---|
| 1 | **Parla (F01)** | Grava àudio → transcripció amb Whisper → segments editables amb subtítols |
| 1 | **Signa (F02)** | Grava vídeo de llengua de signes → reconeixement LSC (MediaPipe + DTW) → editor de gloses |
| 1 | **Editor (F04)** | Edita text, veu (com es llegeix), dubtes i marques de temps (Ctrl+Z) |
| 1 | **Subtítols (F06)** | Exporta `.srt` i `.vtt`; vídeo amb subtítols cremats |
| 1 | **Veu (F07)** | Sintetització amb Matxa/Aina en la variant escollida (central, balear, valencià…) |
| 1 | **Pàgina Oberta (F12)** | HTML públic amb QR, reproductor, subtítols i text |
| 2 | **Escriu (F03)** | Pujar `.txt`, `.docx`, `.odt`, `.pdf` (màx 5 MB) → processa com a Parla |
| 2 | **Prova-ho com… (F09)** | Previsualitza com veurà/haurà el contingut una persona |
| 2 | **Lectura fàcil (F09)** | Simplificació automàtica del text amb el model d'Aina |
| 2 | **Informe + Arregla-ho (F11)** | Indicadors d'accessibilitat amb correcció automàtica |
| 2 | **Fes-ho més clar** | Connexió amb el model d'Aina per simplificar text |

## Stack

| Capa | Tecnologia |
|---|---|
| Frontend | React 19 · Vite · react-aria-components · Plain CSS · JavaScript |
| Backend | Python 3.11 · FastAPI · httpx · RQ (Redis queue) |
| Bases de dades | SQLite (`dades/estudi.db`) · carpetes per projecte |
| IA — transcripció | Whisper (OpenAI) |
| IA — text | Models d'Aina via HTTP API |
| IA — veu | Matxa/Aina (central via API, local per variants balear/nord-occidental/valencià) |
| IA — signes | MediaPipe + DTW (lsc, vocabulari tancat de LSC) |
| Container | Docker Compose (backend · frontend · worker · Redis) |

## Estructura del projecte

```
backend/app/
  main.py            FastAPI app + registre de rutes
  rutes/             Routers REST (projectes, veus, pagina)
  processos/         parla.py · signa.py · escriu.py (input → segments)
  sortides/          subtitols.py · veu.py · lectura_facil.py · pagina_oberta.py
  informe/           Indicadors i correcció automàtica (F11)
  clients/aina.py    Client de l'API d'Aina (única crida a IA)
  clients/matxa_local.py  Client local Matxa (variants no centrals)
  dades.py           SQLite + carpetes de projectes
frontend/src/
  components/<Nom>/  Components React (JSX + CSS)
  pantalles/         Pantalles completes (Onboarding, Parla, Signa, Editor, Publicar…)
  hooks/             Custom hooks (useProjecte, usePreferencies…)
  estils/            Tokens CSS (Figma) + base.css
  api.js             Client HTTP (única crida al backend)
docs/
  flux-signa.md      Flux complet de Signa (gravació → entrenador → publicació)
  publicacio.md      Sortides, Pàgina Oberta i QR
  escriu.md          Flux d'Escriu i llenguatge clar
agents.md            Regles de codi, contracte API i arquitectura
```

## Instal·lació

### Prerequisits

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (amb Docker Compose)
- Python 3.11 (opcional, només per a l'intèrpret de Pylance a VS Code)

### Pas a pas

1. Clona el repositori:
   ```bash
   git clone https://github.com/estudiobert/Aina-Hack-Estudi-Obert.git
   cd Aina-Hack-Estudi-Obert
   ```

2. Copia el fitxer d'entorn i afegeix la teva clau d'Aina:
   ```bash
   cp .env.example .env
   # Edita .env i posa la teva AI_API_KEY
   ```

3. Construeix les imatges Docker:
   ```bash
   make build
   ```

4. (Opcional) Crea l'intèrpret de Python per a VS Code/Pylance:
   ```bash
   python3.11 -m venv backend/.venv
   backend/.venv/bin/pip install -r backend/requirements.txt
   ```
   Després recarrega la finestra de VS Code: *Developer: Reload Window*.

## Com executar

| Acció | Command |
|---|---|
| Engegar tot (`web` + `API` + `worker`) | `make up` |
| Aturar | `make down` |
| Reiniciar serveis | `make restart` |
| Veure logs de tot | `make logs` |
| Logs del backend (FastAPI) | `make logs-back` |
| Logs del worker (RQ) | `make logs-worker` |
| Logs del frontend (Vite) | `make logs-front` |
| Terminal al backend | `make shell-back` |
| Terminal al frontend | `make shell-front` |
| Lint frontend | `docker compose exec frontend npm run lint` |
| Proves del backend | `docker compose exec backend python -m pytest -q` |

### Accés

| Servei | URL |
|---|---|
| Aplicació web | <http://localhost:5173\> |
| API (FastAPI docs) | <http://localhost:8000/docs\> |

## Contracte API (resum)

| Mètode | Ruta | Descripció |
|---|---|---|
| `POST` | `/api/projectes` | Crea un projecte (`parla`, `signa` o `escriu`) |
| `POST` | `/api/projectes/{id}/fitxer` | Pujar àudio/vídeo o text |
| `GET` | `/api/projectes/{id}/estat` | Estat del treball en curs (polling) |
| `GET` | `/api/projectes/{id}/segments` | Segments transcrits/editats |
| `PATCH` | `/api/projectes/{id}/segments/{id}` | Editar un segment |
| `GET` | `/api/veus` | Llista de veus disponibles |
| `POST` | `/api/clar` | Simplificar text (F09) |
| `POST` | `/api/pronuncia` | Pronúncia correcta de números i dates |
| `POST` | `/api/importar` | Pujar fitxer per a Escriu (txt/docx/odt/pdf) |
| `POST` | `/api/projectes/{id}/publica` | Generar sortides (srt, vtt, video, audio, lectura_facil, pagina_oberta) |
| `GET` | `/api/projectes/{id}/informe` | Indicadors d'accessibilitat (F11) |
| `GET` | `/p/{id}` | Pàgina Oberta pública (HTML estàtic) |

## Regles de codi

- Tot el que s'escriva al producte és **en català** (noms, missatges, UI).
- Python: `snake_case`, sense accents; React: `camelCase` / `PascalCase`.
- Les claus API van només al `.env`; mai al codi ni als fitxers de configuració versionats.
- Una branch per funcionalitat (`f04-editor`), commits curts en imperatiu català.
- Només codi funcional arriba a `main`.

## Documents detallats

- [Flux de Signa (F02)](docs/flux-signa.md) — gravació, entrenador, LSC, editor de gloses
- [Publicació (F06–F12)](docs/publicacio.md) — subtítols, veu, Pàgina Oberta, QR
- [Escriu (F03) i llenguatge clar](docs/escriu.md) — pujada de fitxers, text simplificat
- [Regles i arquitectura (AGENTS.md)](agents.md) — contracte API, stack, convencions
