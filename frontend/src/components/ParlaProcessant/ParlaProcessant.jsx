/* Pantalla de processament: animació + missatge + passos en curs, adaptada a react-aria-components. */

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
  estat,
  titol = 'Estem escoltant el teu vídeo',
  desc = 'La transcripció s’està processant. Aquesta pantalla s’actualitzarà quan estigui a punt.',
}) {
  const passos = [
    { titol: 'Fitxer rebut', icona: '✓' },
    { titol: estat?.estat === 'encuat' ? 'En cua de processament' : 'Transcrivint l’àudio', icona: '🎙' },
    { titol: 'Preparant els subtítols', icona: '✍' },
  ]
  const pasActual = estat?.estat === 'encuat' ? 1 : estat?.estat === 'processant' ? 2 : 0

  return (
    <div className="parla-processant">
      {/* Símbol animat */}
      <div className="parla-processant__simbol" aria-hidden="true">
        <span className="parla-processant__simbol--icona">⏳</span>
      </div>

      {/* Títol i descripció */}
      <h2 className="parla-processant__titol">{estat?.missatge || titol}</h2>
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

      <p className="parla-processant__espera" role="status" aria-live="polite">
        {estat?.estat === 'encuat' ? 'En espera perquè comenci el processament…' : 'Consultem l’estat cada segon…'}
      </p>
    </div>
  )
}

export default ParlaProcessant
