/* Botó "Nova projecte" amb contorn puntejat, adaptat a react-aria-components. */

import { Button } from 'react-aria-components'
import './BotoNova.css'

/**
 * Botó "Nova projecte" amb react-aria per accessibilitat.
 * @param {Object} props
 * @param {Function} [props.enPremer] — Callback quan es prem
 */
function BotoNova({ enPremer }) {
  return (
    <Button
      className="boto-nova"
      onPress={enPremer}
      aria-label="Crear un nou projecte"
    >
      <span className="boto-nova__icona" aria-hidden="true">
        +
      </span>
      Nova projecte
    </Button>
  )
}

export default BotoNova