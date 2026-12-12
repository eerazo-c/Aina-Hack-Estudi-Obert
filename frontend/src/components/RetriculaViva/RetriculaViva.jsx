/* Retícula viva de la marca (04.1.1_Landing · 40:39 del Figma).
   Graella 4×4 de mòduls quadrats i quarts de cercle (peces de la marca) amb
   quatre xips de sortides flotant al damunt. Els mòduls són decoratius. */

import './RetriculaViva.css'

/* Mòduls de la graella: columna/fila (1-4), tipus de peça i color.
   Colors de recorregut (parla, signa, escriu) + boira de superfície.
   Les peces 'cap' són forats (no es pinten), com al disseny. */
const MODULS = [
  { col: 1, fila: 1, tipus: 'quadrat', color: 'parla' },
  { col: 2, fila: 1, tipus: 'quart-br', color: 'boira' },
  { col: 3, fila: 1, tipus: 'quart-tr', color: 'signa' },
  { col: 1, fila: 2, tipus: 'quart-bl', color: 'escriu' },
  { col: 2, fila: 2, tipus: 'quadrat', color: 'foto' },
  { col: 3, fila: 2, tipus: 'quart-tl', color: 'parla' },
  { col: 4, fila: 2, tipus: 'quart-tr', color: 'boira' },
  { col: 2, fila: 3, tipus: 'quart-br', color: 'parla' },
  { col: 3, fila: 3, tipus: 'quadrat', color: 'escriu' },
  { col: 4, fila: 3, tipus: 'quart-bl', color: 'signa' },
  { col: 1, fila: 4, tipus: 'quart-tl', color: 'boira' },
  { col: 2, fila: 4, tipus: 'quadrat', color: 'foto' },
  { col: 3, fila: 4, tipus: 'quart-tr', color: 'escriu' },
  { col: 4, fila: 4, tipus: 'quart-bl', color: 'parla' },
]

/* Xips de sortides: icona decorativa + text llegible + posició. */
const XIPS = [
  { icona: '✓', text: 'Subtítols per a persones sordes', color: 'tinta', posicio: 'subtitols' },
  { icona: '▶', text: 'Veu en valencià · Veu 2', color: 'parla', posicio: 'veu' },
  { icona: 'Aa', text: 'Lectura fàcil', color: 'escriu', posicio: 'lectura' },
  { icona: '⌁', text: 'Pàgina Oberta + QR', color: 'signa', posicio: 'pagina' },
]

function RetriculaViva() {
  return (
    <div className="retacula-viva">
      {/* Graella de peces de la marca (decorativa) */}
      <div className="retacula-viva__graella" aria-hidden="true">
        {MODULS.map((m, i) => (
          <div
            key={i}
            className={`retacula-viva__modul retacula-viva__modul--${m.tipus} retacula-viva__modul--${m.color}`}
            style={{ gridColumn: m.col, gridRow: m.fila }}
          />
        ))}
      </div>

      {/* Xips de sortides */}
      <ul className="retacula-viva__xips" aria-label="Què pots arribar a publicar">
        {XIPS.map((xip) => (
          <li
            key={xip.posicio}
            className={`retacula-viva__xip retacula-viva__xip--${xip.color} retacula-viva__xip--${xip.posicio}`}
          >
            <span className="retacula-viva__xip__icona" aria-hidden="true">
              {xip.icona}
            </span>
            <span className="retacula-viva__xip__text">{xip.text}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}

export default RetriculaViva