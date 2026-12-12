/* Zona de pujada d'àudio/vídeo adaptada a react-aria-components.
   Accessible amb file input i buttons per a lectors de pantalla. */

import { useRef, useState } from 'react'
import { Button } from 'react-aria-components'
import './ParlaPujada.css'

const NOTES = {
  parla:
    'Màxim 3 minuts · MP4, MOV o WebM · Ho desem 30 dies i després s\'esborra.',
  signa:
    'Màxim 3 minuts · MP4, MOV o WebM · Es tracta de la teva cara i les teves mans. Ho desem 30 dies i després s\'esborra.',
}

/* Icona de pujar un fitxer. */
function IconaPujada() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M12 16V4" />
      <path d="m7 9 5-5 5 5" />
      <path d="M4 16v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" />
    </svg>
  )
}

/**
 * Zona de pujada d'arxius per al mode Parla amb react-aria.
 * @param {Object} props
 * @param {Function} [props.enTriaFitxer] — Callback quan es tria un fitxer
 * @param {Function} [props.enGrava] — Callback per iniciar gravació
 */
function ParlaPujada({ mode = 'parla', enTriaFitxer, enGrava }) {
  const [fitxer, setFitxer] = useState(null)
  const [errorFitxer, setErrorFitxer] = useState(null)
  const [arrossegant, setArrossegant] = useState(false)
  const entradaFitxerRef = useRef(null)

  const gestionaFitxer = (fitxerNou) => {
    if (!fitxerNou) return
    const esVideo = fitxerNou.type.startsWith('video/')
      || /\.(mp4|mov|webm|m4v)$/i.test(fitxerNou.name)
    const esAudio = fitxerNou.type.startsWith('audio/')
      || /\.(mp3|wav|m4a|ogg)$/i.test(fitxerNou.name)
    if (!esVideo && !(mode === 'parla' && esAudio)) {
      setFitxer(null)
      setErrorFitxer(
        mode === 'signa'
          ? 'Tria un vídeo compatible (MP4, MOV o WebM).'
          : 'Tria un fitxer d’àudio o vídeo compatible.',
      )
      return
    }
    setErrorFitxer(null)
    setFitxer(fitxerNou)
    enTriaFitxer?.(fitxerNou)
  }

  const gestionaCanviaFitxer = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      gestionaFitxer(e.target.files[0])
    }
  }

  return (
    <div
      className={`parla-pujada parla-pujada--${mode} ${arrossegant ? 'parla-pujada--arrossegant' : ''}`}
      onDragOver={(esdeveniment) => { esdeveniment.preventDefault(); setArrossegant(true) }}
      onDragLeave={() => setArrossegant(false)}
      onDrop={(esdeveniment) => {
        esdeveniment.preventDefault()
        setArrossegant(false)
        gestionaFitxer(esdeveniment.dataTransfer.files[0])
      }}
    >
      <div className="parla-pujada__circ" aria-hidden="true">
        <IconaPujada />
      </div>

      <h2 className="parla-pujada__titol">Arrossega el vídeo aquí</h2>
      <p className="parla-pujada__o">o bé</p>

      <div className="parla-pujada__accions">
        <Button
          className="parla-pujada__boto parla-pujada__boto--primer"
          onPress={() => entradaFitxerRef.current?.click()}
          aria-label="Tria un fitxer d'àudio o vídeo"
        >
          Tria un fitxer
        </Button>
        <input
          ref={entradaFitxerRef}
          type="file"
          accept={
            mode === 'signa'
              ? 'video/mp4,video/quicktime,video/webm,.m4v'
              : 'video/mp4,video/quicktime,video/webm,audio/mpeg,audio/wav,audio/webm,audio/mp4,audio/ogg,.m4a,.m4v'
          }
          className="parla-pujada__input-amagat"
          onChange={gestionaCanviaFitxer}
          aria-label="Fitxer d’àudio o vídeo"
        />
        <Button
          className="parla-pujada__boto parla-pujada__boto--segon"
          onPress={enGrava}
        >
          Grava amb la càmera
        </Button>
      </div>

      <p className="parla-pujada__nota">{NOTES[mode] || NOTES.parla}</p>
      {fitxer && (
        <p className="sr-only" role="status">
          Fitxer seleccionat: {fitxer.name}
        </p>
      )}
      {errorFitxer && (
        <p className="parla-pujada__error" role="alert">
          {errorFitxer}
        </p>
      )}
      <p className="sr-only" role="status" aria-live="polite">
        Arrossega un fitxer d’àudio o vídeo a aquesta zona per pujar-lo.
      </p>
    </div>
  )
}

export default ParlaPujada
