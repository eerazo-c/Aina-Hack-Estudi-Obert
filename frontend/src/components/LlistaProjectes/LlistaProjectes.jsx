/* Llista de projectes existents: títol, botó «Nova projecte» i una fila per
   projecte, amb l'estat buit (04.2.3) quan no n'hi ha cap. */

import ProjecteFila from '../ProjecteFila/ProjecteFila'
import BotoNova from '../BotoNova/BotoNova'
import ProjecteBuit from '../ProjecteBuit/ProjecteBuit'
import './LlistaProjectes.css'

/**
 * Llista de projectes existents + botó per crear-ne un de nou.
 * @param {Object} props
 * @param {Array} [props.projectes] — Projectes de l'API
 * @param {boolean} [props.carregant] — Mentre s'espera la resposta
 * @param {string} [props.error] — Missatge en català si la càrrega falla
 * @param {Function} [props.enSeleccionar] — Callback en seleccionar projecte
 * @param {Function} [props.enNova] — Callback del botó «Nova projecte»
 * @param {Function} [props.enComenca] — Acció de l'estat buit «Comença el primer»
 */
function LlistaProjectes({
  projectes = [],
  carregant = false,
  error,
  enSeleccionar,
  enNova,
  enComenca,
}) {
  const buit = !carregant && !error && projectes.length === 0

  return (
    <section className="llista-projectes" aria-label="Llista de projectes">
      <div className="llista-projectes__cap">
        <div>
          <h1 className="llista-projectes__titol">Projectes</h1>
          <p className="llista-projectes__desc">
            Torna a un projecte o comença'n un de nou. Els canvis es desen sols.
          </p>
        </div>
        <BotoNova enPremer={enNova} />
      </div>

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

      {buit && <ProjecteBuit enComenca={enComenca ?? enNova} />}

      {!carregant && !error && projectes.length > 0 && (
        <div className="llista-projectes__items">
          {projectes.map((projecte) => (
            <ProjecteFila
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