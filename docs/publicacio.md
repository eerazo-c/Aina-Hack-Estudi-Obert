# Publicació: sortides, Pàgina Oberta i QR

Què passa quan algú prem **Publica**, què es genera i on, i què queda pendent.

## Flujo

```
POST /api/projectes/{id}/publica      →  202 {"estat":"processant"}   (encua i respon)
        ↓ Redis/RQ
worker: publicar_projecte()           →  app/sortides/publica_projecte()
        ↓
dades/projectes/{id}/publicat/        →  index.html · qr.svg · subtitols.srt · subtitols.vtt · video.mp4
        ↓
GET /p/{id}                           →  serveix aquell HTML (i els seus fitxers)
```

L'estat del projecte passa a **`publicant`** i, en acabar, a **`publicat`** (ho retorna
`GET /api/projectes/{id}/estat`).

## Què es genera

| Sortida (`sortides`) | Estat | Fitxer |
|---|---|---|
| `srt` | ✅ | `subtitols.srt` (numerat, `HH:MM:SS,mmm`, dues línies com a UNE 153010) |
| `vtt` | ✅ | `subtitols.vtt` (el que reprodueix el navegador; text escapat) |
| `pagina_oberta` | ✅ sempre | `index.html` + `qr.svg` |
| `video` | ⏳ pendent | El vídeo original **sí** que es copia com a `video.mp4` perquè la pàgina el reprodueixi amb `<track>`; el que falta és cremar els subtítols a dins (necessita ffmpeg) |
| `audio` | ✅ si Matxa está configurado | `veu.mp3` (la voz de la variante elegida) |
| `lectura_facil` | ⏳ pendent | Text fàcil amb Aina (F09) |

Les que estan pendents **no fan fallar la publicació**: es queden fora de `sortides` i el
worker les anota a la sortida estàndard (`Sortides encara no connectades: …`). La pàgina es
genera igualment, així la demo no es trenca.

## La Pàgina Oberta

`sortides/pagina_oberta.py` escriu un HTML autocontingut (CSS incrustat, sense JavaScript):

- `<html lang="ca">`, títol i transcripció **escatats amb `html.escape()`**; res de text
  d'usuari dins d'atributs sense escapar.
- `<video controls>` amb `<track kind="subtitles" src="subtitols.vtt">` si hi ha subtítols.
- Transcripció en un paràgraf (uneix els `text` dels segments) i bloc de versió fàcil si un
  dia se'n genera.
- `qr.svg` amb **segno** (Python pur) apuntant a `URL_PUBLICA/p/{id}`, més l'enllaç en text.

Les rutes només serveixen una **llista blanca** de noms (`index.html`, `subtitols.vtt`,
`subtitols.srt`, `video.mp4`, `qr.svg`, `lectura_facil.txt`): no es pot demanar cap altre
fitxer ni sortir de la carpeta.

## La veu (F07): Matxa amb l'API d'Aina

**Provat i funcionant** amb `https://hackathon-api.applied-intelligence.bsc.es/v1` (clau a
`AINA_API_KEY` del `.env`):

```
GET  /models        → 16 models (matxa-tts-ca, whisper-large-v3-ca, catdecide-1, …)
POST /audio/speech  → 200 audio/mpeg
```

Models de l'API que ens interessen:

| Model | Per a què |
|---|---|
| `matxa-tts-ca` | Veu en català (F07) |
| `whisper-large-v3-ca` | Transcripció de català → el pipeline real de Parla (F01) |
| `catdecide-1` | Llenguatge clar → lectura fàcil (F09) |

- **Endpoint:** `POST {MATXA_URL}` (per defecte
  `https://hackathon-api.applied-intelligence.bsc.es/v1/audio/speech`), format compatible
  amb l'API d'OpenAI: `{model, input, voice, response_format}` → bytes d'àudio.
- **Model:** `matxa-tts-ca`. **Veus:** `"0"`–`"7"` (quatre dialectes, dues veus per dialecte;
  l'ordre no és públic).
- **Clau:** `MATXA_CLAU`, o `AINA_API_KEY` / `AI_API_KEY` si no se n'ha posat cap.
- **Mapatge variant → veu:** `VEUS_PER_VARIANT` a `sortides/veu.py`
  (central 0, balear 2, nord-occidental 4, valencià 6). Es pot canviar per entorn amb
  `MATXA_VEU_CENTRAL`, `MATXA_VEU_BALEAR`, `MATXA_VEU_NORD_OCCIDENTAL`, `MATXA_VEU_VALENCIA`.
- Si hi ha un **Matxa multiaccent local**, es pot apuntar amb `MATXA_URL_MULTIACCENT` i les
  variants no centrals hi aniran.

Provar el servei sense publicar res:

```bash
docker compose exec backend python -m app.clients.matxa "Bon dia" /app/data/prova.mp3
open data/prova.mp3                       # és al volum, visible des de l'ordinador

# Escoltar les vuit veus i decidir quin dialecte és cadascuna
docker compose exec backend python -m app.clients.matxa --mostra-veus /app/data
open data/veu_0.mp3 … data/veu_7.mp3
```

Quan `MATXA_URL` i la clau hi són, publicar genera `veu.mp3`, el desa a la taula `sortides` i
la Pàgina Oberta en treu el reproductor. Si no hi són, la veu queda **pendent** i la
publicació no falla.


| Variable | Per defecte | Què fa |
|---|---|---|
| `URL_PUBLICA` | `http://localhost:8000` | URL que es posa al QR i a l'enllaç de la pàgina |
| `DIRECTORI_PROJECTES` | `/app/data/projectes` | On es generen les carpetes públiques |

## Provar-ho

```bash
make up
PID=$(curl -s -X POST localhost:8000/api/projectes -H 'Content-Type: application/json' \
  -d '{"mode":"parla","titol":"Prova"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
curl -s -X POST localhost:8000/api/projectes/$PID/fitxer -F "fitxer=@el_meu_video.mp4"
sleep 5
curl -s -X POST localhost:8000/api/projectes/$PID/publica \
  -H 'Content-Type: application/json' -d '{"sortides":["srt","vtt"],"variant":"central"}'
sleep 5
curl -s localhost:8000/api/projectes/$PID/estat          # {"estat":"publicat",...}
curl -s -o pagina.html -w '%{http_code}\n' localhost:8000/p/$PID
curl -s -w '%{content_type}\n' localhost:8000/p/$PID/qr.svg
```

## Proves

`backend/app/tests/test_publicacio.py` (11 proves): format de temps i de línies, SRT/VTT,
escapament del text a la pàgina, generació de fitxers + files de `sortides`, `POST /publica`
(202, 400 i 404) i `GET /p/{id}` amb els seus fitxers.

```bash
docker compose exec backend python -m pytest app/tests/test_publicacio.py -q
```
