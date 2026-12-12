/* Estat buit de Projectes (04.2.3_Projectes_buit).
   Símbol + missatge + dues accions quan no hi ha cap projecte. */

import { Button } from 'react-aria-components'
import './ProjecteBuit.css'

/**
 * Estat buit de la llista de projectes.
 * @param {Object} props
 * @param {Function} [props.enComenca] — "Comença el primer"
 * @param {Function} [props.enObreEnllac] — "Obre amb un enllaç d'edició"
 */
function ProjecteBuit({ enComenca, enObreEnllac }) {
  return (
    <div className="projecte-buit">
      <span className="projecte-buit__simbol" aria-hidden="true" />

      <h2 className="projecte-buit__titol">Encara no tens cap projecte</h2>
      <p className="projecte-buit__desc">
        Els projectes es desen en aquest navegador. No cal crear cap compte. Si en
        vas fer un en un altre ordinador, obre'l amb el seu enllaç d'edició.
      </p>

      <div className="projecte-buit__accions">
        <Button className="projecte-buit__boto projecte-buit__boto--principal" onPress={enComenca}>
          Comença el primer
        </Button>
        {enObreEnllac && (
          <Button className="projecte-buit__boto" onPress={enObreEnllac}>
            Obre amb un enllaç d'edició
          </Button>
        )}
      </div>
    </div>
  )
}

export default ProjecteBuit