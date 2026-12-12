/* Punt ÚNIC de contacte amb el backend (GET/POST) segons el contracte de l'AGENTS.md.
   Si una ruta o un camp canvia, es canvia aquí i prou. Els errors del backend
   arriben com a {"error": "..."} en català i es llancen com a Error perquè la UI
   els mostri tal qual. */

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

/* Fa una petició i normalitza errors/JSON. `esFormData` evita fixar Content-Type. */
async function envia(ruta, { metode = 'GET', cos, esFormData = false } = {}) {
  const opcions = { method: metode, headers: {} }

  if (cos !== undefined) {
    if (esFormData) {
      opcions.body = cos
    } else {
      opcions.headers['Content-Type'] = 'application/json'
      opcions.body = JSON.stringify(cos)
    }
  }

  const resposta = await fetch(`${BASE}${ruta}`, opcions)

  if (!resposta.ok) {
    // El backend respon {"error": "..."} en català; si no hi és, missatge genèric.
    let missatge = `No s'ha pogut completar la petició (error ${resposta.status}).`
    try {
      const dades = await resposta.json()
      if (dades && dades.error) missatge = dades.error
    } catch {
      // Sense cos JSON: es manté el missatge genèric.
    }
    throw new Error(missatge)
  }

  if (resposta.status === 204) return null
  return resposta.json()
}

/* --- Projectes --- */

/** Crea un projecte. Accepta `{ mode, titol }` o `(mode, titol)`. */
export function crearProjecte(modeOTitol, titol) {
  const dades = typeof modeOTitol === 'string' ? { mode: modeOTitol, titol } : modeOTitol
  return envia('/api/projectes', { metode: 'POST', cos: dades })
}

/** Un projecte concret. */
export function obtenirProjecte(projecteId) {
  return envia(`/api/projectes/${projecteId}`)
}

/** Tots els projectes, del més nou al més antic. */
export function llistarProjectes() {
  return envia('/api/projectes')
}

/** Puja un fitxer (vídeo) i n'encua el processament. Retorna { estat }. */
export function pujarFitxer(projecteId, fitxer) {
  const dades = new FormData()
  dades.append('fitxer', fitxer)
  return envia(`/api/projectes/${projecteId}/fitxer`, {
    metode: 'POST',
    cos: dades,
    esFormData: true,
  })
}

/** Mode Escriu: envia el text per processar. Retorna { estat }. */
export function pujarText(projecteId, text) {
  return envia(`/api/projectes/${projecteId}/fitxer`, {
    metode: 'POST',
    cos: { text },
  })
}

/** Estat del processament: { estat, pas, total_passos, missatge }. */
export function obtenirEstat(projecteId) {
  return envia(`/api/projectes/${projecteId}/estat`)
}

/** Segments del projecte (cada un pot portar `signes` en mode signa). */
export function obtenirSegments(projecteId) {
  return envia(`/api/projectes/${projecteId}/segments`)
}

/** Actualitza un segment (qualsevol de text, inici, fi). */
export function actualitzarSegment(projecteId, segmentId, canvis) {
  return envia(`/api/projectes/${projecteId}/segments/${segmentId}`, {
    metode: 'PATCH',
    cos: canvis,
  })
}

/** Tria una glosa per a un signe dubtós. */
export function actualitzarSigne(projecteId, signeId, triat) {
  return envia(`/api/projectes/${projecteId}/signes/${signeId}`, {
    metode: 'PATCH',
    cos: { triat },
  })
}

/** Desa el glossari del projecte (termes que s'han de dir sempre igual). */
export function desarGlossari(projecteId, glossari) {
  return envia(`/api/projectes/${projecteId}/glossari`, {
    metode: 'PUT',
    cos: { glossari },
  })
}

/* --- Llenguatge clar (Escriu) --- */

/** Torna el text en frases curtes: { frases: [...] }. */
export function clarificarText(text) {
  return envia('/api/clar', { metode: 'POST', cos: { text } })
}

/* --- Pronúncia (Escriu) --- */

/** Com ha de llegir la veu cada frase: { frases: [...] }. */
export function pronunciarFrases(frases) {
  return envia('/api/pronuncia', { metode: 'POST', cos: { frases } })
}

/* --- Importació de documents (Escriu) --- */

/** Converteix un .txt, .docx o .odt en text: { text }. */
export function importarDocument(fitxer) {
  const dades = new FormData()
  dades.append('fitxer', fitxer)
  return envia('/api/importar', { metode: 'POST', cos: dades, esFormData: true })
}

/* --- Veus --- */

/** Llista de veus disponibles: [{ id, nom, variant, mostra_url }]. */
export function obtenirVeus() {
  return envia('/api/veus')
}

/* --- Publicació --- */

/** Publica el projecte. Accepta `{ sortides, variant, veu }` o els tres arguments. */
export function publicarProjecte(projecteId, sortidesOVeus, variantArg, veuArg) {
  const dades = Array.isArray(sortidesOVeus)
    ? { sortides: sortidesOVeus, variant: variantArg || null, veu: veuArg || null }
    : sortidesOVeus
  return envia(`/api/projectes/${projecteId}/publica`, {
    metode: 'POST',
    cos: {
      sortides: dades?.sortides || [],
      variant: dades?.variant || null,
      veu: dades?.veu || null,
    },
  })
}

/* --- Informe d'accessibilitat --- */

/** Indicadors de l'informe: [{ indicador, abans, despres, arreglable, arreglat }]. */
export function obtenirInforme(projecteId) {
  return envia(`/api/projectes/${projecteId}/informe`)
}

/** Aplica l'arranjament automàtic d'un indicador. La variant i la veu hi van
 *  perquè «Arregla-ho» generi l'àudio en la variant que s'ha triat. */
export function arreglarIndicador(projecteId, indicador, variant, veu) {
  const parametres = new URLSearchParams()
  if (variant) parametres.set('variant', variant)
  if (veu) parametres.set('veu', veu)
  const consulta = parametres.toString()
  return envia(
    `/api/projectes/${projecteId}/informe/${indicador}/arregla${consulta ? `?${consulta}` : ''}`,
    { metode: 'POST' },
  )
}

/* --- Pàgina Oberta --- */

/** URL pública del projecte: el backend la genera com a HTML estàtic a /p/{id}. */
export function urlPaginaOberta(projecteId) {
  return `${BASE}/p/${projecteId}`
}

/* --- Vídeo del projecte --- */

/** URL del vídeo original, per reproduir-lo a l'editor mentre es revisa. */
export function urlVideoProjecte(projecteId) {
  return `${BASE}/api/projectes/${projecteId}/video`
}

/** URL de l'àudio original (el mateix fitxer que el vídeo). */
export function obtenirUrlAudio(projecteId) {
  return `${BASE}/api/projectes/${projecteId}/audio`
}

/** URL per descarregar els subtítols en el format indicat. */
export function obtenirUrlExportacio(projecteId, format = 'srt') {
  return `${BASE}/api/projectes/${projecteId}/exportar/${format}`
}

export function obtenirUrlSubtitols(projecteId, format = 'srt') {
  return obtenirUrlExportacio(projecteId, format)
}

/* --- Noms que fan servir les pantalles de l'editor (es mantenen per compatibilitat) --- */

export const pujaFitxer = pujarFitxer
export const editarSegment = actualitzarSegment
export const editarSigne = actualitzarSigne
export const arreglaIndicador = arreglarIndicador
