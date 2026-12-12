/* Camp de títol del projecte: el nom que sortirà a la Pàgina Oberta i al QR. */

import { Input, Label, Text, TextField } from 'react-aria-components'
import './CampTitol.css'

/**
 * Camp de títol accessible (React Aria).
 * @param {Object} props
 * @param {string} props.valor — Títol actual
 * @param {Function} props.enCanviar — Callback amb el títol nou
 * @param {string} [props.ajuda] — Text d'ajuda sota el camp
 */
function CampTitol({ valor, enCanviar, ajuda = 'Sortirà a la Pàgina Oberta i al codi QR.' }) {
  return (
    <TextField className="camp-titol" value={valor} onChange={enCanviar}>
      <Label className="camp-titol__etiqueta">Títol del projecte</Label>
      <Input
        className="camp-titol__camp"
        placeholder="Posa-hi un títol (p. ex. «Pa de pagès amb la Carla»)"
        maxLength={80}
      />
      <Text slot="description" className="camp-titol__ajuda">
        {ajuda}
      </Text>
    </TextField>
  )
}

export default CampTitol