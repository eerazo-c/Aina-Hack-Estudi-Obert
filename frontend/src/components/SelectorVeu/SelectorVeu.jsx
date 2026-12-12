/* Selector de variant i veu en píldores (F08 · 26:412 del Figma).
   Les variants del català i les veus disponibles es trien amb botons. */

import { Button } from 'react-aria-components'
import './SelectorVeu.css'

const VARIANTS = [
  { id: 'central', nom: 'Central' },
  { id: 'balear', nom: 'Balear' },
  { id: 'nord-occidental', nom: 'Nord-occidental' },
  { id: 'valencia', nom: 'Valencià' },
]

const VEUS_EXEMPLE = [
  { id: '0', nom: 'Veu 0', variant: null },
  { id: '2', nom: 'Veu 2', variant: null },
  { id: '4', nom: 'Veu 4', variant: null },
  { id: '6', nom: 'Veu 6', variant: null },
]

/**
 * Selector de variant i veu.
 * @param {Object} props
 * @param {string} props.variant — Variant triada
 * @param {string} props.veu — Veu triada
 * @param {Array} [props.veus] — Veus del backend: [{ id, nom, variant, mostra_url }]
 * @param {Function} props.enCanviarVariant — Callback de canvi de variant
 * @param {Function} props.enCanviarVeu — Callback de canvi de veu
 */
function SelectorVeu({
  variant,
  veu,
  veus,
  enCanviarVariant,
  enCanviarVeu,
  mostraNota = true,
}) {
  const disponibles = veus?.length ? veus : VEUS_EXEMPLE
  // Només s'ofereixen les veus de la variant triada (les d'exemple valen per a totes).
  const delVariant = disponibles.filter((v) => !v.variant || v.variant === variant)
  const opcions = delVariant.length ? delVariant : disponibles

  return (
    <div className="selector-veu">
      <div className="selector-veu__fila" role="group" aria-label="Variant del català">
        {VARIANTS.map((opcio) => (
          <Button
            key={opcio.id}
            className={`selector-veu__pilo${
              variant === opcio.id ? ' selector-veu__pilo--triada' : ''
            }`}
            onPress={() => enCanviarVariant?.(opcio.id)}
            aria-pressed={variant === opcio.id}
          >
            {opcio.nom}
          </Button>
        ))}
      </div>

      <div className="selector-veu__fila" role="group" aria-label="Veu">
        {opcions.map((opcio) => (
          <Button
            key={opcio.id}
            className={`selector-veu__pilo${
              veu === opcio.id ? ' selector-veu__pilo--fosca' : ''
            }`}
            onPress={() => enCanviarVeu?.(opcio.id)}
            aria-pressed={veu === opcio.id}
          >
            ▶ {opcio.nom}
          </Button>
        ))}
        <span className="selector-veu__ajuda">Escolta abans de triar</span>
      </div>

      {mostraNota && (
        <p className="selector-veu__nota">
          Septentrional i alguerès encara no tenen veu. Els subtítols sí que es poden
          escriure en qualsevol variant.
        </p>
      )}
    </div>
  )
}

export default SelectorVeu