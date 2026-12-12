/* Pas 2 de l'onboarding: "Com vols sonar?" (04.1.3_La_teva_veu).
   Tria de variant del català + elecció de veu amb mostra. */

import { Button } from 'react-aria-components'
import './EleccioVeu.css'

const VARIANTS = [
  { id: 'central', nom: 'Central' },
  { id: 'balear', nom: 'Balear' },
  { id: 'nord-occidental', nom: 'Nord-occidental' },
  { id: 'valencia', nom: 'Valencià' },
]

const VEUS = [
  { id: '0', nom: 'Veu 0', variant: null },
  { id: '2', nom: 'Veu 2', variant: null },
]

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
  const disponibles = veus?.length ? veus : VEUS
  // Només s'ofereixen les veus de la variant triada (les d'exemple valen per a totes).
  const delVariant = disponibles.filter((v) => !v.variant || v.variant === variant)
  const opcions = delVariant.length ? delVariant : disponibles
  // Si la veu desada és d'una altra variant, es mostra la primera que hi ha.
  const veuTriada = opcions.some((v) => v.id === veu) ? veu : opcions[0]?.id
  return (
    <div className="eleccio-veu">
      {/* Variant */}
      <div className="eleccio-veu__bloc">
        <p className="eleccio-veu__etiqueta">La teva variant</p>
        <div className="eleccio-veu__variants" role="group" aria-label="Variant del català">
          {VARIANTS.map((v) => (
            <Button
              key={v.id}
              className={`eleccio-veu__variant ${
                variant === v.id ? 'eleccio-veu__variant--triada' : ''
              }`}
              onPress={() => enCanviarVariant(v.id)}
              aria-pressed={variant === v.id}
            >
              {v.nom}
            </Button>
          ))}
        </div>
        <p className="eleccio-veu__nota">
          Septentrional i alguerès: de moment, només subtítols.
        </p>
      </div>

      {/* Veus */}
      <div className="eleccio-veu__bloc">
        <p className="eleccio-veu__etiqueta">Les veus</p>
        <div className="eleccio-veu__veus">
          {opcions.map((v) => (
            <div
              key={v.id}
              className={`eleccio-veu__veu ${
                veuTriada === v.id ? 'eleccio-veu__veu--triada' : ''
              }`}
            >
              <Button
                className="eleccio-veu__veu-tria"
                onPress={() => enCanviarVeu(v.id)}
                aria-pressed={veuTriada === v.id}
              >
                <span className="eleccio-veu__veu-nom">{v.nom}</span>
                {veuTriada === v.id && (
                  <span className="eleccio-veu__veu-marca" aria-hidden="true">✓</span>
                )}
              </Button>
              <Button
                className="eleccio-veu__veu-escolta"
                aria-label={`Escolta la mostra de ${v.nom}`}
              >
                <span aria-hidden="true">▶</span> Escolta
              </Button>
            </div>
          ))}
        </div>
        <p className="eleccio-veu__nota">
          La veu és sintètica (Matxa, d'Aina). Ho diem sempre a qui t'escolta.
        </p>
      </div>
    </div>
  )
}

export default EleccioVeu