/* Dock "Com ho vols" de la Pàgina Oberta (96:1820 del Figma).
   Selector de mode de consum: Subtítols · Escolta-ho · Fàcil · Només àudio. */

import { Button } from 'react-aria-components'
import './DockComHoVols.css'

/* Icones (SVG de línia, estil Lucide) */
function IconaSubtitols() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="2" y="6" width="20" height="12" rx="2" />
      <path d="M6 15h3M13 15h5" />
    </svg>
  )
}
function IconaEscolta() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M11 5 6 9H2v6h4l5 4V5Z" />
      <path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13" />
    </svg>
  )
}
function IconaFacil() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M4 7h16M4 12h16M4 17h10" />
    </svg>
  )
}
function IconaAudio() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M3 10v4M7 7v10M11 4v16M15 8v8M19 11v2" />
    </svg>
  )
}

const MODES = [
  { id: 'subtitols', etiqueta: 'Subtítols', icona: <IconaSubtitols /> },
  { id: 'escolta', etiqueta: 'Escolta-ho', icona: <IconaEscolta /> },
  { id: 'facil', etiqueta: 'Fàcil', icona: <IconaFacil /> },
  { id: 'audio', etiqueta: 'Només àudio', icona: <IconaAudio /> },
]

/**
 * Dock per triar com es consumeix el contingut.
 * @param {Object} props
 * @param {string} props.mode — Mode actual
 * @param {Function} [props.enCanviarMode] — Callback en canviar de mode
 * @param {boolean} [props.teVideo] — Si no hi ha vídeo, «Subtítols» passa a «Llegeix-ho»
 */
function DockComHoVols({ mode, enCanviarMode, teVideo = true }) {
  const modes = MODES.filter((m) => teVideo || m.id !== 'audio').map((m) =>
    !teVideo && m.id === 'subtitols' ? { ...m, etiqueta: 'Llegeix-ho' } : m,
  )

  return (
    <nav className="dock-com-ho-vols" aria-label="Com ho vols consumir">
      {modes.map((m) => (
        <Button
          key={m.id}
          className={`dock-com-ho-vols__opcio ${
            mode === m.id ? 'dock-com-ho-vols__opcio--triada' : ''
          }`}
          onPress={() => enCanviarMode?.(m.id)}
          aria-pressed={mode === m.id}
        >
          <span className="dock-com-ho-vols__icona" aria-hidden="true">
            {m.icona}
          </span>
          <span className="dock-com-ho-vols__etiqueta">{m.etiqueta}</span>
        </Button>
      ))}
    </nav>
  )
}

export default DockComHoVols