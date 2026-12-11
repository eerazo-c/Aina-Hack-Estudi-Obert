/* Capçalera de la pantalla de publicar amb símbol Parla. */

import './PublicarCap.css'

/* Símbol del mode Parla */
function SimbolParla() {
  return (
    <svg
      className="publicar-cap__simbol"
      viewBox="0 0 48 48"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
      focusable="false"
    >
      {/* Fons corall */}
      <rect width="48" height="48" rx="8" fill="var(--color-parla)" />
      {/* Cantó obert */}
      <circle cx="48" cy="48" r="30" fill="var(--color-fons)" />
    </svg>
  )
}

/**
 * Capçalera de la pantalla de publicar.
 * @param {Object} props
 * @param {string} [props.titol='Com vols arribar?'] — Títol principal
 * @param {string} [props.desc='Ja hem marcat el que funciona per a més gent. Pots canviar-ho.'] — Descripció
 */
function PublicarCap({ titol = 'Com vols arribar?', desc = 'Ja hem marcat el que funciona per a més gent. Pots canviar-ho.' }) {
  return (
    <div className="publicar-cap">
      <SimbolParla />
      <h1 className="publicar-cap__titol">{titol}</h1>
      <p className="publicar-cap__desc">{desc}</p>
    </div>
  )
}

export default PublicarCap