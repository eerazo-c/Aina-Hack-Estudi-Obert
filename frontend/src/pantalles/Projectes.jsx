/* Pantalla Projectes (04.2.2_Projectes del Figma).
   Llista de projectes existents amb targetes + botó per crear-ne un de nou. */

import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import LlistaProjectes from '../components/LlistaProjectes/LlistaProjectes'
import '../estils/base.css'
import '../estils/tokens.css'
import './Projectes.css'

/**
 * Pantalla de llista de projectes.
 * @param {Object} props
 * @param {Function} [props.enCanviarPantalla] — Callback per navegar
 * @param {Function} [props.enSeleccionarProjecte] — Callback en seleccionar projecte
 * @param {Function} [props.enNovaProjecte] — Callback per crear projecte nou
 */
function Projectes({ enCanviarPantalla, enSeleccionarProjecte, enNovaProjecte }) {
  return (
    <div className="projectes" data-tema="clar">
      <BarraSuperior enCanviarPantalla={enCanviarPantalla} />

      <main>
        <LlistaProjectes
          enSeleccionar={enSeleccionarProjecte}
          enNova={enNovaProjecte}
        />
      </main>
    </div>
  )
}

export default Projectes