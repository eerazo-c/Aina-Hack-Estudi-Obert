/* Pantalla de gravació amb la càmera, adaptada a react-aria-components.
   Accessible amb controls de vídeo per a lectors de pantalla. */

import { useState, useCallback, useRef } from 'react'
import { Button } from 'react-aria-components'
import './ParlaGravacio.css'

/**
 * Pantalla de gravació amb la càmera per al mode Parla.
 * @param {Object} props
 * @param {Function} [props.enEnvia] — Callback quan s'envia la gravació
 * @param {Function} [props.enTorna] — Callback per tornar enrere
 */
function ParlaGravacio({ enEnvia, enTorna }) {
  const [enregistrant, setEnregistrant] = useState(false)
  const [temporitzador, setTemporitzador] = useState(0)
  const [gravacio, setGravacio] = useState(null)
  const intervalRef = useRef(null)
  const mediaRecorderRef = useRef(null)
  const streamRef = useRef(null)

  // Atura la gravació (es declara abans d'usar-se al temporitzador)
  const gestionaAtura = useCallback(() => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop()
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop())
    }
    setEnregistrant(false)
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
    }
  }, [])

  // Inicia la gravació
  const gestionaInicia = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true })
      streamRef.current = stream
      const mediaRecorder = new MediaRecorder(stream)
      mediaRecorderRef.current = mediaRecorder

      const chunks = []
      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunks.push(e.data)
      }
      mediaRecorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'video/webm' })
        setGravacio(blob)
      }

      mediaRecorder.start()
      setEnregistrant(true)

      // Temporitzador
      intervalRef.current = setInterval(() => {
        setTemporitzador((t) => {
          if (t >= 180) {
            // màxim 3 minuts
            gestionaAtura()
            return 180
          }
          return t + 1
        })
      }, 1000)
    } catch (err) {
      console.error('Error accedint a la càmera:', err)
      // No implementat: mostrar error
    }
  }, [gestionaAtura])

  // Envia la gravació
  const gestionaEnvia = useCallback(() => {
    if (gravacio && enEnvia) {
      enEnvia(gravacio)
    }
  }, [gravacio, enEnvia])

  // Torna enrere
  const gestionaTorna = useCallback(() => {
    if (intervalRef.current) clearInterval(intervalRef.current)
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop())
    }
    if (enTorna) enTorna()
  }, [enTorna])

  // Formata el temporitzador (MM:SS)
  const formataTemp = (segons) => {
    const mm = String(Math.floor(segons / 60)).padStart(2, '0')
    const ss = String(segons % 60).padStart(2, '0')
    return `${mm}:${ss}`
  }

  return (
    <div className="parla-gravacio">
      {/* Preview de la càmera / gravació */}
      <div className="parla-gravacio__video">
        {enregistrant ? (
          <video
            ref={(el) => {
              if (el && streamRef.current) {
                el.srcObject = streamRef.current
                el.play()
              }
            }}
            autoPlay
            muted
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        ) : gravacio ? (
          <video
            controls
            src={URL.createObjectURL(gravacio)}
            style={{ width: '100%', height: '100%', objectFit: 'contain' }}
          />
        ) : (
          <div className="parla-gravacio__video--placeholder">
            <span className="parla-gravacio__video--icona">🎬</span>
            <span>La teva imatge apareixerà aquí</span>
          </div>
        )}
      </div>

      {/* Temporitzador */}
      {(enregistrant || gravacio) && (
        <div className="parla-gravacio__temporitzador" aria-live="polite">
          {formataTemp(temporitzador)}
        </div>
      )}

      {/* Controls */}
      <div className="parla-gravacio__controls" role="toolbar" aria-label="Controls de gravació">
        {!enregistrant && !gravacio && (
          <Button
            className="parla-gravacio__control parla-gravacio__control--enregistra"
            onPress={gestionaInicia}
            aria-label="Inicia la gravació"
          >
            {'●'}
          </Button>
        )}
        {enregistrant && (
          <>
            <Button
              className="parla-gravacio__control"
              onPress={gestionaTorna}
              aria-label="Atura i torna"
            >
              ⏹
            </Button>
            <Button
              className="parla-gravacio__control parla-gravacio__control--enregistra"
              onPress={gestionaAtura}
              aria-label="Atura la gravació"
            >
              ■
            </Button>
          </>
        )}
        {gravacio && (
          <>
            <Button
              className="parla-gravacio__control"
              onPress={gestionaTorna}
              aria-label="Torna a gravar"
            >
              ↺
            </Button>
            <Button
              className="parla-gravacio__control parla-gravacio__control--enregistra"
              onPress={gestionaEnvia}
              aria-label="Envia la gravació"
            >
              →
            </Button>
          </>
        )}
      </div>

      {/* Nota */}
      <p className="parla-gravacio__nota">
        Màxim 3 minuts. Quan aturis la gravació, la podràs veure abans d'enviar-la. Els subtítols en directe són només una prova: els bons els fem després.
      </p>
    </div>
  )
}

export default ParlaGravacio