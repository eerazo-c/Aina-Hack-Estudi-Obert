/* Grup d'opcions d'elecció única (chips). Reutilitzat a Perfil i Ajustos.
   Accessible amb react-aria Button i aria-pressed. */

import { Button } from 'react-aria-components'
import './SelectorGrup.css'

/**
 * Grup de chips per triar una opció.
 * @param {Object} props
 * @param {string} props.etiqueta — Etiqueta del grup
 * @param {Array<{id: string, nom: string}>} props.opcions — Opcions
 * @param {string} props.valor — Opció triada
 * @param {Function} props.enCanviar — Callback amb l'id triat
 * @param {string} [props.nota] — Nota sota les opcions
 */
function SelectorGrup({ etiqueta, opcions, valor, enCanviar, nota }) {
  return (
    <div className="selector-grup">
      <p className="selector-grup__etiqueta">{etiqueta}</p>
      <div className="selector-grup__opcions" role="group" aria-label={etiqueta}>
        {opcions.map((o) => (
          <Button
            key={o.id}
            className={`selector-grup__opcio ${
              valor === o.id ? 'selector-grup__opcio--triada' : ''
            }`}
            data-color={o.color}
            onPress={() => enCanviar(o.id)}
            aria-pressed={valor === o.id}
          >
            {o.nom}
          </Button>
        ))}
      </div>
      {nota && <p className="selector-grup__nota">{nota}</p>}
    </div>
  )
}

export default SelectorGrup