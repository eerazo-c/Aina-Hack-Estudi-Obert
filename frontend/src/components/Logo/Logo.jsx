/* Logo d'Estudi Obert: símbol de la porta oberta (quadrat amb la cantonada
   de dalt-dreta oberta) + text "estudi obert". */

import './Logo.css'

function Logo() {
  return (
    <div className="logo">
      <svg
        className="logo__simbol"
        viewBox="0 0 40 40"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        focusable="false"
      >
        {/* Peça de la marca: quadrat amb tres cantonades arrodonides */}
        <rect width="40" height="40" rx="11" fill="var(--primitiu-tinta)" />
        {/* Porta oberta: es buida la cantonada de dalt-dreta */}
        <circle cx="40" cy="0" r="15" fill="var(--color-fons)" />
        {/* Peça de color (recorregut) a la porta */}
        <rect x="24" y="24" width="16" height="16" rx="4" fill="var(--color-parla)" />
      </svg>
      <span className="logo__text">estudi obert</span>
    </div>
  )
}

export default Logo