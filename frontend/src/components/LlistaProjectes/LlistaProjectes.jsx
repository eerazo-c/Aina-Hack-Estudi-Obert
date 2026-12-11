/* Llista de projectes amb targetes: títol + botó nou + grid de ProjecteCard. */

import ProjecteCard from '../ProjecteCard/ProjecteCard'
import BotoNova from '../BotoNova/BotoNova'
import './LlistaProjectes.css'

/**
 * Llista de projectes existents + botó per crear-ne un de nou.
 * @param {Object} props
 * @param {Array} [props.projectes] — Array de projectes per mostrar
 * @param {Function} [props.enSeleccionar] — Callback en seleccionar projecte
 * @param {Function} [props.enNova] — Callback del botó "Nova projecte"
 */
function LlistaProjectes({
  projectes = [
    { id: 1, titol: 'Pa de pagès amb la Carla', mode: 'parla', estat: 'correcte', data: '12/12/2026' },
    { id: 2, titol: 'Com arribar al mercat', mode: 'signa', estat: 'revisar', data: '11/12/2026' },
    { id: 3, titol: 'Entrevista al mercat de Sant Antoni', mode: 'escriu', estat: 'correcte', data: '10/12/2026' },
    { id: 4, titol: "Horaris d'estiu de la biblioteca", mode: 'parla', estat: 'esborrany', data: '09/12/2026' },
  ],
  enSeleccionar,
  enNova,
}) {
  return (
    <section className="llista-projectes" aria-label="Llista de projectes">
      <div className="llista-projectes__cap">
        <h1 className="llista-projectes__titol">Projectes</h1>
        <BotoNova enPremer={enNova} />
      </div>

      <div className="llista-projectes__items">
        {projectes.length > 0 ? (
          projectes.map((projecte) => (
            <ProjecteCard
              key={projecte.id}
              titol={projecte.titol}
              mode={projecte.mode}
              estat={projecte.estat}
              data={projecte.data}
              enSeleccionar={enSeleccionar}
            />
          ))
        ) : (
          <p>No hi ha projectes encara.</p>
        )}
      </div>
    </section>
  )
}

export default LlistaProjectes