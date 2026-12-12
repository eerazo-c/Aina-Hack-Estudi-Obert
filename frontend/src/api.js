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

/** Crea un projecte. `mode`: 'parla' | 'signa' | 'escriu'. */
export function crearProjecte({ mode, titol }) {
  return envia('/api/projectes', { metode: 'POST', cos: { mode, titol } })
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

/* --- Veus --- */

/** Llista de veus disponibles: [{ id, nom, variant, mostra_url }]. */
export function obtenirVeus() {
  return envia('/api/veus')
}

/* --- Publicació --- */

/** Publica el projecte amb un subconjunt de sortides i variant/veu. */
export function publicarProjecte(projecteId, { sortides, variant, veu }) {
  return envia(`/api/projectes/${projecteId}/publica`, {
    metode: 'POST',
    cos: { sortides, variant, veu },
  })
}

/* --- Informe d'accessibilitat --- */

/** Indicadors de l'informe: [{ indicador, abans, despres, arreglable, arreglat }]. */
export function obtenirInforme(projecteId) {
  return envia(`/api/projectes/${projecteId}/informe`)
}

/** Aplica l'arranjament automàtic d'un indicador. */
export function arreglarIndicador(projecteId, indicador) {
  return envia(`/api/projectes/${projecteId}/informe/${indicador}/arregla`, {
    metode: 'POST',
  })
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
