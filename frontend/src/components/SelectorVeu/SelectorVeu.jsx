/* Selector de variant i veu (F08 · 26:412 del Figma).
   Dues llistes desplegables accessibles (react-aria Select): variant del català
   i veu concreta. Si el backend retorna les veus (GET /api/veus), es fan servir
   les seves; si no, les d'exemple. Nota sobre les variants sense veu. */

import { Button, Label, ListBox, ListBoxItem, Popover, Select, SelectValue } from 'react-aria-components'
import './SelectorVeu.css'

/* Variants del català que entén el contracte (POST /publica · variant). */
const VARIANTS = [
  { id: 'central', nom: 'Central' },
  { id: 'balear', nom: 'Balear' },
  { id: 'nord-occidental', nom: 'Nord-occidental' },
  { id: 'valencia', nom: 'Valencià' },
]

/* Veus d'exemple mentre GET /api/veus no estigui disponible. */
const VEUS_EXEMPLE = [
  { id: 'veu-1', nom: 'Veu 1', variant: null },
  { id: 'veu-2', nom: 'Veu 2', variant: null },
  { id: 'veu-3', nom: 'Veu 3', variant: null },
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
function SelectorVeu({ variant, veu, veus, enCanviarVariant, enCanviarVeu }) {
  const disponibles = veus?.length ? veus : VEUS_EXEMPLE
  // Només s'ofereixen les veus de la variant triada (les d'exemple valen per a totes).
  const delVariant = disponibles.filter((v) => !v.variant || v.variant === variant)
  const opcions = delVariant.length ? delVariant : disponibles

  return (
    <div className="selector-veu">
      <div className="selector-veu__camps">
        <Select
          className="selector-veu__select"
          selectedKey={variant}
          onSelectionChange={enCanviarVariant}
        >
          <Label className="selector-veu__label">Variant</Label>
          <Button className="selector-veu__boto">
            <SelectValue />
            <span aria-hidden="true">▾</span>
          </Button>
          <Popover className="selector-veu__popover">
            <ListBox className="selector-veu__llista">
              {VARIANTS.map((v) => (
                <ListBoxItem key={v.id} id={v.id} className="selector-veu__item">
                  {v.nom}
                </ListBoxItem>
              ))}
            </ListBox>
          </Popover>
        </Select>

        <Select
          className="selector-veu__select"
          selectedKey={veu}
          onSelectionChange={enCanviarVeu}
        >
          <Label className="selector-veu__label">Veu</Label>
          <Button className="selector-veu__boto">
            <SelectValue />
            <span aria-hidden="true">▾</span>
          </Button>
          <Popover className="selector-veu__popover">
            <ListBox className="selector-veu__llista">
              {opcions.map((v) => (
                <ListBoxItem key={v.id} id={v.id} className="selector-veu__item">
                  {v.nom}
                </ListBoxItem>
              ))}
            </ListBox>
          </Popover>
        </Select>
      </div>

      <p className="selector-veu__nota">
        Septentrional i alguerès encara no tenen veu. Els subtítols sí que es poden
        escriure en qualsevol variant.
      </p>
    </div>
  )
}

export default SelectorVeu