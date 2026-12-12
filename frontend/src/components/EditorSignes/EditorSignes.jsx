/* Editor de signes de Signa (04.4.6): reutilitza el layout del editor de Parla
   amb accent blau i afegeix les gloses i el selector de signes dubtosos. */

import { useRef, useState } from 'react'
import { Button, Input, TextField } from 'react-aria-components'
import '../EditorSubtitols/EditorSubtitols.css'
import './EditorSignes.css'

function formataTemp(segons) {
  const total = Math.max(0, Math.floor(Number(segons) || 0))
  const mm = String(Math.floor(total / 60)).padStart(2, '0')
  const ss = String(total % 60).padStart(2, '0')
  return `${mm}:${ss}`
}

function OnaVeu() {
  const altures = [8, 18, 28, 14, 24, 34, 20, 12, 26, 16, 30, 10, 22, 32, 18]
  return (
    <svg className="editor-subtitols__ona" viewBox="0 0 120 36" aria-hidden="true">
      {altures.map((altura, index) => (
        <rect
          key={index}
          x={index * 8}
          y={(36 - altura) / 2}
          width={4}
          height={altura}
          rx={2}
          fill="currentColor"
        />
      ))}
    </svg>
  )
}

/**
 * Editor de signes.
 * @param {Object} props
 * @param {Array} props.frases — Frases amb signes
 * @param {string} [props.videoUrl]
 * @param {Function} [props.enTriar] — Callback en triar una glosa (signeId, glosa)
 * @param {Function} [props.enEditarText] — Callback en desar el text (id, text)
 * @param {Function} [props.onDescripcio]
 * @param {Function} [props.onPublicar]
 */
function EditorSignes({
  frases = [],
  videoUrl,
  enTriar,
  enEditarText,
  onDescripcio,
  onPublicar,
}) {
  const [frasesLocal, setFrasesLocal] = useState(frases)
  const [activa, setActiva] = useState(0)
  const [editant, setEditant] = useState(null)
  const [historial, setHistorial] = useState([])
  const [signeActiu, setSigneActiu] = useState(() => {
    const frase = frases.find((f) => f.signes?.some((s) => s.alternatives?.length))
    return frase?.signes?.find((s) => s.alternatives?.length)?.id ?? null
  })
  const videoRef = useRef(null)

  const fraseActiva = frasesLocal[activa] || null
  const perRevisar = frasesLocal.reduce(
    (total, frase) => total + (frase.signes || []).filter((s) => s.alternatives?.length).length,
    0,
  )
  let signeObj = null
  for (const frase of frasesLocal) {
    const trobat = (frase.signes || []).find((s) => s.id === signeActiu)
    if (trobat) {
      signeObj = trobat
      break
    }
  }

  const selecciona = (index) => {
    setActiva(index)
    setEditant(null)
    const frase = frasesLocal[index]
    if (videoRef.current && frase?.iniciSegons != null) {
      videoRef.current.currentTime = Number(frase.iniciSegons)
    }
  }

  const iniciaEdicio = (index) => {
    setHistorial((anterior) => [...anterior, frasesLocal])
    setActiva(index)
    setEditant(index)
  }

  const canviaText = (index, text) => {
    setFrasesLocal((anterior) => anterior.map((frase, i) => (
      i === index ? { ...frase, text } : frase
    )))
  }

  const desaText = (index) => {
    setEditant(null)
    const frase = frasesLocal[index]
    if (frase) enEditarText?.(frase.id, frase.text)
  }

  const tria = (glosa) => {
    if (!signeObj) return
    setHistorial((anterior) => [...anterior, frasesLocal])
    setFrasesLocal((anterior) => anterior.map((frase) => ({
      ...frase,
      signes: (frase.signes || []).map((signe) => (
        signe.id === signeObj.id
          ? { ...signe, glosa, alternatives: undefined, revisar: false }
          : signe
      )),
    })))
    enTriar?.(signeObj.id, glosa)
    setSigneActiu(null)
  }

  const desfer = () => {
    if (!historial.length) return
    setFrasesLocal(historial[historial.length - 1])
    setHistorial(historial.slice(0, -1))
  }

  const escolta = () => {
    if (!videoRef.current || !fraseActiva) return
    videoRef.current.currentTime = Number(fraseActiva.iniciSegons) || 0
    videoRef.current.play?.()
  }

  return (
    <section className="editor-subtitols editor-subtitols--signa" aria-label="Editor de signes">
      <div className="editor-subtitols__esquerra">
        <div className="editor-subtitols__video">
          {videoUrl ? (
            <video ref={videoRef} src={videoUrl} controls playsInline />
          ) : (
            <div className="editor-subtitols__buit">No hi ha cap vídeo per previsualitzar.</div>
          )}
          {fraseActiva && <p className="editor-subtitols__subtitol">{fraseActiva.text}</p>}
        </div>

        <p className="editor-subtitols__arriba">
          Aquesta frase arriba així · {fraseActiva?.inici || '00:00'}
        </p>

        <div className="editor-subtitols__targeta editor-subtitols__targeta--subtitols">
          <span className="editor-subtitols__etiqueta">Subtítols per a persones sordes</span>
          <p>{fraseActiva?.text || '—'}</p>
        </div>

        <div className="editor-subtitols__mini">
          <div className="editor-subtitols__targeta editor-subtitols__targeta--veu">
            <span className="editor-subtitols__etiqueta">Veu central · 1</span>
            <OnaVeu />
            <Button className="editor-subtitols__escolta" onPress={escolta}>
              ▶ Escolta-la
            </Button>
          </div>
          <div className="editor-subtitols__targeta editor-subtitols__targeta--facil">
            <span className="editor-subtitols__etiqueta">Lectura fàcil</span>
            <p>{fraseActiva?.text || '—'}</p>
            <span className="editor-subtitols__revisat">✓ Revisat</span>
          </div>
        </div>
      </div>

      <div className="editor-subtitols__dreta">
        <header className="editor-subtitols__cap">
          <h2>Signes</h2>
          <span className="editor-subtitols__comptador">
            ! {perRevisar} per revisar · Següent N
          </span>
          <span className="editor-subtitols__espai" />
          <Button className="editor-subtitols__enllac" onPress={desfer} isDisabled={!historial.length}>
            ↶ Desfés
          </Button>
          {onDescripcio && (
            <Button className="editor-subtitols__enllac" onPress={onDescripcio}>
              + Descripció
            </Button>
          )}
        </header>

        <ol className="editor-subtitols__llista">
          {frasesLocal.map((frase, index) => (
            <li
              key={frase.id ?? index}
              className={`editor-subtitols__fila ${index === activa ? 'editor-subtitols__fila--activa' : ''}`}
            >
              <span className="editor-subtitols__temps">
                {frase.inici || formataTemp(frase.iniciSegons)}
              </span>
              <div className="editor-subtitols__cos">
                {editant === index ? (
                  <TextField
                    className="editor-subtitols__camp"
                    aria-label={`Text de la frase ${index + 1}`}
                  >
                    <Input
                      className="editor-subtitols__input"
                      autoFocus
                      value={frase.text || ''}
                      onChange={(text) => canviaText(index, text)}
                      onBlur={() => desaText(index)}
                      onKeyDown={(event) => {
                        if (event.key === 'Enter') {
                          event.preventDefault()
                          desaText(index)
                        }
                      }}
                    />
                  </TextField>
                ) : (
                  <Button className="editor-subtitols__text" onPress={() => selecciona(index)}>
                    {frase.text || 'Escriu el text'}
                  </Button>
                )}
                <div className="editor-signes__xips" aria-label="Signes reconeguts">
                  {(frase.signes || []).map((signe) => (
                    <Button
                      key={signe.id}
                      className={`editor-signes__xip${
                        signe.alternatives?.length ? ' editor-signes__xip--dubte' : ''
                      }`}
                      onPress={() => {
                        if (signe.alternatives?.length) {
                          setSigneActiu(signe.id)
                          selecciona(index)
                        }
                      }}
                      aria-pressed={signeActiu === signe.id}
                    >
                      {signe.glosa}
                      {signe.alternatives?.length ? ' ?' : ''}
                    </Button>
                  ))}
                </div>
              </div>
              {index === activa && editant !== index && (
                <div className="editor-subtitols__accions-fila">
                  <Button
                    className="editor-subtitols__edita"
                    onPress={() => iniciaEdicio(index)}
                  >
                    ✎ Edita · Enter
                  </Button>
                </div>
              )}
            </li>
          ))}
        </ol>

        {signeObj?.alternatives?.length > 0 && (
          <div className="editor-signes__dubte" role="group" aria-label="Quin signe és">
            <strong>Quin signe és? · {fraseActiva?.inici}</strong>
            <p>No n’estem segurs. Mira el fragment i tria’n un, o escriu-lo tu.</p>
            <div className="editor-signes__opcions">
              {signeObj.alternatives.map((alternativa, index) => (
                <Button
                  key={alternativa.glosa}
                  className={`editor-signes__opcio${
                    index === 0 ? ' editor-signes__opcio--primera' : ''
                  }`}
                  onPress={() => tria(alternativa.glosa)}
                >
                  <span className="editor-signes__miniatura" aria-hidden="true">▶</span>
                  <span className="editor-signes__opcio-cos">
                    <strong>{alternativa.glosa}</strong>
                    <span>
                      {Math.round((alternativa.confianca || 0) * 100)}%
                      {index === 0 ? ' · la més probable' : ''}
                    </span>
                  </span>
                </Button>
              ))}
              <Button
                className="editor-signes__opcio editor-signes__opcio--altre"
                onPress={() => tria('ALTRES')}
              >
                ✎ No és cap d’aquests
              </Button>
            </div>
          </div>
        )}

        <div className="editor-subtitols__partitura">
          <div className="editor-subtitols__partitura-cap">
            <strong>Partitura</strong>
            <span>Les tres versions, frase a frase. Toca una peça per saltar-hi.</span>
          </div>
          {[
            ['subtitols', 'Subtítols'],
            ['veu', 'Veu'],
            ['facil', 'Fàcil'],
          ].map(([canal, etiqueta]) => (
            <div className="editor-subtitols__pista" key={canal}>
              <span className="editor-subtitols__pista-nom">{etiqueta}</span>
              <div className="editor-subtitols__peces">
                {frasesLocal.map((frase, index) => (
                  <button
                    key={frase.id ?? index}
                    type="button"
                    className={`editor-subtitols__peca editor-subtitols__peca--${canal}${
                      index === activa ? ' editor-subtitols__peca--activa' : ''
                    }${
                      (frase.signes || []).some((s) => s.alternatives?.length)
                        ? ' editor-subtitols__peca--dubte'
                        : ''
                    }`}
                    style={{ flexGrow: 1 }}
                    onClick={() => selecciona(index)}
                    aria-label={`${etiqueta} a ${frase.inici}`}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>

        <div className="editor-subtitols__accions">
          <span className="editor-subtitols__estat">Les tries es desen a mesura que les fas.</span>
          <Button
            className="editor-subtitols__boto editor-subtitols__boto--primer"
            onPress={onPublicar}
          >
            Continua a publicar
          </Button>
        </div>
      </div>
    </section>
  )
}

export default EditorSignes
