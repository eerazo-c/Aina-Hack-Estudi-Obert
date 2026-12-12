/* Pas 1 de l'onboarding: "Com treballes?" (04.1.2_Benvinguda).
   Dues opcions grans: Amb so / Sense so. Elecció única accessible amb RadioGroup. */

import { Radio, RadioGroup } from 'react-aria-components'
import './EleccioSo.css'

const OPCIONS = [
  {
    id: 'amb-so',
    titol: 'Amb so',
    desc: 'Avisos amb so i amb text. L\u2019editor et deixa escoltar cada frase.',
    color: 'parla',
  },
  {
    id: 'sense-so',
    titol: 'Sense so',
    desc: 'Tot el que sona també es veu: avisos visuals, el ritme de la veu en ones i els subtítols sempre a la vista.',
    color: 'signa',
  },
]

/**
 * Elecció "Com treballes?".
 * @param {Object} props
 * @param {string} props.valor — Opció triada
 * @param {Function} props.enCanviar — Callback en canviar
 */
function EleccioSo({ valor, enCanviar }) {
  return (
    <RadioGroup
      className="eleccio-so"
      value={valor}
      onChange={enCanviar}
      aria-label="Com treballes"
    >
      {OPCIONS.map((op) => (
        <Radio key={op.id} value={op.id} className="eleccio-so__targeta">
          <span className={`eleccio-so__simbol eleccio-so__simbol--${op.color}`} aria-hidden="true" />
          <span className="eleccio-so__cos">
            <span className="eleccio-so__titol">{op.titol}</span>
            <span className="eleccio-so__desc">{op.desc}</span>
          </span>
          <span className="eleccio-so__marca" aria-hidden="true" />
        </Radio>
      ))}
    </RadioGroup>
  )
}

export default EleccioSo