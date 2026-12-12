/* Secció "Què passarà": 3 passos numèrics amb descripció. */

import './ParlaQuina.css'

const PASSOS = {
  parla: [
    "T'escoltem i escrivim els subtítols.",
    'Marquem les frases on dubtem.',
    'Tu revises i decideixes.',
  ],
  signa: [
    'Llegim els signes de les mans i la cara.',
    'Et proposem les frases en català.',
    'Tu confirmes signe a signe.',
  ],
}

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
 * Secció "Què passarà" amb els 3 passos del mode.
 * @param {Object} props
 * @param {string} [props.titol='Què passarà'] — Títol de la secció
 * @param {'parla'|'signa'} [props.mode='parla'] — Mode del flux
 */
function ParlaQuina({ titol = 'Què passarà', mode = 'parla' }) {
  const passos = PASSOS[mode] || PASSOS.parla
  return (
    <div className={`parla-quina parla-quina--${mode}`} role="list">
      <h2 className="parla-quina__titol">{titol}</h2>
      {passos.map((desc, index) => (
        <Pas key={desc} num={String(index + 1)} desc={desc} />
      ))}
    </div>
  )
}

export default ParlaQuina