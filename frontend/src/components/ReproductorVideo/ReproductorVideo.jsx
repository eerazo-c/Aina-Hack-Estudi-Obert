/* Reproductor de vídeo de la Pàgina Oberta (17:77 + 150:1555 del Figma).
   Vídeo amb subtítol incrustat + controls (pausa, volum, velocitat).
   Pensat per a mòbil: és la vista pública que veu qui mira el contingut. */

import { useEffect, useRef, useState } from 'react'
import { Button } from 'react-aria-components'
import './ReproductorVideo.css'

/* Icona de pausa */
function IconaPausa() {
  return (
    <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
      <rect x="5" y="4" width="3.5" height="12" rx="1" />
      <rect x="11.5" y="4" width="3.5" height="12" rx="1" />
    </svg>
  )
}

/* Icona de reproducció */
function IconaReprodueix() {
  return (
    <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
      <path d="M6 4.5v11a1 1 0 0 0 1.5.87l9-5.5a1 1 0 0 0 0-1.74l-9-5.5A1 1 0 0 0 6 4.5Z" />
    </svg>
  )
}

/**
 * Reproductor de vídeo amb subtítol i controls.
 * @param {Object} props
 * @param {string} [props.subtitul] — Text del subtítol visible (maqueta)
 * @param {string} [props.urlVideo] — Vídeo real publicat; si hi és, es reprodueix
 * @param {string} [props.urlSubtitols] — Pista VTT del vídeo publicat
 */
function ReproductorVideo({
  subtitul = 'Avui us ensenyo com fem el pa de pagès.',
  urlVideo,
  urlSubtitols,
}) {
  const [reproduint, setReproduint] = useState(false)
  const [volum, setVolum] = useState(70)
  const [velocitat, setVelocitat] = useState('1')
  const videoRef = useRef(null)

  const velocitats = ['0,75', '1', '1,25']

  useEffect(() => {
    if (videoRef.current) videoRef.current.volume = volum / 100
  }, [volum])

  useEffect(() => {
    if (videoRef.current) videoRef.current.playbackRate = Number(velocitat.replace(',', '.'))
  }, [velocitat])

  const gestionaPausa = async () => {
    const video = videoRef.current
    if (!video) {
      setReproduint((valor) => !valor)
      return
    }
    if (video.paused) {
      try {
        await video.play()
      } catch {
        // El navegador pot bloquejar la reproducció sense interacció: es queda en pausa.
        setReproduint(false)
      }
    } else {
      video.pause()
    }
  }

  return (
    <div className="reproductor">
      {/* Vídeo amb subtítol */}
      <div className="reproductor__video" role="region" aria-label="Vídeo del projecte">
        {urlVideo ? (
          <video
            ref={videoRef}
            className="reproductor__real"
            preload="metadata"
            playsInline
            crossOrigin="anonymous"
            src={urlVideo}
            onPlay={() => setReproduint(true)}
            onPause={() => setReproduint(false)}
            onEnded={() => setReproduint(false)}
          >
            {urlSubtitols ? (
              <track kind="subtitles" src={urlSubtitols} srcLang="ca" label="Català" default />
            ) : null}
            El teu navegador no pot reproduir aquest vídeo.
          </video>
        ) : (
          <>
            <div className="reproductor__placeholder" aria-hidden="true">
              <span className="reproductor__play">▶</span>
            </div>
            <p className="reproductor__subtitol">{subtitul}</p>
          </>
        )}
      </div>

      {/* Controls */}
      <div className="reproductor__controls">
        <div className="reproductor__fila">
          <Button
            className="reproductor__pausa"
            onPress={gestionaPausa}
            aria-label={reproduint ? 'Pausa' : 'Reprodueix'}
          >
            {reproduint ? <IconaPausa /> : <IconaReprodueix />}
            <span>{reproduint ? 'Pausa' : 'Reprodueix'}</span>
          </Button>

          <div className="reproductor__volum">
            <label htmlFor="volum">Volum</label>
            <input
              id="volum"
              type="range"
              min="0"
              max="100"
              value={volum}
              onChange={(e) => setVolum(Number(e.target.value))}
              className="reproductor__volum-pista"
              aria-valuetext={`${volum}%`}
            />
          </div>
        </div>

        <div className="reproductor__velocitat" role="group" aria-label="Velocitat de reproducció">
          <span className="reproductor__velocitat-label">Velocitat</span>
          {velocitats.map((v) => (
            <Button
              key={v}
              className={`reproductor__velocitat-opcio ${
                velocitat === v ? 'reproductor__velocitat-opcio--triada' : ''
              }`}
              onPress={() => setVelocitat(v)}
              aria-pressed={velocitat === v}
            >
              {v}×
            </Button>
          ))}
        </div>
      </div>
    </div>
  )
}

export default ReproductorVideo