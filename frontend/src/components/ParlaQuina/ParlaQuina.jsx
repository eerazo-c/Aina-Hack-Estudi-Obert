/* Secció "Què passarà": 3 passos numèrics amb descripció. */

import './ParlaQuina.css'

/**
 * Un pas individual de "Què passarà".
 * @param {Object} props
 * @param {string} props.num — Número del pas
 * @param {string} props.desc — Descripció del pas
 */
function Pas({ num, desc }) {
  return (
    <div className="parla-quina__pas">
      <div className="parla-quina__num" aria-hidden="true">
        {num}
      </div>
      <p className="parla-quina__desc">{desc}</p>
    </div>
  )
}

/**
 * Secció "Què passarà" amb 3 passos del flux Parla.
 * @param {Object} props
 * @param {string} [props.titol='Què passarà'] — Títol de la secció
 */
function ParlaQuina({ titol = 'Què passarà' }) {
  return (
    <div className="parla-quina" role="list">
      <h2 className="parla-quina__titol">{titol}</h2>
      <Pas num="1" desc="T'escoltem i escrivim els subtítols." />
      <Pas num="2" desc="Marquem les frases on dubtem." />
      <Pas num="3" desc="Tu revises i decides." />
    </div>
  )
}

export default ParlaQuina