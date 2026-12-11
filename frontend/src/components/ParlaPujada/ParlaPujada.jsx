/* Zona de pujada d'àudio/vídeo adaptada a react-aria-components.
   Accessible amb file input i buttons per a lectors de pantalla. */

import { useState } from 'react'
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

  const gestionaCanviaFitxer = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      const fitxer = e.target.files[0]
      setFitxer(fitxer)
      enTriaFitxer?.(fitxer)
    }
  }

  return (
    <div className="parla-pujada">
      {/* Cercle central decoratiu */}
      <div className="parla-pujada__circ" aria-hidden="true">
        <span className="parla-pujada__circ--icona">🎙</span>
      </div>

      {/* Text "Arrossega aquí" */}
      <h2 className="parla-pujada__titol">Arrossega el vídeo aquí</h2>

      {/* Text "o bé" */}
      <p className="parla-pujada__o">o bé</p>

      {/* Botons */}
      <div className="parla-pujada__accions">
        <label className="parla-pujada__fitxer-label">
          <Button
            className="boto boto--principal boto--normal"
            aria-label="Tria un fitxer d'àudio o vídeo"
          >
            Tria un fitxer
          </Button>
          <input
            type="file"
            accept="video/mp4,video/quicktime,video/webm,audio/mpeg,audio/wav,audio/webm"
            className="parla-pujada__input-amagat"
            onChange={gestionaCanviaFitxer}
          />
        </label>
        <BotoPrincipal
          variant="secundari"
          etiqueta="Grava amb la càmera"
          enPremer={enGrava}
        />
      </div>

      {/* Nota legal */}
      <p className="parla-pujada__nota">
        Màxim 3 minuts · MP4, MOV o WebM · Ho desem 30 dies i després s'esborra.
      </p>
    </div>
  )
}

export default ParlaPujada