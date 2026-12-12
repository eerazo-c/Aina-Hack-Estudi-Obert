/* Preferències de veu i lectura desades al navegador (sense compte).
   El perfil les desa i Publicar les fa servir com a punt de partida. */

import { useEffect, useState } from 'react'

const CLAU = 'estudi-obert-preferencies'

export const PREFERENCIES_INICIALS = {
  variant: 'central',
  veu: '0',
  so: 'amb-so',
  entrada: 'parla',
  mida: 'normal',
  contrast: 'normal',
  color: 'per-defecte',
  moviment: 'animacio',
  lletra: 'atkinson',
}

/** Llegeix les preferències desades o torna els valors per defecte. */
export function llegeixPreferencies() {
  try {
    const desades = JSON.parse(localStorage.getItem(CLAU) || '{}')
    return { ...PREFERENCIES_INICIALS, ...desades }
  } catch {
    // Dades malmeses o navegador sense emmagatzematge: valors per defecte.
    return { ...PREFERENCIES_INICIALS }
  }
}

/**
 * Preferències del perfil, desades a localStorage.
 * @returns {Object} preferències actuals i funció per canviar-ne una clau
 */
export function usePreferencies() {
  const [preferencies, setPreferencies] = useState(llegeixPreferencies)

  useEffect(() => {
    try {
      localStorage.setItem(CLAU, JSON.stringify(preferencies))
    } catch {
      // Sense espai o en mode privat: la sessió continua amb els valors en memòria.
    }
  }, [preferencies])

  const canviaPreferencia = (clau) => (valor) =>
    setPreferencies((anterior) => ({ ...anterior, [clau]: valor }))

  return { preferencies, canviaPreferencia }
}
