/* Targeta de recorregut (Parla / Signa / Escriu) de la pantalla Inici.
   Targeta de color sòlid amb peça de la marca, títol, descripció i "Comença". */

import { Button } from 'react-aria-components'
import './TargetaRecorregut.css'

/* Peça de la marca (quadrat amb cantonada oberta) en color de contrast. */
function SimbolMarca() {
  return (
    <svg viewBox="0 0 64 64" fill="none" aria-hidden="true">
      <path
        d="M22 6h20a12 12 0 0 1 12 12v20a12 12 0 0 1-12 12H22A12 12 0 0 1 10 38V18A12 12 0 0 1 22 6Z"
        fill="currentColor"
      />
      <circle cx="54" cy="10" r="14" fill="var(--targeta-fons)" />
    </svg>
  )
}

/**
 * Targeta per triar un recorregut de creació.
 * @param {Object} props
 * @param {string} props.mode — 'parla' | 'signa' | 'escriu'
 * @param {string} props.titol — Títol del recorregut
 * @param {string} props.desc — Descripció
 * @param {Function} [props.enSeleccionar] — Callback amb el mode
 */
function TargetaRecorregut({ mode, titol, desc, enSeleccionar }) {
  return (
    <Button
      className={`targeta-recorregut targeta-recorregut--${mode}`}
      onPress={() => enSeleccionar?.(mode)}
      aria-label={`${titol}. ${desc}`}
    >
      <span className="targeta-recorregut__simbol" aria-hidden="true">
        <SimbolMarca />
      </span>
      <span className="targeta-recorregut__titol">{titol}</span>
      <span className="targeta-recorregut__desc">{desc}</span>
      <span className="targeta-recorregut__comenca">
        Comença <span aria-hidden="true">→</span>
      </span>
    </Button>
  )
}

export default TargetaRecorregut