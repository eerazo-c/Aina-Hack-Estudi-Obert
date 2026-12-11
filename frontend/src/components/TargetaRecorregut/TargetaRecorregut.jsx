/* Targeta de recorregut (Parla / Signa / Escriu) de la pantalla Inici.
   Símbol de color + títol + descripció + fletxa. Accessible amb react-aria Button. */

import { Button } from 'react-aria-components'
import './TargetaRecorregut.css'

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
      <span className="targeta-recorregut__simbol" aria-hidden="true" />
      <span className="targeta-recorregut__cos">
        <span className="targeta-recorregut__titol">{titol}</span>
        <span className="targeta-recorregut__desc">{desc}</span>
      </span>
      <span className="targeta-recorregut__fletxa" aria-hidden="true">→</span>
    </Button>
  )
}

export default TargetaRecorregut