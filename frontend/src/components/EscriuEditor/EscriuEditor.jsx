/* Pas 3 del mode Escriu: editor de frases (04.5.4_Escriu_Editor).
   Frases editables + proposta de com ha de sonar cada frase (números i dates
   desplegats) + partitura. El text dels subtítols no canvia. */

import { useEffect, useState } from 'react'
import { Button, TextField, Input } from 'react-aria-components'
import { pronunciarFrases } from '../../api'
import './EscriuEditor.css'

/**
 * Editor de frases del mode Escriu.
 * @param {Object} props
 * @param {Function} [props.onPublicar] — Continuar a publicar (rep les frases editades)
 * @param {Function} [props.onTornar] — Tornar al guió si no hi ha frases
 * @param {Array} [props.frases] — Frases
 */
function EscriuEditor({ onPublicar, onTornar, frases = [] }) {
  const [frasesLocal, setFrasesLocal] = useState(frases)
  // Les frases inicials es guarden un cop: la petició al model no s'ha de repetir.
  const [inicials] = useState(() => frases.map((frase) => ({ id: frase.id, text: frase.text })))
  const [propostes, setPropostes] = useState({})
  const [acceptades, setAcceptades] = useState({})
  const [errorVeu, setErrorVeu] = useState(null)

  /* Com ha de llegir la veu cada frase (números, dates…). Si el model falla,
     no es bloqueja res: la veu llegirà el text tal com és. */
  useEffect(() => {
    if (!inicials.length) return undefined
    let vigent = true
    pronunciarFrases(inicials.map((frase) => frase.text))
      .then((resposta) => {
        if (!vigent) return
        const llista = Array.isArray(resposta?.frases) ? resposta.frases : []
        const noves = {}
        const triades = {}
        llista.forEach((proposta, index) => {
          const frase = inicials[index]
          const text = (proposta || '').trim()
          if (frase && text && text !== frase.text) {
            noves[frase.id] = text
            triades[frase.id] = true
          }
        })
        setPropostes(noves)
        setAcceptades(triades)
      })
      .catch(() => {
        if (vigent) {
          setErrorVeu('No hem pogut proposar com sonarà: la veu llegirà el text tal com és.')
        }
      })
    return () => {
      vigent = false
    }
  }, [inicials])

  const canviaText = (id, nou) => {
    setFrasesLocal((prev) =>
      prev.map((f) => (f.id === id ? { ...f, text: nou } : f)),
    )
  }

  const alternaVeu = (id) => {
    setAcceptades((prev) => ({ ...prev, [id]: !prev[id] }))
  }

  /* En publicar, cada frase viatja amb `textVeu` si la persona l'ha acceptada. */
  const gestionaPublicar = () => {
    if (frasesLocal.length === 0) return
    const ambVeu = frasesLocal.map((frase) => ({
      ...frase,
      textVeu: acceptades[frase.id] ? propostes[frase.id] : undefined,
    }))
    onPublicar?.(ambVeu)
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

      {frasesLocal.length === 0 && (
        <div className="escribu-editor__buit" role="status">
          <p>Encara no hi ha cap frase.</p>
          <p>Torna enrere i escriu o enganxa una mica de text.</p>
          {onTornar && (
            <Button className="escribu-editor__torna" onPress={onTornar}>
              Torna al guió
            </Button>
          )}
        </div>
      )}

      {errorVeu && (
        <p className="escribu-editor__veu-nota" role="status">
          {errorVeu}
        </p>
      )}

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
              {propostes[frase.id] && (
                <div className="escribu-editor__veu">
                  <p className="escribu-editor__veu-titol">
                    Com ho ha de dir la veu? · {frase.inici}
                  </p>
                  <p className="escribu-editor__veu-desc">
                    La veu llegiria el text amb els números i les dates desplegats:
                  </p>
                  <p className="escribu-editor__veu-proposta">
                    {propostes[frase.id]}
                  </p>
                  <div className="escribu-editor__veu-accions">
                    <Button
                      className={`escribu-editor__veu-boto ${
                        acceptades[frase.id] ? 'escribu-editor__veu-boto--triat' : ''
                      }`}
                      onPress={() => alternaVeu(frase.id)}
                      aria-pressed={acceptades[frase.id]}
                    >
                      {acceptades[frase.id] ? '✓ Queda-me-la' : 'Descarta'}
                    </Button>
                  </div>
                  <p className="escribu-editor__veu-nota">
                    El subtítol no canvia: només canvia com sona.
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
        <Button
          className="escribu-editor__publica"
          onPress={gestionaPublicar}
          isDisabled={frasesLocal.length === 0}
        >
          Continua a publicar
        </Button>
      </div>
    </div>
  )
}

export default EscriuEditor