/* Secció "Com funciona" de la portada: 3 passos.
   Cada pas: número (01/02/03) a l'esquerra + títol i descripció a la dreta. */

import './ComFunciona.css'

/* Un pas individual */
function Pas({ num, titol, desc }) {
  return (
    <div className="com-funciona__pas" role="listitem">
      <span className="com-funciona__num" aria-hidden="true">
        {num}
      </span>
      <div className="com-funciona__text">
        <h3 className="com-funciona__titol">{titol}</h3>
        <p className="com-funciona__desc">{desc}</p>
      </div>
    </div>
  )
}

/**
 * Secció "Com funciona" de la Landing.
 * @param {Object} props
 * @param {Array<{num: string, titol: string, desc: string}>} [props.pasos] — Passos a mostrar
 */
function ComFunciona({
  pasos = [
    {
      num: '01',
      titol: 'Crea com et vagi millor',
      desc: 'Parlant, signant o escrivint.',
    },
    {
      num: '02',
      titol: 'Revisa el que proposem',
      desc: 'La IA marca on dubta. Tu decideixes.',
    },
    {
      num: '03',
      titol: 'Arriba a tothom',
      desc: 'Un enllaç. Cadascú tria com ho entén.',
    },
  ],
}) {
  return (
    <section
      className="com-funciona"
      id="com-funciona"
      aria-labelledby="com-funciona-titol"
    >
      <h2 id="com-funciona-titol" className="sr-only">
        Com funciona
      </h2>
      <div className="com-funciona__graella" role="list">
        {pasos.map((pas) => (
          <Pas key={pas.num} {...pas} />
        ))}
      </div>
    </section>
  )
}

export default ComFunciona