/* Targeta d'un projecte individual: mode + títol + estat + data. */

import './ProjecteCard.css'

/* Icones de mode (SVG inline, estil Lucide) */
function IconaParla() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" />
      <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
      <line x1="12" y1="19" x2="12" y2="23" />
      <line x1="8" y1="23" x2="16" y2="23" />
    </svg>
  )
}

function IconaSigna() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M7 11l-4-4 4-4" />
      <path d="M17 13l4-4-4-4" />
      <line x1="3" y1="15" x2="9" y2="9" />
      <line x1="21" y1="9" x2="15" y2="15" />
      <path d="M12 5v14" />
    </svg>
  )
}

function IconaEscriu() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z" />
      <path d="m15 5 4 4" />
    </svg>
  )
}

/**
 * Targeta d'un projecte individual.
 * @param {Object} props
 * @param {string} props.titol — Títol del projecte
 * @param {string} props.mode — 'parla' | 'signa' | 'escriu'
 * @param {string} [props.estat='esborrany'] — 'correcte' | 'revisar' | 'esborrany'
 * @param {string} props.data — Data de creació (format curt)
 * @param {Function} [props.enSeleccionar] — Callback quan es selecciona
 */
function ProjecteCard({ titol, mode, estat = 'esborrany', data, enSeleccionar }) {
  const modeIcons = {
    parla: <IconaParla />,
    signa: <IconaSigna />,
    escriu: <IconaEscriu />,
  }

  const modeClasses = {
    parla: 'projecte-card__mode--parla',
    signa: 'projecte-card__mode--signa',
    escriu: 'projecte-card__mode--escriu',
  }

  const estatClasses = {
    correcte: 'projecte-card__estat--correcte',
    revisar: 'projecte-card__estat--revisar',
    esborrany: 'projecte-card__estat--esborrany',
  }

  const estatLabels = {
    correcte: '✓ Correcte',
    revisar: '↺ Revisar',
    esborrany: 'Esborrany',
  }

  return (
    <button
      className="projecte-card"
      onClick={() => enSeleccionar?.(titol)}
      aria-label={`Obrir projecte "${titol}"`}
    >
      {/* Icona del mode */}
      <div className={`projecte-card__mode ${modeClasses[mode]}`} aria-hidden="true">
        {modeIcons[mode]}
      </div>

      {/* Contingut */}
      <div className="projecte-card__cos">
        <h3 className="projecte-card__titol">{titol}</h3>
        <span className={`projecte-card__estat ${estatClasses[estat]}`}>
          {estatLabels[estat]}
        </span>
      </div>

      {/* Data */}
      <time className="projecte-card__data" dateTime={data}>
        {data}
      </time>
    </button>
  )
}

export default ProjecteCard