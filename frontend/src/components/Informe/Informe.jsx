/* Informe d'accessibilitat (F11 · 20:274 del Figma).
   Set indicadors amb estat (Correcte / Revisa / Clar %) i un botó "Arregla-ho"
   que corregeix els que es poden arreglar automàticament. */

import { useState } from 'react'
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
 * @param {Array} [props.indicadors] — Llista d'indicadors
 * @param {Function} [props.onArregla] — Callback en prémer "Arregla-ho"
 */
function Informe({ indicadors = INDICADORS_INICIALS, onArregla }) {
  const [llista, setLlista] = useState(indicadors)

  const revisa = llista.filter((i) => i.estat === 'revisa')
  const ok = llista.length - revisa.length
  const total = llista.length
  const totCorrecte = revisa.length === 0

  // "Arregla-ho": els indicadors 'revisa' passen a 'correcte'
  const arregla = () => {
    setLlista((prev) =>
      prev.map((i) =>
        i.estat === 'revisa' ? { ...i, estat: 'correcte', valor: 'Correcte' } : i,
      ),
    )
    onArregla?.()
  }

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
            : `Revisa · ${ok} de ${total}`}
        </span>
      </div>

      {/* Indicadors */}
      <ul className="informe__llista">
        {llista.map((ind) => (
          <li key={ind.id} className="informe__indicador">
            <span className="informe__nom">{ind.nom}</span>
            <span className={`informe__xip informe__xip--${ind.estat}`}>
              <IconaEstat estat={ind.estat} />
              {ind.valor}
            </span>
          </li>
        ))}
      </ul>

      {/* Arregla-ho */}
      {!totCorrecte && (
        <Button className="informe__arregla" onPress={arregla}>
          Arregla-ho ({revisa.length})
        </Button>
      )}
    </section>
  )
}

export default Informe