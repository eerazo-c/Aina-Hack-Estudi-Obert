/* Gravació de càmera per a Parla i Signa.
   Previsualització 4:3, xip de gravació, subtítols i controls de text. */

import { useCallback, useEffect, useRef, useState } from 'react'
import { Button } from 'react-aria-components'
import './CapturaGravacio.css'

const MAXIM_SEGONS = 180

function formataTemp(segons) {
  const mm = String(Math.floor(segons / 60)).padStart(2, '0')
  const ss = String(segons % 60).padStart(2, '0')
  return `${mm}:${ss}`
}

/**
 * Gravació amb la càmera.
 * @param {Object} props
 * @param {'parla'|'signa'} [props.mode='parla'] — Color del mode
 * @param {Function} [props.enEnvia] — Callback amb el blob gravat
 * @param {Function} [props.enTorna] — Callback per tornar enrere
 */
function CapturaGravacio({ mode = 'parla', enEnvia, enTorna }) {
  const [enregistrant, setEnregistrant] = useState(false)
  const [pausat, setPausat] = useState(false)
  const [temporitzador, setTemporitzador] = useState(0)
  const [gravacio, setGravacio] = useState(null)
  const [urlGravacio, setUrlGravacio] = useState(null)
  const [error, setError] = useState(null)
  const intervalRef = useRef(null)
  const tempsRef = useRef(0)
  const mediaRecorderRef = useRef(null)
  const streamRef = useRef(null)
  const pausatRef = useRef(false)

  useEffect(() => () => {
    if (urlGravacio) URL.revokeObjectURL(urlGravacio)
  }, [urlGravacio])

  useEffect(() => () => {
    if (intervalRef.current) clearInterval(intervalRef.current)
    streamRef.current?.getTracks().forEach((pista) => pista.stop())
  }, [])

  const aturaComptador = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
  }, [])

  const iniciaComptador = useCallback(() => {
    aturaComptador()
    intervalRef.current = setInterval(() => {
      if (pausatRef.current) return
      tempsRef.current += 1
      setTemporitzador(Math.min(tempsRef.current, MAXIM_SEGONS))
    }, 1000)
  }, [aturaComptador])

  const gestionaAtura = useCallback(() => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop()
    }
    streamRef.current?.getTracks().forEach((pista) => pista.stop())
    setEnregistrant(false)
    setPausat(false)
    pausatRef.current = false
    aturaComptador()
  }, [aturaComptador])

  const gestionaInicia = useCallback(async () => {
    try {
      setError(null)
      setTemporitzador(0)
      tempsRef.current = 0
      setUrlGravacio(null)
      setGravacio(null)
      if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
        throw new Error('Aquest navegador no permet enregistrar des de la càmera.')
      }
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true })
      streamRef.current = stream
      const mediaRecorder = new MediaRecorder(stream)
      mediaRecorderRef.current = mediaRecorder

      const chunks = []
      mediaRecorder.ondataavailable = (esdeveniment) => {
        if (esdeveniment.data.size > 0) chunks.push(esdeveniment.data)
      }
      mediaRecorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'video/webm' })
        setGravacio(blob)
        setUrlGravacio(URL.createObjectURL(blob))
      }

      mediaRecorder.start()
      setEnregistrant(true)
      setPausat(false)
      pausatRef.current = false
      iniciaComptador()
    } catch (err) {
      setError(err.message || 'No s’ha pogut accedir a la càmera. Comprova’n els permisos.')
    }
  }, [iniciaComptador])

  const gestionaPausa = useCallback(() => {
    const mitjans = mediaRecorderRef.current
    if (!mitjans) return
    if (mitjans.state === 'recording') {
      mitjans.pause()
      setPausat(true)
      pausatRef.current = true
    } else if (mitjans.state === 'paused') {
      mitjans.resume()
      setPausat(false)
      pausatRef.current = false
    }
  }, [])

  const gestionaTorna = useCallback(() => {
    gestionaAtura()
    setGravacio(null)
    setUrlGravacio(null)
    setTemporitzador(0)
    tempsRef.current = 0
    enTorna?.()
  }, [enTorna, gestionaAtura])

  const gestionaEnvia = useCallback(() => {
    if (gravacio) enEnvia?.(gravacio)
  }, [gravacio, enEnvia])

  return (
    <div className={`captura-gravacio captura-gravacio--${mode}`}>
      <div className="captura-gravacio__marc">
        <div className="captura-gravacio__video">
          {enregistrant ? (
            <video
              ref={(element) => {
                if (element && streamRef.current) {
                  element.srcObject = streamRef.current
                  element.play()
                }
              }}
              autoPlay
              muted
              playsInline
            />
          ) : gravacio ? (
            <video controls src={urlGravacio || undefined} playsInline />
          ) : (
            <div className="captura-gravacio__buit">
              <span aria-hidden="true">📷</span>
              <span>La teva imatge apareixerà aquí</span>
            </div>
          )}
        </div>

        {(enregistrant || gravacio) && (
          <div className="captura-gravacio__xip" aria-live="polite">
            <span className="captura-gravacio__punt" aria-hidden="true" />
            {enregistrant ? (pausat ? 'En pausa' : 'Gravant') : 'Gravació'}{' '}
            {formataTemp(temporitzador)} / 03:00
          </div>
        )}

        {enregistrant && (
          <div className="captura-gravacio__subtitols" aria-hidden="true">
            Els subtítols apareixeran després de processar el vídeo.
          </div>
        )}
      </div>

      <div className="captura-gravacio__controls" role="toolbar" aria-label="Controls de gravació">
        {!enregistrant && !gravacio && (
          <Button
            className="captura-gravacio__boto captura-gravacio__boto--primer"
            onPress={gestionaInicia}
          >
            Comença a gravar
          </Button>
        )}
        {enregistrant && (
          <>
            <Button
              className="captura-gravacio__boto captura-gravacio__boto--segon"
              onPress={gestionaPausa}
            >
              {pausat ? 'Reprèn' : 'Pausa'}
            </Button>
            <Button
              className="captura-gravacio__boto captura-gravacio__boto--primer"
              onPress={gestionaAtura}
            >
              Atura i continua
            </Button>
            <Button
              className="captura-gravacio__boto captura-gravacio__boto--segon"
              onPress={gestionaTorna}
            >
              Torna a començar
            </Button>
          </>
        )}
        {gravacio && (
          <>
            <Button
              className="captura-gravacio__boto captura-gravacio__boto--segon"
              onPress={gestionaTorna}
            >
              Torna a començar
            </Button>
            <Button
              className="captura-gravacio__boto captura-gravacio__boto--primer"
              onPress={gestionaEnvia}
            >
              Envia la gravació
            </Button>
          </>
        )}
      </div>

      {error && <p className="captura-gravacio__error" role="alert">{error}</p>}

      <p className="captura-gravacio__nota">
        Màxim 3 minuts. Quan aturis la gravació, la podràs veure abans d’enviar-la.
        Els subtítols en directe són una prova: els bons els fem després.
      </p>
    </div>
  )
}

export default CapturaGravacio
