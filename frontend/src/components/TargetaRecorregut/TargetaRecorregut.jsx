/* Targeta de recorregut (Parla / Signa / Escriu) de la pantalla Inici.
   Targeta de color sòlid amb el símbol de la marca, títol, descripció i "Comença". */

import { Button } from 'react-aria-components'
import SimbolMarca from '../SimbolMarca/SimbolMarca'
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