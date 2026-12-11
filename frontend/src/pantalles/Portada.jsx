/* Pantalla Portada (04.1.1_Landing del Figma).
   Hero a dues columnes: Missatge (esquerra) + Retícula viva (dreta), i a sota
   la secció "Com funciona". */

import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import Missatge from '../components/Missatge/Missatge'
import RetriculaViva from '../components/RetriculaViva/RetriculaViva'
import ComFunciona from '../components/ComFunciona/ComFunciona'
import PiePagina from '../components/PiePagina/PiePagina'
import '../estils/base.css'
import '../estils/tokens.css'
import './Portada.css'

/**
 * Pantalla de portada / Landing.
 * @param {Object} props
 * @param {Function} [props.enCanviarPantalla] — Callback per navegar a altres pantalles
 * @param {Function} [props.enPremerComenca] — Callback del botó "Comença ara"
 * @param {Function} [props.enPremerMira] — Callback del botó "Mira com funciona"
 */
function Portada({ enCanviarPantalla, enPremerComenca, enPremerMira }) {
  return (
    <div className="portada" data-tema="fosc">
      <BarraSuperior variant="landing" enCanviarPantalla={enCanviarPantalla} />

      <main className="portada__main">
        {/* Hero a dues columnes */}
        <div className="portada__hero">
          <Missatge
            enPremerComenca={enPremerComenca}
            enPremerMira={enPremerMira}
          />
          <RetriculaViva />
        </div>

        {/* Com funciona */}
        <ComFunciona />
      </main>

      <PiePagina />
    </div>
  )
}

export default Portada