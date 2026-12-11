/* Secció "Com funciona" de la portada: 3 passos.
   Propietats: un array de passos amb número, títol i descripció. */

import './ComFunciona.css'

/* Un pas individual */
function Pas({ num, titol, desc }) {
  return (
    <div className="com-funciona__pas" role="listitem">
      <div className="com-funciona__num" aria-hidden="true">
        {num}
      </div>
      <h2 className="com-funciona__titol">{titol}</h2>
      <p className="com-funciona__desc">{desc}</p>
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
      desc: "La IA marca on dubta. Tu decideixes.",
    },
    {
      num: '03',
      titol: 'Arriba a tothom',
      desc: "Un enllaç. Cadascú tria com ho entén.",
    },
  ],
}) {
  return (
    <section className="com-funciona" aria-labelledby="com-funciona-titol">
      <h2 id="com-funciona-titol" className="sr-only">
        Com funciona
      </h2>
      {pasos.map((pas) => (
        <Pas key={pas.num} {...pas} />
      ))}
    </section>
  )
}

export default ComFunciona