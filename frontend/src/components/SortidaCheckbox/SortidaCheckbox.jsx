/* Targeta d'una sortida de Publicar: checkbox gran + títol + descripció + enllaç.
   El contingut extra (selector de veu) es passa com a children. */

import { Checkbox } from 'react-aria-components'
import './SortidaCheckbox.css'

/**
 * Targeta d'opció de sortida.
 * @param {Object} props
 * @param {string} props.id
 * @param {string} props.titol
 * @param {string} props.desc
 * @param {boolean} [props.checked=true]
 * @param {Function} [props.onCheckedChange]
 * @param {string} [props.punt] — Color del punt del títol
 * @param {string} [props.enllac='Què vol dir?'] — Text de l'enllaç d'ajuda
 * @param {Function} [props.enEnllac]
 */
function SortidaCheckbox({
  id,
  titol,
  desc,
  checked = true,
  onCheckedChange,
  punt,
  enllac = 'Què vol dir?',
  enEnllac,
  children,
}) {
  return (
    <div className={`sortida-checkbox${checked ? ' sortida-checkbox--triada' : ''}`}>
      <Checkbox
        id={id}
        className="sortida-checkbox__cap"
        isSelected={checked}
        onChange={onCheckedChange}
      >
        <span
          className={`sortida-checkbox__casella${checked ? ' sortida-checkbox__casella--triada' : ''}`}
          aria-hidden="true"
        >
          ✓
        </span>
        <span className="sortida-checkbox__cos">
          <span className="sortida-checkbox__titol">
            {punt && <span className="sortida-checkbox__punt" style={{ background: punt }} />}
            {titol}
          </span>
          <span className="sortida-checkbox__desc">{desc}</span>
        </span>
      </Checkbox>

      {enllac && (
        <button type="button" className="sortida-checkbox__enllac" onClick={enEnllac}>
          {enllac} →
        </button>
      )}

      {children}
    </div>
  )
}

export default SortidaCheckbox