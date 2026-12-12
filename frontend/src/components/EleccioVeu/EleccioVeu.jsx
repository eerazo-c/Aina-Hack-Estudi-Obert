/* Pas 2 de l'onboarding: «Com vols sonar?» (04.1.3_La_teva_veu).
   Variant del català i veus de Matxa del backend, amb mostra i estat de tria. */

import { Button } from 'react-aria-components'
import './EleccioVeu.css'

const VARIANTS = [
  { id: 'central', nom: 'Central' },
  { id: 'valencia', nom: 'Valencià' },
  { id: 'balear', nom: 'Balear' },
  { id: 'nord-occidental', nom: 'Nord-occidental' },
]

/* Mentre el backend no respon, les quatre veus del catàleg de Matxa. */
const VEUS = [
  { id: '0', nom: 'Veu 0 · Central', variant: 'central', mostra_url: null },
  { id: '2', nom: 'Veu 2 · Balear', variant: 'balear', mostra_url: null },
  { id: '4', nom: 'Veu 4 · Nord-occidental', variant: 'nord-occidental', mostra_url: null },
  { id: '6', nom: 'Veu 6 · Valencià', variant: 'valencia', mostra_url: null },
]

const DESCRIPCIONS = {
  central: 'Més greu i pausada. «Avui us ensenyo com fem el pa de pagès.»',
  balear: 'Més oberta i viva. «Avui us ensenyo com fem el pa de pagès.»',
  'nord-occidental': 'Sòbria i clara. «Avui us ensenyo com fem el pa de pagès.»',
  valencia: 'Més aguda i àgil. «Avui us ensenyo com fem el pa de pagès.»',
}

/* Ona de so decorativa de cada veu. */
function OnaVeu() {
  const alcades = [14, 22, 34, 18, 28, 44, 24, 36, 50, 28, 20, 38, 16, 30, 42, 22, 34, 18, 26, 38, 20, 28, 24, 32, 16, 24]
  return (
    <svg viewBox="0 0 240 60" aria-hidden="true" focusable="false">
      {alcades.map((alcada, index) => (
        <rect
          key={index}
          x={index * 9}
          y={30 - alcada / 2}
          width="4"
          height={alcada}
          rx="2"
          fill="currentColor"
        />
      ))}
    </svg>
  )
}

/**
 * Elecció «Com vols sonar?».
 * @param {Object} props
 * @param {string} props.variant — Variant triada
 * @param {string} props.veu — Veu triada
 * @param {Array} [props.veus] — Veus del backend: [{ id, nom, variant, mostra_url }]
 * @param {Function} props.enCanviarVariant — Callback de variant
 * @param {Function} props.enCanviarVeu — Callback de veu
 */
function EleccioVeu({ variant, veu, veus, enCanviarVariant, enCanviarVeu }) {
  const opcions = veus?.length ? veus : VEUS

  return (
    <div className="eleccio-veu">
      <div className="eleccio-veu__variants" role="group" aria-label="Variant del català">
        {VARIANTS.map((opcio) => {
          const triada = variant === opcio.id
          return (
            <Button
              key={opcio.id}
              className={`eleccio-veu__variant${
                triada ? ' eleccio-veu__variant--triada' : ''
              }`}
              onPress={() => enCanviarVariant(opcio.id)}
              aria-pressed={triada}
            >
              {triada && (
                <span className="eleccio-veu__variant-marca" aria-hidden="true">
                  ✓
                </span>
              )}
              {opcio.nom}
            </Button>
          )
        })}
      </div>

      <div className="eleccio-veu__veus">
        {opcions.map((opcio) => {
          const triada = veu === opcio.id
          return (
            <div
              key={opcio.id}
              className={`eleccio-veu__veu${triada ? ' eleccio-veu__veu--triada' : ''}`}
            >
              <div className="eleccio-veu__veu-cap">
                <Button
                  className="eleccio-veu__escolta"
                  aria-label={`Escolta la mostra de ${opcio.nom}`}
                  isDisabled={!opcio.mostra_url}
                >
                  <span aria-hidden="true">▶</span> Escolta
                </Button>
                <span className="eleccio-veu__marca" aria-hidden="true">
                  {triada ? '✓ Triat' : 'Tria'}
                </span>
              </div>

              <Button
                className="eleccio-veu__tria"
                onPress={() => enCanviarVeu(opcio.id)}
                aria-pressed={triada}
                aria-label={`Tria ${opcio.nom}`}
              >
                <span className="eleccio-veu__ona" aria-hidden="true">
                  <OnaVeu />
                </span>
                <span className="eleccio-veu__veu-nom">{opcio.nom}</span>
                <span className="eleccio-veu__desc">
                  {DESCRIPCIONS[opcio.variant] || 'La veu de Matxa per a aquesta variant.'}
                </span>
              </Button>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default EleccioVeu
