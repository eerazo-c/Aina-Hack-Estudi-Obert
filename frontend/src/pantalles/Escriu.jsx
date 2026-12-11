/* Pantalla del mode Escriu (F03).
   Flux: escriure/enganxar text → "Fes-ho més clar" (llenguatge clar) → editor
   de frases amb proposta de veu. */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import EscriuGuio from '../components/EscriuGuio/EscriuGuio'
import EscriuClar from '../components/EscriuClar/EscriuClar'
import EscriuEditor from '../components/EscriuEditor/EscriuEditor'
import './Escriu.css'

/* Capçalera del mode Escriu (símbol menta + títol + descripció). */
function EscriuCap({ titol, desc }) {
  return (
    <div className="escribu-cap">
      <svg className="escribu-cap__simbol" viewBox="0 0 48 48" fill="none" aria-hidden="true" focusable="false">
        <rect width="48" height="48" rx="8" fill="var(--color-escriu)" />
        <circle cx="48" cy="48" r="30" fill="var(--color-fons)" />
      </svg>
      <h1 className="escribu-cap__titol">{titol}</h1>
      <p className="escribu-cap__desc">{desc}</p>
    </div>
  )
}

const TEXT_INICIAL =
  "El mercat municipal obrirà els diumenges a partir del mes de gener, d'acord " +
  "amb la resolució aprovada pel ple, amb l'objectiu de dinamitzar el comerç de " +
  'proximitat i facilitar la conciliació de les famílies del barri.'

/* Parteix el text en frases (punt, interrogació o exclamació) per a l'editor.
   Sense frases no es mostra res: l'editor cau a les seves d'exemple. */
function frasesDelText(text) {
  const trossos = (text.match(/[^.!?\n]+[.!?]*/g) || [])
    .map((tros) => tros.trim())
    .filter(Boolean)
  return trossos.map((tros, posicio) => ({
    id: posicio + 1,
    inici: `00:${String(posicio).padStart(2, '0')}`,
    text: tros,
  }))
}

/**
 * Pantalla completa del mode Escriu.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació entre pantalles
 * @param {Function} [props.onCompleta] — Continuar a publicar
 */
function Escriu({ onCanviaPantalla, onCompleta }) {
  const [pas, setPas] = useState('guio')
  const [text, setText] = useState(TEXT_INICIAL)
  // Les frases de l'editor surten del que ha escrit la persona, no d'un exemple.
  const frases = frasesDelText(text)

  return (
    <div className="pantalla-escribu" data-tema="clar">
      <BarraSuperior enCanviarPantalla={onCanviaPantalla} />

      <main className="pantalla-escribu__main">
        {pas === 'guio' && (
          <>
            <EscriuCap
              titol="Escriu"
              desc="Escriu, enganxa o puja el teu text. El convertirem en veu, subtítols i lectura fàcil."
            />
            <EscriuGuio
              valor={text}
              enCanviar={setText}
              enRevisa={() => setPas('clar')}
              enContinua={() => setPas('editor')}
            />
          </>
        )}

        {pas === 'clar' && (
          <>
            <EscriuCap
              titol="Fes-ho més clar"
              desc="Et proposem canvis frase a frase. Tu decideixes quins et quedes."
            />
            <EscriuClar enContinua={() => setPas('editor')} />
          </>
        )}

        {pas === 'editor' && (
          <>
            <EscriuCap
              titol="Frases"
              desc="Revisa les frases i decideix com les ha de dir la veu."
            />
            <EscriuEditor frases={frases.length ? frases : undefined} onPublicar={onCompleta} />
          </>
        )}
      </main>
    </div>
  )
}

export default Escriu