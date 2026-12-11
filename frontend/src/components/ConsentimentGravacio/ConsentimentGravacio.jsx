/* Pantalla "Primera gravació · 2 de 2": consentiment abans de gravar (04.1.8).
   Explica què es desa, on, quant de temps i qui ho veu, i demana acceptació. */

import { useState } from 'react'
import { Button, Checkbox } from 'react-aria-components'
import './ConsentimentGravacio.css'

const PUNTS = [
  { num: '1', titol: 'Què desem', desc: 'El vídeo, els subtítols, la veu i la versió fàcil.' },
  { num: '2', titol: 'On', desc: 'Al servidor del projecte. No es fa servir per entrenar cap model.' },
  { num: '3', titol: 'Quant de temps', desc: "L'original s'esborra als 30 dies. La Pàgina Oberta, quan tu vulguis." },
  { num: '4', titol: 'Qui ho veu', desc: "Només qui tingui l'enllaç. No surt als cercadors." },
]

/**
 * Consentiment abans de gravar (pas 2 de 2).
 * @param {Object} props
 * @param {Function} [props.enAccepta] — "Accepta i grava"
 * @param {Function} [props.enAraNo] — "Ara no"
 */
function ConsentimentGravacio({ enAccepta, enAraNo }) {
  const [accepta, setAccepta] = useState(false)

  return (
    <div className="consentiment">
      <p className="consentiment__etapa">Primera gravació · 2 de 2</p>
      <h1 className="consentiment__titol">Abans de gravar</h1>
      <p className="consentiment__desc">
        Sortiràs a la imatge. Volem que sàpigues què passa amb el vídeo.
      </p>

      <ul className="consentiment__punts">
        {PUNTS.map((p) => (
          <li key={p.num} className="consentiment__punt">
            <span className="consentiment__punt-num" aria-hidden="true">{p.num}</span>
            <div>
              <p className="consentiment__punt-titol">{p.titol}</p>
              <p className="consentiment__punt-desc">{p.desc}</p>
            </div>
          </li>
        ))}
      </ul>

      <Checkbox
        className="consentiment__casella"
        isSelected={accepta}
        onChange={setAccepta}
      >
        Ho he entès i hi estic d'acord. Si hi surten altres persones, també els he
        demanat permís.
      </Checkbox>

      <div className="consentiment__accions">
        <Button
          className="consentiment__boto consentiment__boto--principal"
          onPress={enAccepta}
          isDisabled={!accepta}
        >
          Accepta i grava
        </Button>
        <Button className="consentiment__boto" onPress={enAraNo}>
          Ara no
        </Button>
      </div>

      <p className="consentiment__nota">Ho pots esborrar tot quan vulguis.</p>
    </div>
  )
}

export default ConsentimentGravacio