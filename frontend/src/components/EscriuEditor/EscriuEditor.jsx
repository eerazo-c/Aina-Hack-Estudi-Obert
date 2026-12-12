/* Pas 3 del mode Escriu: editor de frases (04.5.4_Escriu_Editor).
   Frases editables + proposta de com ho ha de dir la veu + partitura. */

import { useState } from 'react'
import { Button, TextField, Input } from 'react-aria-components'
import './EscriuEditor.css'

const FRASES_EXEMPLE = [
  { id: 1, inici: '00:00', text: 'El mercat obrirà també els diumenges.' },
  {
    id: 2,
    inici: '00:04',
    text: "Començarà l'1/1/2027.",
    veuProposta: "Començarà l'u de gener de dos mil vint-i-set.",
  },
  { id: 3, inici: '00:09', text: 'Això ajuda les botigues del barri.' },
]

/**
 * Editor de frases del mode Escriu.
 * @param {Object} props
 * @param {Function} [props.onPublicar] — Continuar a publicar (rep les frases editades)
 * @param {Array} [props.frases] — Frases
 */
function EscriuEditor({ onPublicar, frases = FRASES_EXEMPLE }) {
  const [frasesLocal, setFrasesLocal] = useState(frases)
  const [veuAcceptada, setVeuAcceptada] = useState(false)

  const canviaText = (id, nou) => {
    setFrasesLocal((prev) =>
      prev.map((f) => (f.id === id ? { ...f, text: nou } : f)),
    )
  }

  return (
    <div className="escribu-editor">
      {/* Capçalera */}
      <header className="escribu-editor__cap">
        <h1 className="escribu-editor__titol">Frases</h1>
        <span className="escribu-editor__revisar">
          {frasesLocal.length} {frasesLocal.length === 1 ? 'frase' : 'frases'}
        </span>
      </header>

      {/* Frases */}
      <ul className="escribu-editor__frases">
        {frasesLocal.map((frase) => (
          <li key={frase.id} className="escribu-editor__frase">
            <span className="escribu-editor__temps">{frase.inici}</span>
            <div className="escribu-editor__frase-cos">
              <TextField
                className="escribu-editor__camp"
                value={frase.text}
                onChange={(nou) => canviaText(frase.id, nou)}
              >
                <Input className="escribu-editor__input" aria-label={`Edita la frase ${frase.inici}`} />
              </TextField>

              {/* Com ho ha de dir la veu? */}
              {frase.veuProposta && (
                <div className="escribu-editor__veu">
                  <p className="escribu-editor__veu-titol">
                    Com ho ha de dir la veu? · {frase.inici}
                  </p>
                  <p className="escribu-editor__veu-desc">
                    La veu llegiria les xifres una a una. Et proposem:
                  </p>
                  <p className="escribu-editor__veu-proposta">
                    {frase.veuProposta}
                  </p>
                  <div className="escribu-editor__veu-accions">
                    <Button
                      className={`escribu-editor__veu-boto ${
                        veuAcceptada ? 'escribu-editor__veu-boto--triat' : ''
                      }`}
                      onPress={() => setVeuAcceptada((v) => !v)}
                      aria-pressed={veuAcceptada}
                    >
                      {veuAcceptada ? '✓ Desat' : 'Desa'}
                    </Button>
                    <Button className="escribu-editor__veu-boto">Escolta la proposta</Button>
                  </div>
                  <p className="escribu-editor__veu-nota">
                    El subtítol manté «1/1/2027». Només canvia com sona.
                  </p>
                </div>
              )}
            </div>
          </li>
        ))}
      </ul>

      {/* Partitura */}
      <div className="escribu-editor__partitura" aria-hidden="true">
        <p className="escribu-editor__partitura-cap">
          Partitura · les tres versions, frase a frase
        </p>
        <div className="escribu-editor__pista">
          <span className="escribu-editor__pista-nom">Subtítols</span>
          <span className="escribu-editor__peces">
            {Array.from({ length: 12 }).map((_, i) => (
              <span key={i} className="escribu-editor__peca" />
            ))}
          </span>
        </div>
        <div className="escribu-editor__pista">
          <span className="escribu-editor__pista-nom">Veu</span>
          <span className="escribu-editor__peces">
            {Array.from({ length: 12 }).map((_, i) => (
              <span key={i} className="escribu-editor__peca escribu-editor__peca--veu" />
            ))}
          </span>
        </div>
        <div className="escribu-editor__pista">
          <span className="escribu-editor__pista-nom">Fàcil</span>
          <span className="escribu-editor__peces">
            {Array.from({ length: 6 }).map((_, i) => (
              <span key={i} className="escribu-editor__peca escribu-editor__peca--facil" />
            ))}
          </span>
        </div>
      </div>

      {/* Continua */}
      <div className="escribu-editor__accions">
        <Button className="escribu-editor__publica" onPress={() => onPublicar?.(frasesLocal)}>
          Continua a publicar
        </Button>
      </div>
    </div>
  )
}

export default EscriuEditor