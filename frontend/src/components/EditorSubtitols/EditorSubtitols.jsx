/* Editor de subtítols de Parla segons el Figma (04.3.4):
   vídeo + targeta de subtítols, veu i lectura fàcil a l'esquerra; frases amb
   avisos i partitura a la dreta. */

import { useCallback, useEffect, useRef, useState } from 'react'
import { Button, TextArea, TextField } from 'react-aria-components'
import './EditorSubtitols.css'

const MISSATGES_DUBTE = {
  audio_baix: 'Revisa: so baix',
  soroll: 'Revisa: soroll',
  confianca_baixa: 'Revisa: confiança baixa',
}

function formataTemp(segons) {
  const total = Math.max(0, Math.floor(Number(segons) || 0))
  const mm = String(Math.floor(total / 60)).padStart(2, '0')
  const ss = String(total % 60).padStart(2, '0')
  return `${mm}:${ss}`
}

/* Ona de so decorativa de la targeta de veu. */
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
 * Editor de subtítols.
 * @param {Object} props
 * @param {Array} props.frases — Segments { id, inici, fi, text, dubte }
 * @param {string} [props.urlVideo] — Vídeo original
 * @param {string} [props.urlAudio] — Àudio original
 * @param {string} [props.variant='central'] — Variant de la veu
 * @param {boolean} [props.desant=false]
 * @param {Function} [props.onDesa]
 * @param {Function} [props.onPublicar]
 */
function EditorSubtitols({
  frases = [],
  urlVideo,
  urlAudio,
  variant = 'central',
  desant = false,
  onDesa,
  onPublicar,
}) {
  const [frasesLocal, setFrasesLocal] = useState(frases)
  const [activa, setActiva] = useState(0)
  const [editant, setEditant] = useState(null)
  const [historial, setHistorial] = useState([])
  const [canvis, setCanvis] = useState(false)
  const [error, setError] = useState(null)
  const videoRef = useRef(null)
  const audioRef = useRef(null)

  const fraseActiva = frasesLocal[activa] || null
  const dubtes = frasesLocal
    .map((frase, index) => ({ frase, index }))
    .filter(({ frase }) => frase.dubte)
  const seguentDubte = dubtes.find(({ index }) => index > activa) || dubtes[0] || null

  const desfer = useCallback(() => {
    if (!historial.length) return
    const anterior = historial[historial.length - 1]
    setFrasesLocal(anterior)
    setHistorial(historial.slice(0, -1))
    setCanvis(true)
  }, [historial])

  const selecciona = useCallback((index) => {
    setActiva(index)
    setEditant(null)
    const mitja = videoRef.current || audioRef.current
    const inici = Number(frasesLocal[index]?.inici)
    if (mitja && Number.isFinite(inici)) mitja.currentTime = inici
  }, [frasesLocal])

  const iniciaEdicio = (index) => {
    setHistorial((anterior) => [...anterior, frasesLocal])
    setActiva(index)
    setEditant(index)
  }

  const canviaText = (index, text) => {
    setFrasesLocal((anterior) => anterior.map((frase, i) => (
      i === index ? { ...frase, text } : frase
    )))
    setCanvis(true)
    setError(null)
  }

  const acabaEdicio = () => {
    setEditant(null)
    setCanvis(true)
  }

  const escolta = () => {
    const mitja = videoRef.current || audioRef.current
    if (!mitja || !fraseActiva) return
    mitja.currentTime = Number(fraseActiva.inici) || 0
    mitja.play?.()
  }

  const desa = async () => {
    setError(null)
    try {
      const resultat = await onDesa?.(frasesLocal)
      if (resultat === false) throw new Error('No s’han pogut desar els canvis.')
      setCanvis(false)
      return true
    } catch (err) {
      setError(err.message)
      return false
    }
  }

  const publica = async () => {
    if (canvis && !(await desa())) return
    onPublicar?.(frasesLocal)
  }

  useEffect(() => {
    function gestionaTecla(esdeveniment) {
      const esCamp = ['INPUT', 'TEXTAREA'].includes(esdeveniment.target.tagName)
      if ((esdeveniment.ctrlKey || esdeveniment.metaKey) && esdeveniment.key.toLowerCase() === 'z') {
        esdeveniment.preventDefault()
        desfer()
        return
      }
      if (esCamp) return
      if (esdeveniment.key.toLowerCase() === 'n') {
        selecciona(Math.min(activa + 1, frasesLocal.length - 1))
      }
      if (esdeveniment.key.toLowerCase() === 'p') {
        selecciona(Math.max(activa - 1, 0))
      }
    }
    window.addEventListener('keydown', gestionaTecla)
    return () => window.removeEventListener('keydown', gestionaTecla)
  }, [activa, desfer, frasesLocal.length, selecciona])

  return (
    <section className="editor-subtitols" aria-label="Editor de subtítols">
      <div className="editor-subtitols__esquerra">
        <div className="editor-subtitols__video">
          {urlVideo ? (
            <video ref={videoRef} src={urlVideo} controls playsInline />
          ) : urlAudio ? (
            <div className="editor-subtitols__audio">
              <p>Àudio original</p>
              <audio ref={audioRef} src={urlAudio} controls aria-label="Àudio original" />
            </div>
          ) : (
            <div className="editor-subtitols__buit">No hi ha cap vídeo per previsualitzar.</div>
          )}
          {fraseActiva && <p className="editor-subtitols__subtitol">{fraseActiva.text}</p>}
        </div>

        <p className="editor-subtitols__arriba">
          Aquesta frase arriba així · {formataTemp(fraseActiva?.inici)}
        </p>

        <div className="editor-subtitols__targeta editor-subtitols__targeta--subtitols">
          <span className="editor-subtitols__etiqueta">Subtítols per a persones sordes</span>
          <p>{fraseActiva?.text || '—'}</p>
        </div>

        <div className="editor-subtitols__mini">
          <div className="editor-subtitols__targeta editor-subtitols__targeta--veu">
            <span className="editor-subtitols__etiqueta">Veu {variant} · 2</span>
            <OnaVeu />
            <Button className="editor-subtitols__escolta" onPress={escolta}>
              ▶ Escolta-la
            </Button>
          </div>
          <div className="editor-subtitols__targeta editor-subtitols__targeta--facil">
            <span className="editor-subtitols__etiqueta">Lectura fàcil</span>
            <p>{fraseActiva?.text || '—'}</p>
            <span className="editor-subtitols__revisat">
              {fraseActiva?.dubte ? 'Revisa' : '✓ Revisat'}
            </span>
          </div>
        </div>
      </div>

      <div className="editor-subtitols__dreta">
        <header className="editor-subtitols__cap">
          <h2>Frases</h2>
          <span className="editor-subtitols__comptador">
            ! {dubtes.length} per revisar · Següent N
          </span>
          <span className="editor-subtitols__espai" />
          <Button
            className="editor-subtitols__enllac"
            onPress={desfer}
            isDisabled={!historial.length}
          >
            ↶ Desfés
          </Button>
        </header>

        {dubtes.length > 0 && (
          <div className="editor-subtitols__avis-audiencia">
            <div>
              <strong>
                ! {dubtes.length} avís{dubtes.length === 1 ? '' : 'os'} de l’audiència ·{' '}
                {formataTemp(dubtes[0].frase.inici)}
              </strong>
              <p>«{dubtes[0].frase.text}»</p>
            </div>
            <Button
              className="editor-subtitols__enllac"
              onPress={() => selecciona(dubtes[0].index)}
            >
              Ves a la frase →
            </Button>
          </div>
        )}

        <ol className="editor-subtitols__llista">
          {frasesLocal.map((frase, index) => (
            <li
              key={frase.id ?? index}
              className={`editor-subtitols__fila ${index === activa ? 'editor-subtitols__fila--activa' : ''}`}
            >
              <span className="editor-subtitols__temps">{formataTemp(frase.inici)}</span>
              <div className="editor-subtitols__cos">
                {editant === index ? (
                  <TextField
                    className="editor-subtitols__camp"
                    aria-label={`Text de la frase ${index + 1}`}
                  >
                    <TextArea
                      autoFocus
                      value={frase.text || ''}
                      rows={2}
                      onChange={(text) => canviaText(index, text)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' && !e.shiftKey) {
                          e.preventDefault()
                          acabaEdicio()
                        }
                        if (e.key === 'Escape') {
                          e.preventDefault()
                          setEditant(null)
                        }
                      }}
                    />
                  </TextField>
                ) : (
                  <Button className="editor-subtitols__text" onPress={() => selecciona(index)}>
                    {frase.text || '—'}
                  </Button>
                )}
                {frase.dubte && (
                  <span className="editor-subtitols__avis">
                    ! {MISSATGES_DUBTE[frase.dubte] || 'Revisa aquest fragment'}
                  </span>
                )}
              </div>
              {index === activa && editant !== index && (
                <div className="editor-subtitols__accions-fila">
                  <Button
                    className="editor-subtitols__edita"
                    onPress={() => iniciaEdicio(index)}
                  >
                    ✎ Edita · Enter
                  </Button>
                  {frase.dubte && <span className="editor-subtitols__avis-pill">! 1 avís</span>}
                </div>
              )}
            </li>
          ))}
        </ol>

        {seguentDubte && (
          <p className="editor-subtitols__seguent">
            Següent avís a {formataTemp(seguentDubte.frase.inici)}
          </p>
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
                    }${frase.dubte ? ' editor-subtitols__peca--dubte' : ''}`}
                    style={{ flexGrow: Math.max(Number(frase.fi) - Number(frase.inici), 0.5) }}
                    onClick={() => selecciona(index)}
                    aria-label={`${etiqueta} a ${formataTemp(frase.inici)}`}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>

        {error && <p className="editor-subtitols__error" role="alert">{error}</p>}

        <div className="editor-subtitols__accions">
          <span className="editor-subtitols__estat" role="status" aria-live="polite">
            {desant ? 'Desant…' : canvis ? 'Canvis pendents de desar' : 'Desat'}
          </span>
          <Button
            className="editor-subtitols__boto editor-subtitols__boto--segon"
            onPress={desa}
            isDisabled={desant || !canvis}
          >
            Desa els canvis
          </Button>
          <Button
            className="editor-subtitols__boto editor-subtitols__boto--primer"
            onPress={publica}
            isDisabled={desant}
          >
            Continua a publicar
          </Button>
        </div>
      </div>
    </section>
  )
}

export default EditorSubtitols
