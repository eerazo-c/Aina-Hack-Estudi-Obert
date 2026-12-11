# Módulo de reconocimiento LSC de PONT

El módulo reconoce **signos aislados** en vídeos, devuelve segmentos con una glosa, confianza y marca de revisión, y permite revisar el recuento de grabaciones. No traduce la gramática de la LSC a frases de catalán y no está entrenado: todavía no hay grabaciones reales.

## Estructura

```text
backend/app/sign_language/
├── README.md                         Arquitectura y comandos de uso
├── configuracio.py                   Rutas de datos y parámetros de PONT
├── processament.py                   Lee el vocabulario, recorre categorías y extrae puntos
├── entrenament.py                    Construye el álbum DTW y evalúa por persona
├── prediccio.py                      Carga el álbum y adapta resultados al formato PONT
├── rutes.py                          Endpoints FastAPI /api/signa
├── data/
│   ├── vocabulari.json               20 identificadores y sus textos catalanes
│   ├── validacio_vocabulari.md       Fuentes y equivalencias LSC pendientes de revisión
│   ├── raw/                           Vídeos originales por categoría
│   │   ├── README.md                 Guía de grabación en castellano
│   │   └── <IDENTIFICADOR>/.gitkeep  Una carpeta vacía por categoría
│   └── processed/.gitkeep            Landmarks procesados, no vídeos
├── models/.gitkeep                   Álbum DTW, vocabulario del modelo y evaluación
├── tests/test_pipeline.py            Pruebas de integración específicas de PONT
└── lsc_reconeixement/
    ├── lsc/                          Extracción, segmentación, características y DTW
    ├── eines/                        Herramientas de terminal y estudio de grabación
    ├── tests/                        Suite de pruebas del motor, con entradas sintéticas
    ├── models/.gitkeep               Archivos .task usados por MediaPipe Tasks
    └── signes_prova.txt              Lista antigua de demostración; no es el vocabulario PONT
```

`lsc_reconeixement/` es la única ubicación del motor integrado. La antigua carpeta `lsc-reconeixement/` contenía solo entornos locales Python 3.14, incompatibles con el backend, y ninguna importación activa; se retiró tras verificar sus referencias. El identificador `LSC_` es obligatorio en las categorías para distinguirlas de vocabularios de otras lenguas de signos.

### Archivos del motor DTW

| Archivo | Función |
|---|---|
| `lsc/config.py` | Parámetros de MediaPipe, captura, segmentación, clasificación y evaluación. |
| `lsc/punts.py` | Lee el vídeo con OpenCV; MediaPipe Hands y Pose generan 150 coordenadas por fotograma. |
| `lsc/segmentacio.py` | Delimita los signos por movimiento, posición y pausas. |
| `lsc/caracteristiques.py` | Calcula forma de manos, ubicación respecto al cuerpo y movimiento. |
| `lsc/classificador.py` | Prepara secuencias, compara con DTW, devuelve candidatos y rechaza entradas lejanas. |
| `lsc/album.py` | Mantiene los ejemplos disponibles en memoria y crea clasificadores. |
| `lsc/variacions.py` | Aumenta ejemplos con pequeñas variaciones geométricas y temporales; no crea grabaciones. |
| `lsc/avaluacio.py` | Mide top-1/top-3 dejando fuera a cada persona. |
| `lsc/ajust.py` | Busca pesos de forma, ubicación y movimiento mediante esa evaluación. |
| `lsc/emmagatzematge.py` | Lee y guarda álbumes, personas y metadatos de tomas. |
| `lsc/reconeixement.py` | Une extracción, segmentación y clasificación para un vídeo completo. |
| `lsc/referencia.py` | Elige tomas prototipo y compara una toma con ellas. |
| `lsc/referencies.py` | Lee enlaces de referencia del vocabulario oficial; la descarga de clips es opcional y no se usa en PONT. |
| `lsc/enquadrament.py` | Comprueba luz, distancia, centrado y espacio de grabación. |
| `lsc/preses.py` | Recorta y valida tomas hechas desde la herramienta de estudio. |
| `lsc/estudi.py` | Estado y lógica de la herramienta de grabación/revisión. |
| `lsc/dibuix.py`, `lsc/esquelet.py`, `lsc/miniatures.py` | Dibujos, esqueletos y previsualizaciones para esa herramienta. |
| `lsc/suavitzat.py` | Suaviza el dibujo de manos y tolera pérdidas breves de detección. |
| `lsc/frase.py` | Integración LLM opcional heredada. **La API de PONT no la invoca** (`usar_llm=False`) y no necesita API key. |
| `lsc/sincronitzacio.py` | Sincronización Git opcional para el flujo independiente del estudio; no la ejecuta el backend. |

### Herramientas y pruebas heredadas

| Archivo | Función |
|---|---|
| `eines/extreure.py` | Convierte vídeos a matrices `.npy` fuera del flujo de PONT. |
| `eines/entrenar.py` | Guarda el álbum de la herramienta independiente. |
| `eines/avaluar.py` | Imprime resultados por persona y confusiones. |
| `eines/ajustar.py` | Ajusta pesos mediante evaluación cruzada por persona. |
| `eines/reconeixer.py` | Predice sobre un vídeo desde la terminal; el modo LLM es opcional. |
| `eines/estudi.py` | Abre la herramienta local para grabar y revisar con cámara. No es una pantalla React ni se ejecuta en el contenedor. |
| `eines/sincronitza.py` | Invoca el sincronizador Git del flujo independiente. |
| `eines/descarregar_referencies.py` | Consulta referencias oficiales; puede descargar vídeo si se instala `yt-dlp`, que no es dependencia de PONT. |
| `tests/` | Pruebas unitarias del motor con datos sintéticos temporales. No son resultados de entrenamiento ni vídeos de vocabulario. |

## Vocabulario y grabaciones

El vocabulario operativo está en [data/vocabulari.json](data/vocabulari.json). Los identificadores `LSC_...` son los nombres de las carpetas y los textos son las formas escritas en catalán. La lista propuesta no equivale a traducir frases palabra por palabra a LSC. Las fuentes y los elementos pendientes están en [data/validacio_vocabulari.md](data/validacio_vocabulari.md); las realizaciones deben revisarse con personas signantes antes de grabar.

Las grabaciones se guardan en [data/raw/](data/raw/), una categoría por carpeta. La [guía de grabación](data/raw/README.md) recomienda MP4 H.264, clips de 2–5 segundos y 10–15 tomas por categoría de al menos tres personas. Los nombres recomendados son `P01_01.mp4`, `P01_02.mp4`, `P02_01.mp4`. El identificador de persona permite evaluar a personas que no aparecieron en los ejemplos de entrenamiento.

## Preprocesamiento y MediaPipe

`processament.py` obtiene las categorías desde `vocabulari.json`, comprueba que no haya carpetas sin identificar y recorre los vídeos de cada una. OpenCV lee los fotogramas. `lsc/punts.py` usa MediaPipe Tasks Hands y Pose para obtener landmarks de ambas manos y puntos del cuerpo. Las coordenadas se normalizan respecto al centro y la anchura de los hombros, así que conservan la forma, la ubicación respecto al cuerpo y el recorrido temporal. El motor conserva la detección de manos por fotograma para segmentar y medir visibilidad. No crea una sola imagen estática.

La imagen Debian de Python instala `libegl1` y prueba la inicialización de MediaPipe durante la construcción. En el primer procesamiento, el motor descarga los modelos `.task` públicos de MediaPipe a `lsc_reconeixement/models/`; el análisis de vídeo y la predicción se realizan localmente después. No se usa un endpoint de inferencia externo ni una API key. Si el primer arranque no tiene acceso a Internet, habrá que copiar esos archivos de modelo a esa carpeta antes de procesar.

Cada vídeo válido produce `data/processed/<IDENTIFICADOR>/<PERSONA>_<TOMA>.npz`, con puntos y metadatos. Los vídeos sin manos detectadas se registran como errores en `data/processed/informe.json` y no se usan para entrenar.

## Entrenamiento y evaluación

El clasificador DTW compara las grabaciones procesadas como álbum de referencia; no ajusta una red neuronal. El comando requiere ejemplos procesados de **las 20 categorías y al menos dos personas por cada categoría**; si no se cumple, no crea el modelo. Guarda el modelo en `models/model_lsc.npz` y copia el mapa de textos a `models/vocabulari.json`.

La evaluación retira una persona por turno y prueba con sus tomas. Con dos o más personas por categoría calcula top-1/top-3 sobre grabaciones reales. Las variaciones sintéticas de `variacions.py` solo amplían el álbum dentro del entrenamiento; no sustituyen ejemplos reales ni se incluyen como capturas.

## FastAPI y ejecución

Desde la raíz del repositorio:

```bash
make build
make up
```

`make up` inicia backend, frontend y Redis. MediaPipe se integra en el backend existente. Para probarlo sin `curl`, abre `http://localhost:8000/docs`: `GET /api/signa/vocabulari` lista los identificadores y sus textos catalanes; `GET /api/signa/estat` muestra grabaciones y disponibilidad del modelo; `POST /api/signa/prediccions` permite seleccionar un vídeo cuando exista un modelo entrenado con datos reales.

La respuesta incluye `estat`, `durada`, `mans_visibles` y `segments`; cada segmento tiene tiempos en segundos, `text`, `dubte` y `signes` con glosa, confianza, alternativas y marca de revisión. Un signo que supera el umbral no se fuerza a una palabra conocida.

Comandos del pipeline:

```bash
docker compose exec backend python -m app.sign_language.processament
docker compose exec backend python -m app.sign_language.entrenament
```

Pruebas:

```bash
docker compose exec backend python -m unittest discover -s app/sign_language/tests -v
docker compose exec backend python -m pytest app/sign_language/lsc_reconeixement/tests -q
```

Si la imagen se reconstruye sin caché, la inicialización durante el build confirma que MediaPipe Hands puede arrancar con las bibliotecas instaladas. Para inicializar también los dos detectores Tasks y descargar sus modelos desde dentro del contenedor:

```bash
docker compose exec backend python -c "from app.sign_language.lsc_reconeixement.lsc.punts import crear_detectors; ds=crear_detectors(); print('MediaPipe Hands y Pose listos'); [d.close() for d in ds]"
```
