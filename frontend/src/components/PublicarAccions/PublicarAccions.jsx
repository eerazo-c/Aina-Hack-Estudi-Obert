/* Accions de la pantalla de publicar (Prova-ho com… + Publica). */

import { Button } from 'react-aria-components'
import './PublicarAccions.css'

/**
 * Accions finals de publicació amb dos botons principals.
 * @param {Object} props
 * @param {Function} [props.enPremerProva] — Callback del botó "Prova-ho com…"
 * @param {Function} [props.enPremerPublica] — Callback del botó "Publica"
 * @param {boolean} [props.publicant] — Mentre es publica, el botó queda desactivat
 */
function PublicarAccions({ enPremerProva, enPremerPublica, publicant = false }) {
  return (
    <div className="publicar-accions">
      <Button
        onPress={enPremerProva}
        className="publicar-accions__prova"
        aria-label="Provar les sortides seleccionades"
      >
        Prova-ho com…
      </Button>
      <Button
        onPress={enPremerPublica}
        className="publicar-accions__publica"
        isDisabled={publicant}
        aria-label="Publicar el projecte amb les sortides seleccionades"
      >
        {publicant ? 'Publicant…' : 'Publica'}
      </Button>
    </div>
  )
}

export default PublicarAccions