/* Zona de pujada d'àudio/vídeo: drag & drop + botons "Tria un fitxer" / "Grava amb la càmera". */

import { useState, useCallback } from 'react'
import BotoPrincipal from '../BotoPrincipal/BotoPrincipal'
import './ParlaPujada.css'

/**
 * Zona de pujada d'arxius per al mode Parla.
 * @param {Object} props
 * @param {Function} [props.enTriaFitxer] — Callback quan es tria un fitxer
 * @param {Function} [props.enGrava] — Callback per iniciar gravació
 */
function ParlaPujada({ enTriaFitxer, enGrava }) {
  const [arrossegant, setArrossegant] = useState(false)

  const gestionaArrossegaEntrada = useCallback(() => setArrossegant(true), [])
  const gestionaArrossegaSortida = useCallback(() => setArrossegant(false), [])
  const gestionaArrossega = useCallback((e) => {
    e.preventDefault()
    const fitxers = Array.from(e.dataTransfer.files)
    if (fitxers.length > 0 && enTriaFitxer) {
      enTriaFitxer(fitxers[0])
    }
    setArrossegant(false)
  }, [enTriaFitxer])

  const gestionaCanviFitxer = useCallback((e) => {
    const fitxers = Array.from(e.target.files)
    if (fitxers.length > 0 && enTriaFitxer) {
      enTriaFitxer(fitxers[0])
    }
  }, [enTriaFitxer])

  return (
    <div
      className={`parla-pujada ${arrossegant ? 'parla-pujada__arrossegant' : ''}`}
      onDragOver={gestionaArrossegaEntrada}
      onDragLeave={gestionaArrossegaSortida}
      onDragOver={gestionaArrossegaEntrada}
      onDrop={gestionaArrossega}
    >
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
        <label className="boto boto--principal boto--normal" style={{ cursor: 'pointer', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: '8px', height: '52px', padding: '0 24px', borderRadius: '20px 0 20px 20px', background: 'var(--color-parla)', color: 'var(--color-sobre-parla)', border: 'none', fontFamily: 'var(--font-cos)', fontSize: '17px', fontWeight: 600, cursor: 'pointer', transition: 'background 0.2s, transform 0.15s ease, box-shadow 0.15s ease' }}>
          Tria un fitxer
          <input
            type="file"
            accept="video/mp4,video/quicktime,video/webm,audio/mpeg,audio/wav,audio/webm"
            style={{ display: 'none' }}
            onChange={gestionaCanviFitxer}
            aria-label="Tria un fitxer d'àudio o vídeo"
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