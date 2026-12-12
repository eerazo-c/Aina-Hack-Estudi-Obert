/* Informe d'accessibilitat (F11 · 20:274 del Figma).
   Set indicadors amb estat (Correcte / Revisa) i un botó "Arregla-ho" que demana
   al backend que generi el que falta (subtítols, veu, lectura fàcil). Els
   indicadors que necessiten una persona no són arreglables i es queden a Revisa. */

import { Button } from 'react-aria-components'
import './Informe.css'

/* Indicadors per defecte (com al disseny). */
const INDICADORS_INICIALS = [
  { id: 'subtitols', nom: 'Subtítols per a persones sordes', estat: 'correcte', valor: 'Correcte' },
  { id: 'velocitat', nom: 'Velocitat de lectura', estat: 'correcte', valor: 'Correcte' },
  { id: 'llargada', nom: 'Llargada de línia', estat: 'revisa', valor: 'Revisa · 3' },
  { id: 'dubtes', nom: 'Dubtes revisats', estat: 'correcte', valor: 'Correcte' },
  { id: 'audio', nom: 'Versió en àudio', estat: 'correcte', valor: 'Correcte' },
  { id: 'facil', nom: 'Lectura fàcil', estat: 'correcte', valor: 'Correcte' },
  { id: 'clar', nom: 'Llenguatge clar · CatDecide', estat: 'clar', valor: 'Clar · 87%' },
]

/* Icona de cada estat */
function IconaEstat({ estat }) {
  if (estat === 'correcte') return <span aria-hidden="true">✓</span>
  if (estat === 'revisa') return <span aria-hidden="true">↺</span>
  return <span aria-hidden="true">◐</span>
}

/**
 * Informe d'accessibilitat del projecte.
 * @param {Object} props
 * @param {Array} [props.indicadors] — Indicadors del backend (GET /informe)
 * @param {Function} [props.onArregla] — Callback amb la llista d'indicadors a arreglar
 */
function Informe({ indicadors = INDICADORS_INICIALS, onArregla }) {
  const llista = indicadors
  const revisa = llista.filter((indicador) => indicador.estat === 'revisa')
  const arreglables = revisa.filter((indicador) => indicador.arreglable !== false)
  const total = llista.length
  const totCorrecte = revisa.length === 0
  const clau = (indicador) => indicador.id ?? indicador.indicador

  return (
    <section className="informe" aria-labelledby="informe-titol">
      {/* Capçalera */}
      <div className="informe__cap">
        <h2 className="informe__titol" id="informe-titol">
          Informe d'accessibilitat
        </h2>
        <span
          className={`informe__estat ${totCorrecte ? 'informe__estat--be' : 'informe__estat--revisa'}`}
        >
          {totCorrecte
            ? `Tot correcte · ${total} de ${total}`
            : `Revisa · ${total - revisa.length} de ${total}`}
        </span>
      </div>

      {/* Indicadors */}
      <ul className="informe__llista">
        {llista.map((indicador) => (
          <li key={clau(indicador)} className="informe__indicador">
            <span className="informe__nom">{indicador.nom}</span>
            <span className={`informe__xip informe__xip--${indicador.estat}`}>
              <IconaEstat estat={indicador.estat} />
              {indicador.valor}
            </span>
          </li>
        ))}
      </ul>

      {/* Arregla-ho: només el que el sistema pot fer sol */}
      {arreglables.length > 0 && (
        <Button
          className="informe__arregla"
          onPress={() => onArregla?.(arreglables.map(clau))}
        >
          Arregla-ho ({arreglables.length})
        </Button>
      )}
    </section>
  )
}

export default Informe