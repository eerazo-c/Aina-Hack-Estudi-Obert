const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function peticio(url, opcions) {
  const resposta = await fetch(url, opcions)
  const dades = resposta.headers.get('content-type')?.includes('application/json')
    ? await resposta.json()
    : null
  if (!resposta.ok) throw new Error(dades?.error || 'No s’ha pogut completar la petició.')
  return dades
}

export const crearProjecte = (titol, glossari) => peticio(`${API_URL}/api/projectes`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ titol, nom: titol, mode: 'parla', glossari }),
})

export async function pujarFitxer(id, fitxer) {
  const formulari = new FormData()
  formulari.append('fitxer', fitxer)
  return peticio(`${API_URL}/api/projectes/${id}/fitxer`, { method: 'POST', body: formulari })
}

export const obtenirEstat = (id) => peticio(`${API_URL}/api/projectes/${id}/estat`)
export const obtenirSegments = (id) => peticio(`${API_URL}/api/projectes/${id}/segments`)
export const actualitzarGlossari = (id, glossari) => peticio(`${API_URL}/api/projectes/${id}/glossari`, {
  method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ glossari }),
})
export const urlAudio = (id) => `${API_URL}/api/projectes/${id}/audio`
export const urlSubtitols = (id, format) => `${API_URL}/api/projectes/${id}/exportar/${format}`
