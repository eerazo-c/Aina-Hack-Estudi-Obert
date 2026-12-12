/* Fila d'un projecte recent (04.2.1_Inici): títol, data/mode i píldora d'estat. */

import { Button } from 'react-aria-components'
import './ProjecteFila.css'

const MODE_LABELS = { parla: 'Parla', signa: 'Signa', escriu: 'Escriu' }

const ESTATS = {
  publicat: { etiqueta: '✓ Publicat', classe: 'publicat' },
  correcte: { etiqueta: '✓ Correcte', classe: 'publicat' },
  llest: { etiqueta: '✓ Llest', classe: 'publicat' },
  error: { etiqueta: '! Error en processar', classe: 'revisar' },
  revisar: { etiqueta: '↺ Revisar', classe: 'revisar' },
  processant: { etiqueta: '⏳ En curs', classe: 'esborrany' },
  encuat: { etiqueta: '⏳ En cua', classe: 'esborrany' },
  publicant: { etiqueta: '⏳ Publicant', classe: 'esborrany' },
}

function diesEnrere(valor) {
  const data = new Date(valor)
  if (Number.isNaN(data.getTime())) return null
  const dies = Math.floor((Date.now() - data.getTime()) / 86400000)
  if (dies <= 0) return 'Avui'
  if (dies === 1) return 'Ahir'
  return `Fa ${dies} dies`
}

/**
 * Fila d'un projecte.
 * @param {Object} props
 * @param {Object} props.projecte — { id, titol, mode, estat, creat_el | data }
 * @param {Function} [props.enSeleccionar]
 */
function ProjecteFila({ projecte, enSeleccionar }) {
  const estat = ESTATS[projecte.estat] || { etiqueta: 'Esborrany', classe: 'esborrany' }
  const meta = [diesEnrere(projecte.creat_el || projecte.data), MODE_LABELS[projecte.mode]]
    .filter(Boolean)
    .join(' · ')

  return (
    <Button
      className={`projecte-fila projecte-fila--${estat.classe}`}
      onPress={() => enSeleccionar?.(projecte)}
      aria-label={`Obrir projecte «${projecte.titol}»`}
    >
      <span className="projecte-fila__cos">
        <span className="projecte-fila__titol">{projecte.titol}</span>
        {meta && <span className="projecte-fila__meta">{meta}</span>}
      </span>
      <span className="projecte-fila__estat">{estat.etiqueta}</span>
    </Button>
  )
}

export default ProjecteFila
