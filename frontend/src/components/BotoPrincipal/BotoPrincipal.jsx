/* Boto principal adaptat a react-aria-components.
   Accessible amb focus visible i labels per a lector de pantalla. */

import { Button } from 'react-aria-components'
import './BotoPrincipal.css'

/* Icona de fletxa cap a la dreta */
function IconaFletxaDreta() {
  return (
    <svg
      className="boto__icona"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M5 12h14" />
      <path d="m12 5 7 7-7 7" />
    </svg>
  )
}

/* Icona de reproducció */
function IconaPlay() {
  return (
    <svg
      className="boto__icona"
      viewBox="0 0 24 24"
      fill="currentColor"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M8 5.14v13.72a1 1 0 0 0 1.5.86l11-6.86a1 1 0 0 0 0-1.72l-11-6.86A1 1 0 0 0 8 5.14Z" />
    </svg>
  )
}

/**
 * Botó principal amb react-aria per accessibilitat.
 * @param {Object} props
 * @param {string} [props.variant='principal'] — 'principal' (corall) o 'secundari' (contorn)
 * @param {string} props.etiqueta — Text visible del botó
 * @param {string} [props.icona='dreta'] — 'dreta' (fletxa) o 'play' (triangle)
 * @param {string} [props.mida='normal'] — 'normal', 'gran' o 'petit'
 * @param {Function} [props.enPremer] — Callback quan es prem
 * @param {string} [props.'aria-label'] — Etiqueta accessible (opcional, per defecte usa etiqueta)
 */
function BotoPrincipal({
  variant = 'principal',
  etiqueta,
  icona = 'dreta',
  mida = 'normal',
  enPremer,
  ...rest
}) {
  const classeBase = `boto boto--${variant} boto--${mida}`

  // Icona esquerra
  const IconaEsquerra = () => {
    if (variant === 'secundari' && icona !== 'dreta') {
      return <IconaPlay />
    }
    return <IconaFletxaDreta />
  }

  // Icona dreta
  const IconaDreta = () => <IconaFletxaDreta />

  return (
    <Button
      className={classeBase}
      onPress={enPremer}
      aria-label={rest['aria-label'] || etiqueta}
      {...rest}
    >
      <IconaEsquerra />
      <span className="boto__etiqueta">{etiqueta}</span>
      <IconaDreta />
    </Button>
  )
}

export default BotoPrincipal