/* Zona de pujada d'àudio/vídeo adaptada a react-aria-components.
   Accessible amb file input i buttons per a lectors de pantalla. */

import { useRef, useState } from 'react'
import { Button } from 'react-aria-components'
import BotoPrincipal from '../BotoPrincipal/BotoPrincipal'
import './ParlaPujada.css'

/**
 * Zona de pujada d'arxius per al mode Parla amb react-aria.
 * @param {Object} props
 * @param {Function} [props.enTriaFitxer] — Callback quan es tria un fitxer
 * @param {Function} [props.enGrava] — Callback per iniciar gravació
 */
function ParlaPujada({ enTriaFitxer, enGrava }) {
  const [fitxer, setFitxer] = useState(null)
  const [errorFitxer, setErrorFitxer] = useState(null)
  const [arrossegant, setArrossegant] = useState(false)
  const entradaFitxerRef = useRef(null)

  const gestionaFitxer = (fitxerNou) => {
    if (!fitxerNou) return
    const teFormatMultimedia = fitxerNou.type.startsWith('video/')
      || fitxerNou.type.startsWith('audio/')
      || /\.(mp4|mov|webm|mp3|wav|m4a|ogg|m4v)$/i.test(fitxerNou.name)
    if (!teFormatMultimedia) {
      setFitxer(null)
      setErrorFitxer('Tria un fitxer d’àudio o vídeo compatible.')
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
      className={`parla-pujada ${arrossegant ? 'parla-pujada--arrossegant' : ''}`}
      onDragOver={(esdeveniment) => { esdeveniment.preventDefault(); setArrossegant(true) }}
      onDragLeave={() => setArrossegant(false)}
      onDrop={(esdeveniment) => {
        esdeveniment.preventDefault()
        setArrossegant(false)
        gestionaFitxer(esdeveniment.dataTransfer.files[0])
      }}
    >
      {/* Cercle central decoratiu */}
      <div className="parla-pujada__circ" aria-hidden="true">
        <span className="parla-pujada__circ--icona">🎙</span>
      </div>

      {/* Text "Arrossega aquí" */}
      <h2 className="parla-pujada__titol">Arrossega el vídeo o l'àudio aquí</h2>

      {/* Text "o bé" */}
      <p className="parla-pujada__o">o bé</p>

      {/* Botons */}
      <div className="parla-pujada__accions">
        <Button
          className="boto boto--principal boto--normal"
          onPress={() => entradaFitxerRef.current?.click()}
          aria-label="Tria un fitxer d'àudio o vídeo"
        >
          Tria un fitxer
        </Button>
        <input
          ref={entradaFitxerRef}
          type="file"
          accept="video/mp4,video/quicktime,video/webm,audio/mpeg,audio/wav,audio/webm,audio/mp4,audio/ogg,.m4a,.m4v"
          className="parla-pujada__input-amagat"
          onChange={gestionaCanviaFitxer}
          aria-label="Fitxer d’àudio o vídeo"
        />
        <BotoPrincipal
          variant="secundari"
          etiqueta="Grava amb la càmera"
          enPremer={enGrava}
        />
      </div>

      {/* Nota legal */}
      <p className="parla-pujada__nota">
        MP4, MOV, WebM, MP3 o WAV · Les gravacions directes duren fins a 3 minuts.
      </p>
      {fitxer && <p role="status">Fitxer seleccionat: {fitxer.name}</p>}
      {errorFitxer && <p role="alert">{errorFitxer}</p>}
      <p className="sr-only" role="status" aria-live="polite">Arrossega un fitxer d’àudio o vídeo a aquesta zona per pujar-lo.</p>
    </div>
  )
}

export default ParlaPujada
