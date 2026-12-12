/* Pas 1 de l'onboarding: «Com treballes?» (04.1.2_Benvinguda).
   Dues targetes grans de color; la triada es marca amb el cercle i «Triat». */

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

/* Ona de so decorativa de la targeta «Amb so». */
function OnaSo() {
  const alcades = [18, 30, 44, 22, 36, 52, 28, 40, 60, 34, 26, 48, 20, 38, 54, 30, 44, 24, 36, 50, 28, 40, 32, 46, 22, 34]
  return (
    <svg className="eleccio-so__ona" viewBox="0 0 420 100" aria-hidden="true" focusable="false">
      {alcades.map((alcada, index) => (
        <rect
          key={index}
          x={index * 16}
          y={50 - alcada / 2}
          width="6"
          height={alcada}
          rx="3"
          fill="currentColor"
        />
      ))}
    </svg>
  )
}

/* Mostra de subtítol i avís de la targeta «Sense so». */
function MostraSubtitol() {
  return (
    <span className="eleccio-so__mostra">
      <span className="eleccio-so__mostra-text">[Música suau] Bon dia, sóc la Carla.</span>
      <span className="eleccio-so__mostra-avis">
        <span aria-hidden="true">ⓘ</span> Revisa: massa ràpida a 00:19
      </span>
    </span>
  )
}

/**
 * Elecció «Com treballes?».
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
        <Radio
          key={op.id}
          value={op.id}
          className="eleccio-so__targeta"
          data-color={op.color}
        >
          {({ isSelected }) => (
            <>
              <span className="eleccio-so__decoracio">
                {op.id === 'amb-so' ? <OnaSo /> : <MostraSubtitol />}
              </span>

              <span className="eleccio-so__cos">
                <span className="eleccio-so__titol">{op.titol}</span>
                <span className="eleccio-so__desc">{op.desc}</span>
              </span>

              <span className="eleccio-so__marca" aria-hidden="true">
                <span>{isSelected ? 'Triat' : 'Tria'}</span>
                <span
                  className={`eleccio-so__cercle${
                    isSelected ? ' eleccio-so__cercle--triat' : ''
                  }`}
                >
                  {isSelected ? '✓' : ''}
                </span>
              </span>
            </>
          )}
        </Radio>
      ))}
    </RadioGroup>
  )
}

export default EleccioSo