/* Editor de subtítols del mode Parla: previsualització, marques, edició i desat. */

import { useCallback, useEffect, useRef, useState } from 'react'
import { Button, TextField, TextArea } from 'react-aria-components'
import './ParlaEditor.css'

function ParlaEditor({ frases = [], urlVideo, urlAudio, desant = false, onDesa, onPublicar }) {
  const [frasesLocal, setFrasesLocal] = useState(frases)
  const [fraseActiva, setFraseActiva] = useState(0)
  const [canvisPendents, setCanvisPendents] = useState(false)
  const [quantitatHistorial, setQuantitatHistorial] = useState(0)
  const [errorDesat, setErrorDesat] = useState(null)
  const historialRef = useRef([])
  const reproductorRef = useRef(null)
  const reproductorAudioRef = useRef(null)

  const desfer = useCallback(() => {
    const anterior = historialRef.current.pop()
    if (!anterior) return
    setQuantitatHistorial(historialRef.current.length)
    setFrasesLocal(anterior)
    setCanvisPendents(true)
  }, [])

  useEffect(() => {
    function gestionaTecla(esdeveniment) {
      const esCampText = ['INPUT', 'TEXTAREA'].includes(esdeveniment.target.tagName)
      if ((esdeveniment.ctrlKey || esdeveniment.metaKey) && esdeveniment.key.toLowerCase() === 'z') {
        esdeveniment.preventDefault()
        desfer()
      } else if (!esCampText && !esdeveniment.ctrlKey && !esdeveniment.metaKey && !esdeveniment.altKey) {
        if (esdeveniment.key.toLowerCase() === 'n') setFraseActiva(index => Math.min(index + 1, frasesLocal.length - 1))
        if (esdeveniment.key.toLowerCase() === 'p') setFraseActiva(index => Math.max(index - 1, 0))
      }
    }
    window.addEventListener('keydown', gestionaTecla)
    return () => window.removeEventListener('keydown', gestionaTecla)
  }, [desfer, frasesLocal.length])

  function gestionaCanviaText(id, text) {
    historialRef.current = [...historialRef.current.slice(-49), frasesLocal]
    setQuantitatHistorial(historialRef.current.length)
    setFrasesLocal(actuals => actuals.map(frase => frase.id === id ? { ...frase, text } : frase))
    setCanvisPendents(true)
    setErrorDesat(null)
  }

  function gestionaSeleccionaFrase(index, inici) {
    setFraseActiva(index)
    const reproductor = reproductorRef.current || reproductorAudioRef.current
    if (reproductor && Number.isFinite(Number(inici))) {
      reproductor.currentTime = Number(inici)
    }
  }

  async function gestionaDesa() {
    setErrorDesat(null)
    try {
      const resultat = await onDesa?.(frasesLocal)
      if (resultat === false) throw new Error('No s’han pogut desar els canvis.')
      setCanvisPendents(false)
      return true
    } catch (error) {
      setErrorDesat(error.message)
      return false
    }
  }

  async function gestionaPublica() {
    if (canvisPendents) {
      const desat = await gestionaDesa()
      if (!desat) return
    }
    onPublicar?.(frasesLocal)
  }

  function formataTemp(segons) {
    const minuts = Math.floor(segons / 60).toString().padStart(2, '0')
    const restant = Math.floor(segons % 60).toString().padStart(2, '0')
    return `${minuts}:${restant}`
  }

  return (
    <section className="parla-editor" aria-label="Editor de subtítols">
      <div className="parla-editor__previsualitzacio">
        {urlVideo ? (
          <video ref={reproductorRef} className="parla-editor__video" src={urlVideo} controls playsInline />
        ) : urlAudio ? (
          <div className="parla-editor__audio">
            <p>Àudio original</p>
            <audio ref={reproductorAudioRef} src={urlAudio} controls aria-label="Àudio original" />
          </div>
        ) : (
          <div className="parla-editor__video parla-editor__video--placeholder">
            No hi ha vídeo per previsualitzar. Pots escoltar l’àudio al fitxer original.
          </div>
        )}
        <p className="parla-editor__tecles"><strong>Dreceres:</strong> N = següent, P = anterior, Ctrl+Z = desfer.</p>
      </div>

      <div className="parla-editor__partitura">
        <h2 className="parla-editor__partitura__cap">Subtítols ({frasesLocal.length})</h2>
        <ul className="parla-editor__llegenda" aria-label="Significat dels marcadors">
          <li><span className="parla-editor__punt parla-editor__punt--dubte" /> Cal revisar</li>
          <li><span className="parla-editor__punt parla-editor__punt--net" /> Sense avís</li>
        </ul>
        {frasesLocal.length === 0 && <p>No s’han trobat segments de subtítols.</p>}
        {frasesLocal.map((frase, index) => (
          <article
            key={frase.id ?? index}
            className={`parla-editor__frase ${index === fraseActiva ? 'parla-editor__frase--activa' : ''}`}
          >
            <Button
              className="parla-editor__frase__cap"
              onPress={() => gestionaSeleccionaFrase(index, frase.inici)}
              aria-current={index === fraseActiva ? 'true' : undefined}
            >
              <span className={`parla-editor__punt ${frase.dubte ? 'parla-editor__punt--dubte' : 'parla-editor__punt--net'}`} />
              <span>{formataTemp(Number(frase.inici) || 0)} · {formataTemp(Number(frase.fi) || 0)}</span>
              {frase.dubte && <span className="parla-editor__frase__avis">Revisa aquest fragment</span>}
            </Button>
            <TextField className="parla-editor__camp" aria-label={`Subtítol ${index + 1}`}>
              <TextArea
                value={frase.text || ''}
                onChange={text => gestionaCanviaText(frase.id, text)}
                rows={2}
              />
            </TextField>
          </article>
        ))}

        {errorDesat && <p className="parla-editor__error" role="alert">{errorDesat}</p>}
        <p className="parla-editor__estat" role="status" aria-live="polite">
          {desant ? 'Desant…' : canvisPendents ? 'Canvis pendents de desar' : 'Desat'}
        </p>
        <div className="parla-editor__accions">
          <Button onPress={desfer} isDisabled={!quantitatHistorial}>Desfés</Button>
          <Button onPress={gestionaDesa} isDisabled={desant || !canvisPendents}>Desa els canvis</Button>
          <Button onPress={gestionaPublica} isDisabled={desant}>Continua a exportar</Button>
        </div>
      </div>
    </section>
  )
}

export default ParlaEditor
