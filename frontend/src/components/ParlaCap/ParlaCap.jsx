/* Capçalera del mode Parla: símbol de porta oberta + títol + descripció. */

import './ParlaCap.css'

/* Símbol del mode: porta oberta SVG (estil del Figma) */
function SimbolParla() {
  return (
    <svg
      className="parla-cap__simbol"
      viewBox="0 0 48 48"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
      focusable="false"
    >
      {/* Fons corall */}
      <rect width="48" height="48" rx="8" fill="var(--color-parla)" />
      {/* Cantó obert: arc blanc que simula una porta oberta */}
      <circle cx="48" cy="48" r="30" fill="var(--color-fons)" />
    </svg>
  )
}

/**
 * Capçalera del mode Parla.
 * @param {Object} props
 * @param {string} [props.titol='Parla'] — Títol del mode
 * @param {string} [props.desc="Puja un vídeo on parlis o grava'l ara amb la càmera."] — Descripció
 */
function ParlaCap({ titol = 'Parla', desc = "Puja un vídeo on parlis o grava'l ara amb la càmera." }) {
  return (
    <div className="parla-cap">
      <SimbolParla />
      <h1 className="parla-cap__titol">{titol}</h1>
      <p className="parla-cap__desc">{desc}</p>
    </div>
  )
}

export default ParlaCap