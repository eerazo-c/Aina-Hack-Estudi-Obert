/* Editor de subtítols: vídeo a l'esquerra, frases a la dreta, edició inline. */

import { useState } from 'react'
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
 * @param {Function} [props.onDesa] — Callback quan es desa l'edició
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
        >
          <button
            style={{
              width: '44px',
              height: '44px',
              borderRadius: '50%',
              border: '2px solid var(--color-vora)',
              background: 'var(--color-fons)',
              color: 'var(--color-text)',
              fontSize: '20px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              cursor: 'pointer',
            }}
            aria-label="Reprodueix"
          >
            ▶
          </button>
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
            onClick={() => gestionaSeleccionaFrase(frase.id)}
          >
            <div className="parla-editor__frase__temps">
              {formataTemp(frase.inici)} · {formataTemp(frase.fi)}
            </div>
            {fraseActiva === frase.id ? (
              <textarea
                className="parla-editor__input"
                value={frase.text}
                onChange={(e) => gestionaCanviaText(frase.id, e.target.value)}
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
          <button
            onClick={onDesa}
            style={{
              padding: '12px 24px',
              borderRadius: '20px 0 20px 20px',
              background: 'var(--color-parla)',
              color: 'var(--color-sobre-parla)',
              fontFamily: 'var(--font-cos)',
              fontSize: '17px',
              fontWeight: 600,
              border: 'none',
              cursor: 'pointer',
            }}
          >
            Desa els canvis
          </button>
          <button
            onClick={onPublicar}
            style={{
              padding: '12px 24px',
              borderRadius: '20px 0 20px 20px',
              background: 'var(--color-fons)',
              color: 'var(--color-text)',
              fontFamily: 'var(--font-cos)',
              fontSize: '17px',
              fontWeight: 600,
              border: '2px solid var(--color-vora)',
              cursor: 'pointer',
            }}
          >
            Publica directament
          </button>
        </div>
      </div>
    </div>
  )
}

export default ParlaEditor