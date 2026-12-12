/* Capçalera de la pantalla de publicar amb el símbol de la marca. */

import SimbolMarca from '../SimbolMarca/SimbolMarca'
import './PublicarCap.css'

/**
 * Capçalera de la pantalla de publicar.
 * @param {Object} props
 * @param {string} [props.titol='Com vols arribar?'] — Títol principal
 * @param {string} [props.desc='Ja hem marcat el que funciona per a més gent. Pots canviar-ho.'] — Descripció
 * @param {'parla'|'signa'|'escriu'} [props.mode='parla'] — Color del mode
 */
function PublicarCap({
  titol = 'Com vols arribar?',
  desc = 'Ja hem marcat el que funciona per a més gent. Pots canviar-ho.',
  mode = 'parla',
}) {
  return (
    <div className={`publicar-cap publicar-cap--${mode}`}>
      <SimbolMarca className="publicar-cap__simbol" />
      <h1 className="publicar-cap__titol">{titol}</h1>
      <p className="publicar-cap__desc">{desc}</p>
    </div>
  )
}

export default PublicarCap