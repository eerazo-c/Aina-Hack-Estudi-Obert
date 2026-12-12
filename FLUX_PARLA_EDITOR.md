# Flux Parla, editor i exportació

## Estat de la implementació

El recorregut Parla ara puja un vídeo, un àudio o una gravació de càmera al backend, espera la transcripció real amb Whisper-ca, carrega els segments a l’editor, desa les edicions i permet baixar-ne els subtítols SRT i VTT. La pantalla de processament consulta l’estat del projecte cada segon; no avança amb un temporitzador de demostració.

L’exportació actual és de fitxers `.srt` i `.vtt`. Encara no es genera un MP4 amb els subtítols incrustats, ni s’exporten veu o lectura fàcil des d’aquest recorregut. La gravació des de càmera es puja en acabar: no hi ha subtítols en directe.

Les marques de l’editor només mostren el camp `dubte` que retorna el processament. El transcriptor actual deixa aquest camp a `null`, així que encara no classifica automàticament paraules de confiança baixa, noms propis o termes tècnics.

## Recorregut

1. A Inici, tria **Parla**. En seleccionar o deixar anar un fitxer, la pantalla crea el projecte (`POST /api/projectes`) si encara no en té un.
2. Es puja el fitxer com a `multipart/form-data` a `POST /api/projectes/{id}/fitxer`.
3. La pantalla consulta `GET /api/projectes/{id}/estat` cada segon. Quan l’estat és `llest`, carrega `GET /api/projectes/{id}/segments`.
4. L’editor permet triar un segment per la seva marca de temps, editar-ne el text, desfer amb `Ctrl+Z`, navegar amb `N` i `P`, desar i continuar.
5. El desat envia `PATCH /api/projectes/{id}/segments/{segment_id}` per cada segment editat.
6. A la pantalla d’exportació, **Prepara la descàrrega** obre el resultat. **Baixa el SRT** i **Baixa el VTT** descarreguen `GET /api/projectes/{id}/exportar/srt` i `/vtt`, generats pel backend a partir dels segments desats.

## On és cada part

| Part | Fitxers |
|---|---|
| Navegació entre inici, Parla, exportació i resultat | `frontend/src/App.jsx`, `frontend/src/pantalles/Inici.jsx` |
| Selecció i arrossegament del fitxer | `frontend/src/components/ParlaPujada/ParlaPujada.jsx`, `frontend/src/components/ParlaPujada/ParlaPujada.css` |
| Gravació de càmera i micròfon | `frontend/src/components/ParlaGravacio/ParlaGravacio.jsx` |
| Enviament, consulta d’estat i càrrega de segments | `frontend/src/pantalles/Parla.jsx`, `frontend/src/components/ParlaProcessant/ParlaProcessant.jsx` |
| Edició, marques, dreceres i desat | `frontend/src/components/ParlaEditor/ParlaEditor.jsx`, `frontend/src/components/ParlaEditor/ParlaEditor.css` |
| Crides HTTP, àudio original i URL de descàrrega | `frontend/src/api.js` |
| Pantalles d’exportació SRT/VTT i resultat | `frontend/src/pantalles/Publicar.jsx`, `frontend/src/pantalles/Resultat.jsx` |
| Creació, pujada, estat, segments, àudio i export SRT/VTT | `backend/app/rutes/projectes.py` |
| Cua de processament i transcripció Whisper-ca | `backend/app/treballador.py`, `backend/app/processos/transcripcio.py`, `backend/app/clients/aina.py` |
| Generació del fitxer SRT | `backend/app/sortides/subtitols.py` |

`frontend/src/pantalles/Editor.jsx` és una pantalla anterior sense ús a `App.jsx`. L’editor que s’obre en el recorregut actiu és `frontend/src/components/ParlaEditor/ParlaEditor.jsx`.

## Com provar-ho

Des de l’arrel del repositori:

```bash
make build
make up
```

Obre `http://localhost:5173`, entra a Parla i puja un fitxer compatible o grava’n un. El backend, Redis i el treballador han d’estar actius perquè la transcripció asíncrona funcioni. Quan s’obri l’editor, modifica un subtítol, desa’l i continua fins al resultat per baixar el SRT o el VTT.

Cal configurar `AINA_API_KEY` a `.env` perquè el treballador pugui transcriure l’àudio amb el servei Aina.

També es pot executar el frontend amb `cd frontend && npm run dev`, però cal tenir el backend i Redis actius i configurar `VITE_API_URL` perquè apunti a l’API.
