# Flujo de Signa (F02): de grabar los vídeos a publicar

Guía para **Eli y su agente**. Explica qué está hecho, qué falta y cómo hacerlo en orden,
con los comandos exactos y cómo comprobar cada paso.

> **Resumen en una línea:** el flujo (subir vídeo → reconocer → editar → guardar la
> corrección) **ya funciona y está probado**; lo único que falta son los datos: el vocabulario,
> los vídeos y el modelo entrenado. Eso es lo que se hace en los pasos 1 a 4.

| Estado | Pieza |
|---|---|
| ✅ Hecho | API de proyectos, cola Redis + worker, tablas `segments`/`signes`, `GET /segments`, `PATCH /segments/{id}`, `PATCH /signes/{id}` |
| ✅ Hecho | `processos/signa.py`: adapta el motor LSC a segmentos y signos (contrato de AGENTS) |
| ✅ Hecho | Pantalla `Signa` + editor que guarda la glosa elegida |
| ✅ Hecho | 137 tests en verde (los 3 que fallan son por el vocabulario que falta, ver §8) |
| ❌ Falta | `data/vocabulari.json` (20 signos) |
| ❌ Falta | `data/raw/<LSC_…>/` con los vídeos |
| ❌ Falta | `models/model_lsc.npz` + `models/vocabulari.json` (salen del paso 4) |

Todo lo que hay que crear vive en `backend/app/sign_language/`. **No toques** el motor
(`lsc_reconeixement/lsc/`) para esto: el flujo ya lo consume tal como está.

---

## 1. Paso 1 · Crear el vocabulario (`data/vocabulari.json`)

Sin este fichero no se puede procesar, ni entrenar, ni consultar el estado
(`GET /api/signa/estat` responde **503** con un mensaje claro hasta que exista).

Es un objeto JSON `clave → texto`:

- **Clave:** identificador `LSC_` + MAYÚSCULAS y números, sin acentos ni espacios
  (se valida con `LSC_[A-Z0-9]+`; el `_` separa palabras).
- **Valor:** el texto en catalán que se verá en los subtítulos.
- Una **carpeta por identificador** en `data/raw/`.
- **Tamaño acordado: 30 signos.** El test del vocabulario comprueba que hay al menos 20 y que
  las carpetas coinciden con el JSON; los dos tests de la API comparan con el propio fichero,
  así que si añadís más signos **no hay que tocar los tests**.

Datos que **ya fijan los tests** (no los cambies):

```json
{ "LSC_ADEU": "Adéu", "LSC_BONA_NIT": "Bona nit", "LSC_NOM": "Nom" }
```

> **Ja està creat:** `backend/app/sign_language/data/vocabulari.json` té els **30 signes** i una
> carpeta per signe a `data/raw/`. El vocabulari és d'**indicacions** (guion «Com arribar al
> mercat»): els 12 de la demo són **HOLA, MERCAT, ANAR, ARRIBAR, DRETA, ESQUERRA, DAVANT,
> GIRAR, CARRER, AQUÍ, GRÀCIES i ADÉU**. Atenció: **DRETA i ESQUERRA** són gairebé iguals i és
> el parell que més es pot confondre; hi ha d'anar a la matriu de confusions de `avaluacio.json`.

El fichero ya existe. Para **añadir un signo**, añade la clave y crea la carpeta (el script de
abajo las crea todas de golpe):

```json
{ "LSC_PREU": "Preu", "LSC_TARONJA": "Taronja" }
```

> **Recomendación:** la lista va alineada con los dos guiones de la demo («Pa de pagès» y
> «Com arribar al mercat»), para que el jurado entienda lo que se firma. Revísala con personas
> signantes antes de grabar (`data/validacio_vocabulari.md`, todavía pendiente de crear).

Crea el fichero y las carpetas de una vez:

```bash
cd backend/app/sign_language
mkdir -p data/raw
python - <<'PY'
import json, pathlib
vocabulari = json.loads(pathlib.Path("data/vocabulari.json").read_text(encoding="utf-8"))
for identificador in vocabulari:
    (pathlib.Path("data/raw") / identificador).mkdir(parents=True, exist_ok=True)
print(f"{len(vocabulari)} carpetes a data/raw/")
PY
```

Comprueba que el vocabulario es válido (si hay un error, lo dice en catalán):

```bash
docker compose exec backend python -c \
  "from app.sign_language.processament import carrega_vocabulari as c; print(len(c()), 'signes')"
```

---

## 2. Paso 2 · Grabar los vídeos

**No son reglas de estética: son las que el motor necesita para reconocer.**

| Regla | Valor | Por qué |
|---|---|---|
| Formato | MP4 (H.264) | Lo que lee OpenCV sin sorpresas |
| Duración del clip | 2–5 s | El segmentador corta por pausas de manos |
| Tomas por signo | 10–15 | Es un álbum DTW: más ejemplos = más robusto |
| Personas por signo | **2 mínimo** (recomendado 3) | Para evaluar con alguien nuevo y calibrar el «no ho sé» |
| Nombre del fichero | `P01_01.mp4`, `P01_02.mp4`, `P02_01.mp4`… | La persona (`P01`) es lo que permite la evaluación cruzada |
| Persona en la imagen | **una sola** | Con dos, el motor avisa y elige la de hombros más anchos |
| Encuadre | cabeza y cintura dentro | Los hombros normalizan las coordenadas |
| Ancho de hombros | 10–28 % del ancho de la imagen | Referencia medida: las buenas tomas están en 0,15–0,27 |
| Manos | visibles al menos el 60 % de la toma | Por debajo, la toma se descarta |
| Luz | media > 60/255 | Fondo oscuro o contraluz rompen la detección |
| **Entre signo y signo** | **bajar las manos ≥ 0,4 s** | 👈 **lo más importante**: así el segmentador sabe dónde acaba cada signo |

Cómo grabar:

- **Recomendado para la demo:** cámara o móvil en horizontal, trípode, a la altura del pecho,
  persona centrada, fondo liso. Una toma = un signo, con las manos quietas y abajo al empezar
  y al acabar. Los `.mp4` van a `data/raw/<ID>/` y después se procesan (paso 3).

### Si prefieres grabar con la herramienta de escritorio (`eines/estudi.py`)

Graba con la cámara, comprueba el encuadre en vivo y **deja los puntos ya extraídos**, así que
te salta el paso 3. **No corre en Docker** (abre una ventana):

```bash
cd backend/app/sign_language/lsc_reconeixement
python eines/estudi.py --persona eli --repeticions 15
```

Tres cosas importantes:

1. **Las glosses tienen que llevar el prefijo `LSC_`.** `signes_prova.txt` ya trae los ocho
   signos de la demo con el prefijo (`LSC_PA`, `LSC_FARINA`…). Si ya habías abierto la
   herramienta antes y tienes un `dades/signes.json` viejo con `SI`, `NO`, `AIGUA`…, bórralo
   (o cambia esas glosses) antes de empezar.
2. Se guarda en `lsc_reconeixement/dades/punts/<LSC_ID>/<persona>_<n>.npz` (y los vídeos en
   `dades/videos/`). Nada de eso va a git.
3. Para entrenar desde ahí, dile dónde están los puntos:
   ```bash
   docker compose exec backend python -m app.sign_language.entrenament \
     --dades app/sign_language/lsc_reconeixement/dades/punts
   ```

### Camí ràpid: grabar en tandas (recomanat si hi ha pressa)

Grabar presa a presa té ~4,5 s de sobrecoste cada una (compte enrere + resultat). Amb 300
tomas són casi mitja hora només d'esperes. Alternativa: **un vídeo per signe i persona**.

1. Graba **un sol vídeo** de 30–60 s amb el signe repetit 10 vegades, **baixant les mans
   entre repetició i repetició** (1 s n'hi ha prou).
2. Parteix-lo en preses:

```bash
cd backend/app/sign_language/lsc_reconeixement
.venv/bin/python eines/talla_en_tomes.py /ruta/al/video.mov LSC_MERCAT p01
```

Et diu quantes preses ha desat (`dades/punts/<GLOSA>/<persona>_NN.npz` + el seu vídeo) i
quantes ha descartat i per què (massa curta, no es veuen bé les mans…).

Temps real: **~1 minut per signe i persona** (un vídeo de 40 s). Els 9 signes del nucli que
falten, amb dues persones, són ~15–20 min en total.

### Montar una demo con las tomas que ya hay (sin grabar nada)

Une varias tomas en un solo vídeo con pausas y ya tienes «alguien signando una frase»:

```bash
cd backend/app/sign_language/lsc_reconeixement
.venv/bin/python eines/uneix_preses.py dades/demo.mp4 \
  dades/videos/LSC_HOLA/p02_00.mp4 dades/videos/LSC_MERCAT/p02_00.mp4 \
  dades/videos/LSC_TROBAR/p02_00.mp4 dades/videos/LSC_CASA/p02_00.mp4 \
  dades/videos/LSC_ADEU/p02_00.mp4
```

El resultado se sube a la app (Signa) o se pasa por `eines/reconeixer.py`. Sirve para
ensayar el flujo y para demos cortas; **ojo**: si las tomas están en el álbum, el modelo
las acierta siempre. Para un número honesto, entrena sin esa persona (copia `dades/punts`
sin sus `.npz` y pasa esa carpeta a `entrenament --dades`).


```text
backend/app/sign_language/data/raw/
├── LSC_PA/P01_01.mp4, P01_02.mp4 … P02_01.mp4 …
├── LSC_FORN/P01_01.mp4 …
└── LSC_MERCAT/…
```

---

## 3. Paso 3 · Procesar los vídeos (extraer los puntos)

```bash
make up     # si no está levantado
docker compose exec backend python -m app.sign_language.processament
```

Qué hace: pasa cada vídeo por MediaPipe (manos + cuerpo) y guarda **150 coordenadas por
fotograma** normalizadas respecto a los hombros, en `data/processed/<ID>/<PERSONA>_<NN>.npz`,
más un resumen en `data/processed/informe.json`.

| Mira en `informe.json` | Significado |
|---|---|
| `estat: "llest"` | Hay tomas procesadas |
| `gravacions_processades` | Total de tomas válidas |
| `errors[]` | Tomas descartadas y por qué |
| `estat: "sense_videos_valids"` | Ninguna toma sirvió (ver `errors`) |

Errores típicos y qué hacer:

| Mensaje | Causa | Solución |
|---|---|---|
| «No hi ha vídeos a data/raw/…» | Carpetas vacías | Copiar los `.mp4` a `data/raw/<ID>/` |
| «MediaPipe no ha detectat cap mà en el vídeo.» | Manos fuera del marco, poca luz o clip sin manos | Regrabar con las condiciones de la tabla |
| «No es pot llegir el vídeo: …» | Códec no soportado o fichero corrupto | Reexportar a MP4 H.264 |
| «Hi ha carpetes que no consten al vocabulari: …» | Carpeta en `raw/` sin entrada en `vocabulari.json` | Renombrar la carpeta o añadir la entrada |

Tiempo: ~**26 ms por fotograma** (un clip de 4 s a 30 fps ≈ 3 s; 400 tomas ≈ 20 min).

---

## 4. Paso 4 · Entrenar el modelo

```bash
docker compose exec backend python -m app.sign_language.entrenament
```

- Entrena con **lo que haya grabado** y lo reporta: sirve para probar el flujo con medio
  vocabulario o con una sola persona.
- Si grabaste con la herramienta de escritorio, los puntos están en otro sitio: pásale
  `--dades app/sign_language/lsc_reconeixement/dades/punts` (ver §2) y no hace falta el paso 3.
- Versión exigente (la de antes: exige los 20 signos y 2 personas por signo):
  ```bash
  docker compose exec backend python -m app.sign_language.entrenament --estricte
  ```
- Opciones: `--dades`, `--models` y `--vocabulari` para apuntar a otras carpetas.

Genera en `backend/app/sign_language/models/`:

| Fichero | Qué es |
|---|---|
| `model_lsc.npz` | El álbum DTW (~30 MB; cada toma se amplía con variaciones geométricas) |
| `vocabulari.json` | **Solo los signos entrenados**; el resto no se pueden reconocer |
| `avaluacio.json` | Informe: `estat`, `precisio_top1`, `precisio_top3`, `confusions`, `sense_gravacions`, `amb_una_sola_persona` |

Cómo leer el informe:

- `estat: "dades_insuficients"` → grabaste con **una sola persona**: el modelo sirve, pero no
  hay número de precisión honesto. Es lo esperado si vas con prisa.
- `estat: "avaluat"` + `precisio_top1` → **este es el número del pitch** («acierta el X % con
  una persona que el sistema no ha visto nunca»).
- `sense_gravacions` → signos sin ninguna toma (no estarán en el modelo).
- `confusions` → pares de signos que se confunden: cámbialos de la lista o regrábalos.

El modelo **no se versiona** (`.gitignore`). Para pasarlo a otro portátil: `git add -f` si os
lo pedís, o copiar el `.npz` y el `vocabulari.json` a mano.

---

## 5. Paso 5 · Probar el flujo completo (API y pantalla)

Con el modelo ya entrenado (`models/model_lsc.npz` + `models/vocabulari.json`), todo esto
tiene que funcionar sin tocar nada más:

```bash
# 1. Crear el proyecto en modo signa → 201
PID=$(curl -s -X POST localhost:8000/api/projectes \
  -H 'Content-Type: application/json' \
  -d '{"mode":"signa","titol":"Prova signa"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')

# 2. Subir el vídeo → 202 {"estat":"encuat"}
curl -s -X POST localhost:8000/api/projectes/$PID/fitxer -F "fitxer=@el_meu_video.mp4"

# 3. Esperar a que acabe (processant → llest)
curl -s localhost:8000/api/projectes/$PID/estat

# 4. Segmentos con sus signos
curl -s localhost:8000/api/projectes/$PID/segments

# 5. Elegir la glosa de un signo dudoso (id de la lista anterior)
curl -s -X PATCH localhost:8000/api/projectes/$PID/signes/1 \
  -H 'Content-Type: application/json' -d '{"triat":"LSC_PA"}'

# 6. Editar el texto de un segmento
curl -s -X PATCH localhost:8000/api/projectes/$PID/segments/1 \
  -H 'Content-Type: application/json' -d '{"text":"Farina de pagès"}'
```

Qué significa cada respuesta:

| Paso | Respuesta | Significado |
|---|---|---|
| 2 | `{"estat":"encuat"}` | Guardado en `data/pujades/<PID>/` y en la cola Redis |
| 3 | `{"estat":"processant", ...}` | El worker está pasando MediaPipe |
| 3 | `{"estat":"llest"}` | Segmentos guardados en la tabla `segments` |
| 3 | `{"estat":"error","missatge":"…"}` | El mensaje es el motivo, en catalán |
| 4 | `[{id, inici, fi, text, dubte, signes:[…]}]` | Cada signo con `glosa`, `confianca`, `alternatives`, `triat` |
| 5 | `{…, "triat":"LSC_PA", "revisar":false}` | Además actualiza el `text` del segmento con el catalán del vocabulario |

En la interfaz: **http://localhost:5173 → Signa → subir vídeo o grabar → editor**. Al elegir una
alternativa, la corrección se guarda en el proyecto (no es solo visual) y es la que saldrá en
subtítulos y en la Página Oberta.

Errores que puede devolver y qué hacer:

| Mensaje | Causa | Solución |
|---|---|---|
| «El model de LSC encara no està entrenat…» | Falta `models/model_lsc.npz` | Paso 4 |
| «No s'ha detectat cap mà al vídeo…» | Luz o encuadre | Regrabar (tabla del paso 2) |
| «El mode «escriu» encara no es pot processar.» | Ese modo no está implementado | Es lo previsto (F03, prioridad 2) |
| 503 «No existeix el vocabulari…» | Falta `data/vocabulari.json` | Paso 1 |

---

## 6. Compartir los datos (para que otra persona entrene lo mismo)

| Qué | ¿A git? | Peso |
|---|---|---|
| `data/vocabulari.json` | **Sí** | 1 KB |
| `data/processed/<ID>/*.npz` | **Sí** (es lo que lee el entrenamiento) | ~25 KB por toma · ~10 MB por 400 tomas |
| `data/raw/**/*.mp4` | **No** (ignorado) | cientos de MB |
| `models/*.npz` | **No** (ignorado) | ~30 MB, derivable del anterior |

```bash
git add backend/app/sign_language/data/vocabulari.json \
        backend/app/sign_language/data/processed
git commit -m "Afegeix el vocabulari i les gravacions processades de LSC"
```

Así Eli graba y procesa en su portátil y Jon entrena en el suyo **sin pasar un solo vídeo**.

---

## 7. Dónde está cada cosa (para el agente)

```text
backend/app/
├── procesos/signa.py          adaptador motor LSC → segmentos  ← el único sitio que hay que tocar si cambia el contrato
├── rutes/projectes.py         POST /projectes, /fitxer, GET /estat, GET/PATCH /segments, PATCH /signes
├── treballador.py             tria el processador pel mode (parla/signa/escriu); escribe en segments/signes
├── dades.py                   tablas segments/signes + helpers + borrado de pujadas a los 30 días
├── sign_language/
│   ├── rutes.py               /api/signa/vocabulari · /estat · /prediccions (uso interno)
│   ├── processament.py        vídeos → puntos (.npz)          ← paso 3
│   ├── entrenament.py         puntos → modelo (.npz)          ← paso 4
│   ├── prediccio.py           modelo + vídeo → segmentos      ← lo usa procesos/signa.py
│   ├── configuracio.py        rutas y parámetros
│   ├── data/                  vocabulari.json + raw/ + processed/   ← pasos 1 y 2
│   ├── models/                model_lsc.npz + vocabulari.json       ← paso 4
│   └── lsc_reconeixement/lsc/ el motor (MediaPipe + DTW). No hace falta modificarlo
frontend/src/
├── pantalles/Signa.jsx        flujo de la pantalla
└── components/SignaEditor/    editor de signos (chips + «Quin signe és?»)
backend/app/tests/             tests del flujo del producto (no del motor)
```

---

## 8. Tests

```bash
docker compose exec backend python -m pytest -q                 # todo: 137 passed, 3 failed
docker compose exec backend python -m pytest app/tests -q       # flujo del producto (18)
docker compose exec backend python -m pytest app/sign_language -q
```

| Fichero | Qué comprueba |
|---|---|
| `app/tests/test_flux_signa.py` | Adaptador del motor, vídeo sin manos, y la API: `GET /segments`, `PATCH` de segmento y de signo, 404 entre proyectos |
| `app/tests/test_entrenament.py` | Entrenar con medio vocabulario / una persona y `--estricte` |
| `app/tests/test_pujades.py` | Que los originales de más de 30 días se borran (privacidad) |
| `app/sign_language/tests/test_pipeline.py` | Integración del módulo LSC (14 tests) |
| `app/sign_language/lsc_reconeixement/tests/` | El motor con datos sintéticos |

**Los 3 tests que fallan** (`test_vocabulari_te_vint_identificadors_i_carpetes_coincidents`,
`test_api_estat_retorna_el_vocabulari_i_cap_model`, `test_api_consulta_vocabulari_catala`) **no
son un bug**: fallan mientras no exista `data/vocabulari.json`. Cuando lo crees (paso 1),
pasan a verde solos.

---

## 9. Límites conocidos (para que la demo no dé sorpresas)

| Límite | Detalle | Qué hacer |
|---|---|---|
| Velocidad | MediaPipe ≈ **26 ms por fotograma** → un vídeo de 2 min tarda ~90 s | Usar clips cortos; la pantalla espera hasta 3 min |
| Pausa entre signos | El segmentador necesita ≥ 0,4 s con las manos abajo | Grabarlo así y avisar a quien grabe |
| Vocabulario cerrado | Solo reconoce los signos del modelo | Añadir signos = grabar + procesar + entrenar |
| «No ho sé» con una persona | El umbral se calcula con distancias de la misma persona → menos fiable | Con 2+ personas mejora |
| Espejo / mano dominante | MediaPipe decide izquierda/derecha asumiendo imagen en espejo | **Validar con 2-3 vídeos reales** antes de la demo |
| Cuerpo fuera de cuadro | Si no ve hombros, descarta el fotograma aunque vea manos | Persona centrada, de pecho para arriba |
| Privacidad | Todo corre en local; el vídeo subido se guarda en `data/pujades/<id>/` y **se borra a los 30 días** | — |

Cosas que quedan pendientes y que **no son de este flujo** (decididas con Isra):
la frase con LLM (`lsc/frase.py`, hoy sin usar y llamando a la API de Aina fuera de
`clients/aina.py`), mostrar el vocabulario/estado en la pantalla, y el aviso de voz de Aina en
el consentimiento cuando se conecte Parla.

---

## 10. Checklist para terminar F02

- [ ] `data/vocabulari.json` con 20 signos (y `LSC_ADEU`, `LSC_BONA_NIT`, `LSC_NOM` como están)
- [ ] Una carpeta `data/raw/<ID>/` por signo
- [ ] 10–15 tomas por signo, con pausa de manos entre signos (idealmente 2 personas)
- [ ] `docker compose exec backend python -m app.sign_language.processament` → revisar `informe.json`
- [ ] `docker compose exec backend python -m app.sign_language.entrenament` → revisar `avaluacio.json`
- [ ] `git add data/vocabulari.json data/processed` y commit
- [ ] `pytest -q` → los 3 rojos se ponen verdes
- [ ] Probar con un vídeo grabado con el móvil (no solo con las tomas de entrenamiento)
- [ ] Grabar el vídeo de demo con el vocabulario ya entrenado

---

## 11. Glosario rápido

| Término | Significado |
|---|---|
| **glosa** | La «palabra» del signo (`LSC_PA`). El texto catalán (`Pa`) se resuelve con el vocabulario |
| **toma / presa** | Un vídeo de un solo signo (`P01_03.mp4` → `P01_03.npz`) |
| **punts** | Las 150 coordenadas por fotograma que salen de MediaPipe (2 manos × 21 × 3 + 8 puntos del cuerpo × 3), normalizadas con los hombros |
| **àlbum** | Todas las tomas de todos los signos; el «modelo» es ese álbum + el umbral |
| **llindar** | Distancia a partir de la cual el sistema dice «no ho sé» en vez de inventarse un signo |
| **segment** | Un trozo de vídeo con su texto (tabla `segments`) |
| **signe** | Un signo reconocido dentro de un segmento, con sus alternativas (tabla `signes`) |
| **DTW** | Comparación de dos gestos que no duran lo mismo (alinea el tiempo) |
