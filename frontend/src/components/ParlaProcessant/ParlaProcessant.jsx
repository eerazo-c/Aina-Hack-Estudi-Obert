/* Pantalla de processament (Parla/Signa): símbol, títol, subtítol, passos i
   banda decorativa de la marca al peu. Reutilitzada pels dos fluxos. */

import SimbolMarca from '../SimbolMarca/SimbolMarca'
import './ParlaProcessant.css'

const FORMES = 20
const TIPUS = ['cercle', 'quart', 'quadrat']

/* Banda decorativa de peces de la marca al peu de la pàgina. */
function PatroMarca() {
  return (
    <div className="parla-processant__patro" aria-hidden="true">
      {Array.from({ length: FORMES }).map((_, index) => (
        <span
          key={index}
          className={`parla-processant__forma parla-processant__forma--color-${index % 4} parla-processant__forma--${TIPUS[index % TIPUS.length]}`}
        />
      ))}
    </div>
  )
}

/**
 * Pantalla de processament.
 * @param {Object} props
 * @param {'parla'|'signa'} [props.mode='parla'] — Color del mode
 * @param {string} [props.titol] — Títol del procés
 * @param {string} [props.subtitol] — Text d'espera
 * @param {string[]} [props.passos] — Passos del procés
 * @param {number} [props.actiu=0] — Índex del pas actiu
 * @param {Object} [props.estat] — Estat del backend (missatge)
 */
function ParlaProcessant({
  mode = 'parla',
  titol = 'Estem escoltant el teu vídeo',
  subtitol = 'Trigarem uns 40 segons. Pots tancar aquesta pestanya: ho desem tot.',
  passos,
  actiu = 0,
  estat,
}) {
  const llista = passos?.length
    ? passos
    : ['Pujant el fitxer', 'Escoltant i transcrivint', 'Preparant l’editor']

  return (
    <section className={`parla-processant parla-processant--${mode}`} aria-live="polite">
      <SimbolMarca className="parla-processant__simbol" />
      <h2 className="parla-processant__titol">{titol}</h2>
      <p className="parla-processant__subtitol">{subtitol}</p>

      <div className="parla-processant__targeta">
        <ul className="parla-processant__passos">
          {llista.map((pas, index) => {
            const estatPas = index < actiu ? 'fet' : index === actiu ? 'actiu' : 'pendent'
            return (
              <li key={pas} className={`parla-processant__pas parla-processant__pas--${estatPas}`}>
                <span className="parla-processant__icona" aria-hidden="true">
                  {estatPas === 'fet' ? '✓' : estatPas === 'actiu' ? <span className="parla-processant__spinner" /> : index + 1}
                </span>
                <span>{pas}</span>
              </li>
            )
          })}
        </ul>
        {estat?.missatge && <p className="parla-processant__estat">{estat.missatge}</p>}
      </div>

      <PatroMarca />
    </section>
  )
}

export default ParlaProcessant
