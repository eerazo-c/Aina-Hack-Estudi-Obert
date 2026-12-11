/* Editor de subtítols, adaptat a react-aria-components.
   Accessible amb camp de text i botons per a lectors de pantalla. */

import { useState } from 'react'
import { Button, TextField } from 'react-aria-components'
import './ParlaEditor.css'

/* Dades d'exemple de subtítols (del Figma: "Aquesta frase arriba així · 00:09") */
const FRASES_EXEMPLE = [
  { id: 1, inici: 0.0, fi: 3.2, text: "Benvinguts i benvingudes a la nostra botiga de pa de pagès.", dubte: null },
  { id: 2, inici: 3.5, fi: 7.8, text: "Avui us ensenyem com fem el pa amb massa mare.", dubte: null },
  { id: 3, inici: 8.0, fi: 12.3, text: "La masa mare és el secret de tot.", dubte: "confianca_baixa" },
  { id: 4, inici: 12.5, fi: 16.1, text: "Deixem levar la massa durant 12 hores a temperatura ambient.", dubte: null },
  { id: 5, inici: 16.3, fi: 20.0, text: "Després el cremen a 250 graus durant 30 minuts.", dubte: null },
]

/**
 * Editor de subtítols del mode Parla.
 * @param {Object} props
 * @param {Function} [props.onDesa] — Callback amb les frases editades ("Desa els canvis")
 * @param {Function} [props.onPublicar] — Callback per publicar directament
 * @param {Array} [props.frases] — Array de frases amb text i dubte
 */
function ParlaEditor({ onDesa, onPublicar, frases = FRASES_EXEMPLE }) {
  const [frasesLocal, setFrasesLocal] = useState(frases)
  const [fraseActiva, setFraseActiva] = useState(null)

  const formataTemp = (segons) => {
    const mm = String(Math.floor(segons / 60)).padStart(2, '0')
    const ss = String(Math.round(segons % 60)).padStart(2, '0')
    return `${mm}:${ss}`
  }

  const gestionaCanviaText = (id, nouText) => {
    setFrasesLocal((prev) =>
      prev.map((f) => (f.id === id ? { ...f, text: nouText } : f))
    )
  }

  const gestionaSeleccionaFrase = (id) => {
    setFraseActiva(fraseActiva === id ? null : id)
  }

  return (
    <div className="parla-editor">
      {/* Vídeo (esquerra) */}
      <div>
        <div className="parla-editor__video">
          <span className="parla-editor__video--placeholder">
            📹 Vídeo del projecte
          </span>
        </div>

        {/* Controls del vídeo */}
        <div
          style={{
            display: 'flex',
            gap: '8px',
            marginTop: '16px',
            alignItems: 'center',
          }}
          role="toolbar"
          aria-label="Controls del vídeo"
        >
          <Button
            className="parla-editor__video__control"
            aria-label="Reprodueix"
          >
            ▶
          </Button>
          <span style={{ fontFamily: 'var(--font-cos)', fontSize: '15px', color: 'var(--color-text-secundari)' }}>
            00:00 / 02:04
          </span>
        </div>
      </div>

      {/* Partitura (dreta) */}
      <div className="parla-editor__partitura">
        <h2 className="parla-editor__partitura__cap">Subtítols</h2>

        {/* Avís d'audiència */}
        <div className="parla-editor__avís" role="alert">
          ⚠️ Aquest contingut pot generar reaccions intensas. Si ho necessites, pots fer una pausa.
        </div>

        {/* Frases */}
        {frasesLocal.map((frase) => (
          <div
            key={frase.id}
            className={`parla-editor__frase ${fraseActiva === frase.id ? 'parla-editor__frase--activa' : ''}`}
            role="button"
            tabIndex={0}
            onClick={() => gestionaSeleccionaFrase(frase.id)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault()
                gestionaSeleccionaFrase(frase.id)
              }
            }}
            aria-label={fraseActiva === frase.id ? `Editant frase ${frase.inici.toFixed(1)}` : `Selecciona frase ${frase.inici.toFixed(1)}`}
            aria-pressed={fraseActiva === frase.id}
          >
            <div className="parla-editor__frase__temps">
              {formataTemp(frase.inici)} · {formataTemp(frase.fi)}
            </div>
            {fraseActiva === frase.id ? (
              <TextField
                className="parla-editor__input"
                value={frase.text}
                onChange={(nouText) => gestionaCanviaText(frase.id, nouText)}
                aria-label={`Edita el text de la frase ${frase.inici.toFixed(1)}`}
              />
            ) : (
              <p className="parla-editor__frase__text">{frase.text}</p>
            )}
            {frase.dubte && (
              <div className="parla-editor__frase__dubte">
                ⚠️ Dubte: {frase.dubte === 'confianca_baixa' ? 'Confiança baixa en la transcripció' : frase.dubte}
              </div>
            )}
          </div>
        ))}

        {/* Botons d'acció */}
        <div style={{ display: 'flex', gap: '16px', marginTop: '24px', flexWrap: 'wrap' }}>
          <Button
            onPress={() => onDesa?.(frasesLocal)}
            className="parla-editor__botó__desa"
          >
            Desa els canvis
          </Button>
          <Button
            onPress={onPublicar}
            className="parla-editor__botó__publica"
          >
            Publica directament
          </Button>
        </div>
      </div>
    </div>
  )
}

export default ParlaEditor