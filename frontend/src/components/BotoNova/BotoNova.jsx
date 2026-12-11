/* Botó "Nova projecte" amb contorn puntejat. */

import './BotoNova.css'

function BotoNova({ enPremer }) {
  return (
    <button className="boto-nova" onClick={enPremer}>
      <span className="boto-nova__icona" aria-hidden="true">
        +
      </span>
      Nova projecte
    </button>
  )
}

export default BotoNova