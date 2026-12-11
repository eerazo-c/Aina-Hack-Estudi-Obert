/* Llista de projectes amb targetes: títol + botó nou + files (targeta + esborrar).
   Mostra l'estat buit (ProjecteBuit) quan no hi ha projectes. */

import ProjecteCard from '../ProjecteCard/ProjecteCard'
import BotoNova from '../BotoNova/BotoNova'
import ProjecteBuit from '../ProjecteBuit/ProjecteBuit'
import { Button } from 'react-aria-components'
import './LlistaProjectes.css'

/**
 * Llista de projectes existents + botó per crear-ne un de nou.
 * @param {Object} props
 * @param {Array} [props.projectes] — Projectes (per defecte, uns d'exemple)
 * @param {Function} [props.enSeleccionar] — Callback en seleccionar projecte
 * @param {Function} [props.enNova] — Callback del botó "Nova projecte"
 * @param {Function} [props.enEsborrar] — Callback per esborrar un projecte
 * @param {Function} [props.enComenca] — Acció de l'estat buit "Comença el primer"
 * @param {Function} [props.enObreEnllac] — Acció de l'estat buit "Obre amb enllaç"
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
  enEsborrar,
  enComenca,
  enObreEnllac,
}) {
  const buit = projectes.length === 0

  return (
    <section className="llista-projectes" aria-label="Llista de projectes">
      <div className="llista-projectes__cap">
        <h1 className="llista-projectes__titol">Projectes</h1>
        <BotoNova enPremer={enNova} />
      </div>

      {buit ? (
        <ProjecteBuit enComenca={enComenca ?? enNova} enObreEnllac={enObreEnllac} />
      ) : (
        <div className="llista-projectes__items">
          {projectes.map((projecte) => (
            <div key={projecte.id} className="llista-projectes__fila">
              <ProjecteCard projecte={projecte} enSeleccionar={enSeleccionar} />
              {enEsborrar && (
                <Button
                  className="llista-projectes__esborra"
                  onPress={() => enEsborrar(projecte)}
                  aria-label={`Esborra el projecte ${projecte.titol}`}
                >
                  Esborra
                </Button>
              )}
            </div>
          ))}
        </div>
      )}
    </section>
  )
}

export default LlistaProjectes