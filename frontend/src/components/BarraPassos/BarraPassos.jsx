/* Barra de passos (Entrada → Revisa → Publica) adaptada a react-aria-components.
   Accessible amb labels clars per a lectors de pantalla. */

import { Tab, TabList, TabPanel, Tabs } from 'react-aria-components'
import './BarraPassos.css'

/* Icones de passos */
function IconaEntrada() {
  return (
    <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M3 10h14M3 10l4-4M3 10l4 4" />
    </svg>
  )
}

function IconaRevisa() {
  return (
    <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M3 10h14M3 10l4-4M3 10l4 4" />
    </svg>
  )
}

function IconaPublica() {
  return (
    <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M3 10h14M3 10l4-4M3 10l4 4" />
    </svg>
  )
}

/**
 * Barra de passos del flux de creació.
 * @param {Object} props
 * @param {string} [props.pasActual='entrada'] — 'entrada' | 'revisa' | 'publica'
 */
function BarraPassos({ pasActual = 'entrada' }) {
  const passos = [
    { id: 'entrada', titol: 'Entrada', icona: <IconaEntrada /> },
    { id: 'revisa', titol: 'Revisa', icona: <IconaRevisa /> },
    { id: 'publica', titol: 'Publica', icona: <IconaPublica /> },
  ]

  return (
    <div className="barra-passos" role="navigation" aria-label="Passos del procés">
      {passos.map((pas, index) => (
        <div key={pas.id} className="barra-passos__pas">
          <div className={`barra-passos__pas__num ${pasActual === pas.id ? 'barra-passos__pas__num--actiu' : ''}`}>
            {pas.icona}
          </div>
          <span className={`barra-passos__pas__titol ${pasActual === pas.id ? 'barra-passos__pas__titol--actiu' : ''}`}>
            {pas.titol}
          </span>
          {index < passos.length - 1 && (
            <div className="barra-passos__separador" aria-hidden="true">→</div>
          )}
        </div>
      ))}
    </div>
  )
}

export default BarraPassos