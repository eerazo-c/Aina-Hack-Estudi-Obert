/* Peu de pàgina de la Landing: "Sense comptes · Gratuït · Fet amb els models d'Aina" */

import './PiePagina.css'

function PiePagina() {
  return (
    <footer className="pie-pagina">
      <p className="pie-pagina__text">
        <span>Sense comptes</span>
        <span aria-hidden="true">·</span>
        <span>Gratuït</span>
        <span aria-hidden="true">·</span>
        <span>Fet amb els models d'Aina</span>
      </p>
    </footer>
  )
}

export default PiePagina