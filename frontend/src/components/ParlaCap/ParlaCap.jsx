/* Capçalera del mode Parla: símbol de la marca + títol + descripció. */

import SimbolMarca from '../SimbolMarca/SimbolMarca'
import './ParlaCap.css'

/**
 * Capçalera del mode Parla.
 * @param {Object} props
 * @param {string} [props.titol='Parla'] — Títol del mode
 * @param {string} [props.desc="Puja un vídeo on parlis o grava'l ara amb la càmera."] — Descripció
 */
function ParlaCap({ titol = 'Parla', desc = "Puja un vídeo on parlis o grava'l ara amb la càmera." }) {
  return (
    <div className="parla-cap">
      <SimbolMarca className="parla-cap__simbol" />
      <h1 className="parla-cap__titol">{titol}</h1>
      <p className="parla-cap__desc">{desc}</p>
    </div>
  )
}

export default ParlaCap