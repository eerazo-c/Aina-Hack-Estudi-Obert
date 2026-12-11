/* Pantalla Portada (04.1.1_Landing del Figma).
   Munta: BarraSuperior + Missatge + RetículaViva + ComFunciona + PiePagina. */

import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import Missatge from '../components/Missatge/Missatge'
import RetriculaViva from '../components/RetriculaViva/RetriculaViva'
import ComFunciona from '../components/ComFunciona/ComFunciona'
import PiePagina from '../components/PiePagina/PiePagina'
import '../estils/base.css'
import '../estils/tokens.css'

/**
 * Pantalla de portada / Landing.
 * @param {Object} props
 * @param {Function} [props.enCanviarPantalla] — Callback per navegar a altres pantalles
 * @param {Function} [props.enPremerEndavant] — Callback del botó "Endavant"
 * @param {Function} [props.enPremerReprodueix] — Callback del botó "Reprodueix"
 */
function Portada({ enCanviarPantalla, enPremerEndavant, enPremerReprodueix }) {
  return (
    <div className="portada" data-tema="clar">
      <BarraSuperior enCanviarPantalla={enCanviarPantalla} />

      <main>
        <Missatge
          enPremerEndavant={enPremerEndavant}
          enPremerReprodueix={enPremerReprodueix}
        />

        {/* Retícula animada decorativa */}
        <RetriculaViva />

        {/* Com funciona */}
        <ComFunciona />
      </main>

      <PiePagina />
    </div>
  )
}

export default Portada