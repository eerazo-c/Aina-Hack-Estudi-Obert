/* Logo d'Estudi Obert: símbol de porta oberta + text.
   El SVG és placeholder fins que exportem el real del Figma. */

import { useMemo } from 'react'
import './Logo.css'

function Logo() {
  // SVG inline del símbol: un quadrat amb un quart de cercle tallat a la cantonada
  const svg = useMemo(
    () => (
      <svg
        className="logo__simbol"
        viewBox="0 0 32 32"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        focusable="false"
      >
        {/* Fons del símbol */}
        <rect width="32" height="32" rx="6" fill="var(--color-parla)" />
        {/* Canttonada oberta: arc que simula una porta oberta */}
        <circle cx="32" cy="32" r="20" fill="var(--color-fons)" />
      </svg>
    ),
    [],
  )

  return (
    <div className="logo" role="banner">
      {svg}
      <span className="logo__text">
        Estudi <span className="logo__text--accent">Obert</span>
      </span>
    </div>
  )
}

export default Logo