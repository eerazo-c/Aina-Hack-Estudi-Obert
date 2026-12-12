/* Editor de signes del mode Signa (04.4.6_Signa_Editor · 95:1702 del Figma).
   Frases amb els signes reconeguts (glosses), reproductor per mirar el fragment,
   selector per als dubtosos i partitura de les tres versions. */

import { useEffect, useRef, useState } from 'react'
import { Button, Input, TextField } from 'react-aria-components'
import './SignaEditor.css'

/* Frases d'exemple amb els signes reconeguts. */
const FRASES_EXEMPLE = [
  { id: 1, inici: '00:00', text: 'Bon dia.', signes: [{ id: 's1', glosa: 'BON-DIA' }] },
  {
    id: 2,
    inici: '00:01',
    text: 'Avui us explico com arribar al mercat.',
    signes: [
      { id: 's2', glosa: 'AVUI' },
      { id: 's3', glosa: 'EXPLICAR' },
      {
        id: 's4',
        glosa: 'CAMÍ',
        alternatives: [
          { glosa: 'CAMÍ', confianca: 0.62 },
          { glosa: 'CARRER', confianca: 0.21 },
          { glosa: 'ARRIBAR', confianca: 0.09 },
        ],
      },
      { id: 's5', glosa: 'MERCAT' },
    ],
  },
  {
    id: 3,
    inici: '00:09',
    text: 'El mercat obre de dilluns a dissabte.',
    signes: [
      { id: 's6', glosa: 'MERCAT' },
      { id: 's7', glosa: 'OBRIR' },
      { id: 's8', glosa: 'DILLUNS' },
      { id: 's9', glosa: 'DISSABTE' },
    ],
  },
]

/* Un signe reconegut (xip). Si té alternatives, mostra "?" i obre el selector. */
function XipSigne({ signe, enTriar }) {
  const dubte = Boolean(signe.alternatives)
  return (
    <Button
      className={`signa-editor__xip ${dubte ? 'signa-editor__xip--dubte' : ''}`}
      onPress={() => dubte && enTriar(signe.id)}
      aria-label={dubte ? `Signe dubtós ${signe.glosa}, obre opcions` : signe.glosa}
    >
      {signe.glosa}
      {dubte && <span aria-hidden="true"> ?</span>}
    </Button>
  )
}

/**
 * Editor de signes del mode Signa.
 * @param {Object} props
 * @param {Function} [props.onDescripcio] — Callback del botó "Descripció"
 * @param {Function} [props.onPublicar] — Callback per continuar a publicar
 * @param {Array} [props.frases] — Frases amb signes
 * @param {Function} [props.enTriar] — Callback en triar una glosa (signeId, glosa)
 * @param {string} [props.videoUrl] — Vídeo del projecte (es salta al moment del signe)
 * @param {Function} [props.enEditarText] — Callback en desar el text d'una frase (id, text)
 */
function SignaEditor({ onDescripcio, onPublicar, frases = FRASES_EXEMPLE, enTriar, videoUrl, enEditarText }) {
  const [frasesLocal, setFrasesLocal] = useState(frases)
  const [signeActiu, setSigneActiu] = useState(null)
  const [fraseEditant, setFraseEditant] = useState(null)
  const videoRef = useRef(null)

  // En triar un signe dubtós, el vídeo salta al moment d'aquell signe: així es pot
  // mirar el fragment abans de decidir, com demana la targeta «Quin signe és?».
  useEffect(() => {
    if (signeActiu === null || !videoRef.current) return
    for (const frase of frasesLocal) {
      const hi_es = frase.signes.some((signe) => signe.id === signeActiu)
      if (hi_es && frase.iniciSegons != null) {
        videoRef.current.currentTime = frase.iniciSegons
        return
      }
    }
  }, [signeActiu, frasesLocal])

  const perRevisar = frasesLocal.reduce(
    (n, f) => n + f.signes.filter((s) => s.alternatives).length,
    0,
  )

  // Text de la frase: es pot escriure a mà (per exemple, si el signe no és al vocabulari).
  const canviaTextFrase = (id, nou) => {
    setFrasesLocal((prev) => prev.map((f) => (f.id === id ? { ...f, text: nou } : f)))
  }

  const desaTextFrase = (frase) => {
    setFraseEditant(null)
    const actual = frasesLocal.find((f) => f.id === frase.id)
    const original = frases.find((f) => f.id === frase.id)
    if (!actual || !original || actual.text === original.text) return
    setFrasesLocal((prev) => prev.map((f) => (f.id === frase.id ? { ...f, dubte: null } : f)))
    enEditarText?.(frase.id, actual.text)
  }

  // Tria una alternativa per a un signe dubtós
  const gestionaTriar = (signeId, glosa) => {
    setFrasesLocal((prev) =>
      prev.map((f) => ({
        ...f,
        signes: f.signes.map((s) =>
          s.id === signeId ? { ...s, glosa, alternatives: undefined } : s,
        ),
      })),
    )
    setSigneActiu(null)
    // La pantalla desa la tria al projecte; l'editor no depèn que això vagi bé.
    enTriar?.(signeId, glosa)
  }

  // Signe actiu (el que té obert el selector)
  let signeObj = null
  for (const f of frasesLocal) {
    const s = f.signes.find((x) => x.id === signeActiu)
    if (s) {
      signeObj = s
      break
    }
  }

  return (
    <div className="signa-editor">
      {/* Capçalera */}
      <header className="signa-editor__cap">
        <h1 className="signa-editor__titol">Signes</h1>
        <span className="signa-editor__revisar">
          {perRevisar} per revisar · Següent N
        </span>
        <span className="signa-editor__espai" />
        <Button className="signa-editor__accio">Desfés</Button>
        <Button className="signa-editor__accio" onPress={onDescripcio}>
          Descripció
        </Button>
      </header>

      {/* Vídeo del projecte: en triar un signe dubtós salta al seu moment */}
      {videoUrl && (
        <video
          ref={videoRef}
          className="signa-editor__video"
          src={videoUrl}
          controls
          preload="metadata"
          aria-label="Vídeo del projecte per revisar els signes"
        />
      )}

      {/* Frases */}
      <ul className="signa-editor__frases">
        {frasesLocal.map((frase) => (
          <li key={frase.id} className="signa-editor__frase">
            <span className="signa-editor__temps">{frase.inici}</span>
            <div className="signa-editor__frase-cos">
              {fraseEditant === frase.id ? (
                <TextField
                  className="signa-editor__camp-text"
                  value={frase.text}
                  onChange={(nou) => canviaTextFrase(frase.id, nou)}
                  onBlur={() => desaTextFrase(frase)}
                >
                  <Input
                    className="signa-editor__input-text"
                    aria-label={`Text del signe ${frase.inici}`}
                    autoFocus
                    onKeyDown={(event) => {
                      if (event.key === 'Enter') event.currentTarget.blur()
                    }}
                  />
                </TextField>
              ) : (
                <Button
                  className="signa-editor__frase-text"
                  onPress={() => setFraseEditant(frase.id)}
                  aria-label={`Edita el text «${frase.text || 'buit'}»`}
                >
                  {frase.text || 'Escriu el text'}
                </Button>
              )}
              <div className="signa-editor__signes" aria-label="Signes reconeguts">
                {frase.signes.map((signe) => (
                  <XipSigne key={signe.id} signe={signe} enTriar={setSigneActiu} />
                ))}
              </div>
            </div>
          </li>
        ))}
      </ul>

      {/* Selector de signe dubtós */}
      {signeObj && signeObj.alternatives && (
        <div className="signa-editor__dubte" role="group" aria-label="Quin signe és">
          <p className="signa-editor__dubte-titol">Quin signe és? · 00:05</p>
          <p className="signa-editor__dubte-desc">
            No n'estem segurs. Mira el fragment i tria'n un, o escriu-lo tu.
          </p>
          <div className="signa-editor__opcions">
            {signeObj.alternatives.map((alt, i) => (
              <Button
                key={alt.glosa}
                className="signa-editor__opcio"
                onPress={() => gestionaTriar(signeObj.id, alt.glosa)}
                aria-label={`Tria ${alt.glosa}, ${Math.round(alt.confianca * 100)} per cent`}
              >
                <span className="signa-editor__opcio-glosa">{alt.glosa}</span>
                <span className="signa-editor__opcio-conf">
                  {Math.round(alt.confianca * 100)}%{i === 0 ? ' · la més probable' : ''}
                </span>
              </Button>
            ))}
            <Button
              className="signa-editor__opcio signa-editor__opcio--altre"
              onPress={() => gestionaTriar(signeObj.id, 'ALTRES')}
            >
              No és cap d'aquests
            </Button>
          </div>
        </div>
      )}

      {/* Partitura de les tres versions */}
      <div className="signa-editor__partitura" aria-hidden="true">
        <p className="signa-editor__partitura-cap">
          Partitura · les tres versions, frase a frase
        </p>
        <div className="signa-editor__pista">
          <span className="signa-editor__pista-nom">Subtítols</span>
          <span className="signa-editor__peces">
            {Array.from({ length: 12 }).map((_, i) => (
              <span key={i} className="signa-editor__peca" />
            ))}
          </span>
        </div>
        <div className="signa-editor__pista">
          <span className="signa-editor__pista-nom">Veu</span>
          <span className="signa-editor__peces">
            {Array.from({ length: 12 }).map((_, i) => (
              <span key={i} className="signa-editor__peca signa-editor__peca--veu" />
            ))}
          </span>
        </div>
        <div className="signa-editor__pista">
          <span className="signa-editor__pista-nom">Fàcil</span>
          <span className="signa-editor__peces">
            {Array.from({ length: 6 }).map((_, i) => (
              <span key={i} className="signa-editor__peca signa-editor__peca--facil" />
            ))}
          </span>
        </div>
      </div>

      {/* Accions */}
      <div className="signa-editor__accions">
        <Button className="signa-editor__publica" onPress={onPublicar}>
          Continua a publicar
        </Button>
      </div>
    </div>
  )
}

export default SignaEditor