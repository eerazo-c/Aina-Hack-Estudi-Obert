/* Boto principal: cantonada oberta a la dreta, fons de color.
   Variant: principal (corall), secundari (contorn).
   Icones: SVG inline (Lucide-style, 20px, stroke 2). */

import './BotoPrincipal.css'

/* Icona de fletxa cap a la dreta (Lucide ArrowRight) */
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
    >
      <path d="M5 12h14" />
      <path d="m12 5 7 7-7 7" />
    </svg>
  )
}

/* Icona de reproducció (Lucide Play) */
function IconaPlay() {
  return (
    <svg
      className="boto__icona"
      viewBox="0 0 24 24"
      fill="currentColor"
      aria-hidden="true"
    >
      <path d="M8 5.14v13.72a1 1 0 0 0 1.5.86l11-6.86a1 1 0 0 0 0-1.72l-11-6.86A1 1 0 0 0 8 5.14Z" />
    </svg>
  )
}

function BotoPrincipal({
  variant = 'principal',
  etiqueta,
  icona = 'dreta',
  mida = 'normal',
  enPremer,
  ...props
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
    <button
      className={classeBase}
      onClick={enPremer}
      {...props}
    >
      <IconaEsquerra />
      <span className="boto__etiqueta">{etiqueta}</span>
      <IconaDreta />
    </button>
  )
}

export default BotoPrincipal