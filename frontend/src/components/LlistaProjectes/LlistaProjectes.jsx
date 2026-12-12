/* Taula dels projectes de l'API (04.2.2), amb l'estat buit centrat (04.2.3).
   «Esborra» encara no es mostra: el backend no té ruta per esborrar projectes. */

import { Button } from 'react-aria-components'
import SimbolMarca from '../SimbolMarca/SimbolMarca'
import ProjecteBuit from '../ProjecteBuit/ProjecteBuit'
import './LlistaProjectes.css'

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

/* Dies des de la data de creació, en català. */
function diesEnrere(valor) {
  const data = new Date(valor)
  if (Number.isNaN(data.getTime())) return null
  const dies = Math.floor((Date.now() - data.getTime()) / 86400000)
  if (dies <= 0) return 'Avui'
  if (dies === 1) return 'Ahir'
  return `Fa ${dies} dies`
}

/**
 * Fila de la taula: miniatura i títol, manera, darrer canvi, estat i «Obre».
 * @param {Object} props
 * @param {Object} props.projecte — Projecte de l'API
 * @param {Function} [props.enSeleccionar]
 */
function FilaProjecte({ projecte, enSeleccionar }) {
  const estat = ESTATS[projecte.estat] || { etiqueta: 'Esborrany', classe: 'esborrany' }
  const canvi = diesEnrere(projecte.creat_el)

  return (
    <div className="llista-projectes__fila" role="row">
      <div className="llista-projectes__cel llista-projectes__cel--projecte" role="cell">
        <span
          className={`llista-projectes__miniatura llista-projectes__miniatura--${projecte.mode}`}
          aria-hidden="true"
        >
          <SimbolMarca />
        </span>
        <span className="llista-projectes__titol-fila">{projecte.titol}</span>
      </div>

      <span className="llista-projectes__cel llista-projectes__cel--manera" role="cell">
        {MODE_LABELS[projecte.mode] || projecte.mode}
      </span>

      <span className="llista-projectes__cel llista-projectes__cel--data" role="cell">
        {canvi}
      </span>

      <span className="llista-projectes__cel llista-projectes__cel--estat" role="cell">
        <span className={`llista-projectes__estat llista-projectes__estat--${estat.classe}`}>
          {estat.etiqueta}
        </span>
      </span>

      <span className="llista-projectes__cel llista-projectes__cel--accions" role="cell">
        <Button
          className="llista-projectes__obre"
          onPress={() => enSeleccionar?.(projecte)}
          aria-label={`Obre el projecte ${projecte.titol}`}
        >
          Obre
        </Button>
      </span>
    </div>
  )
}

/**
 * Llista de projectes existents.
 * @param {Object} props
 * @param {Array} [props.projectes] — Projectes de l'API
 * @param {boolean} [props.carregant] — Mentre s'espera la resposta
 * @param {string} [props.error] — Missatge en català si la càrrega falla
 * @param {number} [props.quantsErrors] — Projectes amb error amagats
 * @param {boolean} [props.mostraErrors] — Si es mostren els projectes amb error
 * @param {Function} [props.enCanviarMostraErrors] — Canviar el filtre d'errors
 * @param {Function} [props.enSeleccionar] — Callback en seleccionar projecte
 * @param {Function} [props.enComenca] — Acció de l'estat buit «Comença el primer»
 */
function LlistaProjectes({
  projectes = [],
  carregant = false,
  error,
  quantsErrors = 0,
  mostraErrors = false,
  enCanviarMostraErrors,
  enSeleccionar,
  enComenca,
}) {
  const buit = !carregant && !error && projectes.length === 0 && quantsErrors === 0

  if (buit) {
    return (
      <section className="llista-projectes llista-projectes--buit" aria-label="Projectes">
        <ProjecteBuit enComenca={enComenca} />
      </section>
    )
  }

  return (
    <section className="llista-projectes" aria-label="Projectes">
      <header className="llista-projectes__cap">
        <h1 className="llista-projectes__titol">Els teus projectes</h1>
        <p className="llista-projectes__desc">
          Es desen en aquest navegador, sense comptes. Per obrir-los d'un altre
          lloc, fes servir l'enllaç d'edició.
        </p>
        {quantsErrors > 0 && (
          <Button
            className="llista-projectes__filtre"
            onPress={() => enCanviarMostraErrors?.(!mostraErrors)}
            aria-pressed={mostraErrors}
          >
            {mostraErrors ? '✓ ' : ''}Mostra els projectes amb error ({quantsErrors})
          </Button>
        )}
      </header>

      {carregant && (
        <p className="llista-projectes__nota" role="status">
          Carregant els projectes…
        </p>
      )}

      {error && (
        <p className="llista-projectes__error" role="alert">
          No hem pogut carregar els projectes. {error}
        </p>
      )}

      {!carregant && !error && projectes.length === 0 && quantsErrors > 0 && (
        <p className="llista-projectes__nota" role="status">
          Només hi ha projectes amb error, i estan amagats. Marca la casella per
          veure'ls.
        </p>
      )}

      {!carregant && !error && projectes.length > 0 && (
        <div className="llista-projectes__taula" role="table" aria-label="Els teus projectes">
          <div className="llista-projectes__capçalera" role="row">
            <span
              className="llista-projectes__cel llista-projectes__cel--projecte"
              role="columnheader"
            >
              Projecte
            </span>
            <span
              className="llista-projectes__cel llista-projectes__cel--manera"
              role="columnheader"
            >
              Manera
            </span>
            <span
              className="llista-projectes__cel llista-projectes__cel--data"
              role="columnheader"
            >
              Darrer canvi
            </span>
            <span
              className="llista-projectes__cel llista-projectes__cel--estat"
              role="columnheader"
            >
              Estat
            </span>
            <span
              className="llista-projectes__cel llista-projectes__cel--accions"
              role="columnheader"
              aria-label="Accions"
            />
          </div>

          {projectes.map((projecte) => (
            <FilaProjecte
              key={projecte.id}
              projecte={projecte}
              enSeleccionar={enSeleccionar}
            />
          ))}
        </div>
      )}
    </section>
  )
}

export default LlistaProjectes
