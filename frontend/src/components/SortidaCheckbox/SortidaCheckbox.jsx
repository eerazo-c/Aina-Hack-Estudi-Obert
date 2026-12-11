/* Checkbox de sortida adaptat a react-aria-components.
   Accessible amb labels clars i descripció per a lectors de pantalla. */

import { Checkbox } from 'react-aria-components'
import './SortidaCheckbox.css'

/**
 * Checkbox per a cada opció de sortida.
 * @param {Object} props
 * @param {string} props.id — Identificador únic
 * @param {string} props.titol — Títol de l'opció
 * @param {string} props.desc — Descripció detallada
 * @param {boolean} [props['checked']=true] — Per defecte marcat
 * @param {Function} [props['onCheckedChange']] — Callback quan es canvia
 * @param {string} [props['aria-label']] — Etiqueta accessible
 */
function SortidaCheckbox({
  id,
  titol,
  desc,
  checked = true,
  onCheckedChange,
  ...rest
}) {
  return (
    <Checkbox
      id={id}
      className="sortida-checkbox"
      defaultSelected={checked}
      onChange={onCheckedChange}
      {...rest}
    >
      <div className="sortida-checkbox__casella">
        <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth={2} aria-hidden="true" className="sortida-checkbox__check-icon">
          <path d="M4 10l4 4 8-8" />
        </svg>
      </div>
      <div className="sortida-checkbox__cos">
        <h3 className="sortida-checkbox__titol">{titol}</h3>
        <p className="sortida-checkbox__desc">{desc}</p>
      </div>
    </Checkbox>
  )
}

export default SortidaCheckbox