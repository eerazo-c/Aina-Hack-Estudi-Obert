/* Accions de la pantalla de publicar (Prova-ho com… + Publica). */

import { Button } from 'react-aria-components'
import './PublicarAccions.css'

/**
 * Accions finals de publicació amb dos botons principals.
 * @param {Object} props
 * @param {Function} [props.enPremerProva] — Callback del botó "Prova-ho com…"
 * @param {Function} [props.enPremerPublica] — Callback del botó "Publica"
 */
function PublicarAccions({ enPremerProva, enPremerPublica }) {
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
        aria-label="Publicar el projecte amb les sortides seleccionades"
      >
        Publica
      </Button>
    </div>
  )
}

export default PublicarAccions