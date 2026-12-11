/* Pantalla de processament: animació + missatge + passos en curs, adaptada a react-aria-components. */

import { useState, useEffect } from 'react'
import { Button } from 'react-aria-components'
import './ParlaProcessant.css'

/**
 * Pantalla de processament mentre s'analitza el contingut.
 * @param {Object} props
 * @param {Function} [props.onCompletat] — Callback quan acaba el processament
 * @param {Function} [props.onCancela] — Callback quan es cancel·la
 * @param {string} [props.titol] — Títol del procés
 * @param {string} [props.desc] — Descripció del procés
 * @param {Array<{titol: string, icona: string}>} [props.passos] — Passos del procés
 */
function ParlaProcessant({
  onCompletat,
  onCancela,
  titol = 'Estem escoltant el teu vídeo',
  desc = 'Trigarà uns 40 segons. Pots tancar aquesta pestanya: ho desem tot.',
  passos = [
    { titol: 'Escoltant la veu', icona: '🎙' },
    { titol: 'Escriptura dels subtítols', icona: '✍' },
    { titol: 'Preparant la veu en central', icona: '🔊' },
  ],
}) {
  const [pasActual, setPasActual] = useState(0)

  // Simula el procés (en realitat vindrà del backend)
  useEffect(() => {
    if (onCompletat) {
      const temporitzador = setTimeout(onCompletat, 4000)
      return () => clearTimeout(temporitzador)
    }
  }, [onCompletat])

  // Actualitza el pas actual
  useEffect(() => {
    const intervals = [
      setTimeout(() => setPasActual(1), 1500),
      setTimeout(() => setPasActual(2), 3000),
    ]
    return () => intervals.forEach((t) => clearTimeout(t))
  }, [])

  return (
    <div className="parla-processant">
      {/* Símbol animat */}
      <div className="parla-processant__simbol" aria-hidden="true">
        <span className="parla-processant__simbol--icona">⏳</span>
      </div>

      {/* Títol i descripció */}
      <h2 className="parla-processant__titol">{titol}</h2>
      <p className="parla-processant__desc">{desc}</p>

      {/* Passos del procés */}
      <div className="parla-processant__passos" role="status" aria-live="polite">
        {passos.map((pas, index) => (
          <div
            key={index}
            className={`parla-processant__pas ${
              index < pasActual
                ? 'parla-processant__pas--completat'
                : index === pasActual
                ? 'parla-processant__pas--actual'
                : 'parla-processant__pas--pendent'
            }`}
          >
            <span className="parla-processant__pas--icona" aria-hidden="true">
              {index < pasActual ? '✓' : pas.icona}
            </span>
            <span>{pas.titol}</span>
          </div>
        ))}
      </div>

      {/* Botó cancel·la */}
      <Button className="parla-processant__cancela" onPress={onCancela}>
        Cancel·la
      </Button>
      <p style={{ fontSize: '15px', color: 'var(--color-text-secundari)', margin: '0' }}>
        El que ja està fet es desa.
      </p>
    </div>
  )
}

export default ParlaProcessant