/* Pantalla Inici / Primera visita (04.1.4).
   "Com vols crear avui?" amb els tres recorreguts i els projectes recents. */

import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import TargetaRecorregut from '../components/TargetaRecorregut/TargetaRecorregut'
import ProjecteCard from '../components/ProjecteCard/ProjecteCard'
import './Inici.css'

const RECORREGUTS = [
  { mode: 'parla', titol: 'Parla', desc: 'Puja o grava un vídeo parlant.' },
  { mode: 'signa', titol: 'Signa', desc: "Grava't en llengua de signes." },
  { mode: 'escriu', titol: 'Escriu', desc: 'Escriu o enganxa el teu guió.' },
]

const RECENTS = [
  { id: 1, titol: 'Pa de pagès amb la Carla', mode: 'parla', estat: 'correcte', data: '12/12/2026' },
  { id: 3, titol: 'Entrevista al mercat de Sant Antoni', mode: 'escriu', estat: 'correcte', data: '10/12/2026' },
]

/**
 * Pantalla d'inici: triar com crear.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 * @param {Function} [props.enTriarMode] — Callback amb el mode triat
 * @param {Function} [props.enSeleccionarProjecte] — Callback en triar un projecte recent
 */
function Inici({ onCanviaPantalla, enTriarMode, enSeleccionarProjecte }) {
  return (
    <div className="inici" data-tema="clar">
      <BarraSuperior variant="landing" enCanviarPantalla={onCanviaPantalla} />

      <main className="inici__main">
        <header className="inici__cap">
          <h1 className="inici__titol">Com vols crear avui?</h1>
          <p className="inici__desc">
            Tria una manera. Totes acaben al mateix editor i arriben a tothom:
            subtítols, veu en la teva variant i lectura fàcil.
          </p>
        </header>

        {/* Recorreguts */}
        <div className="inici__recorreguts">
          {RECORREGUTS.map((r) => (
            <TargetaRecorregut
              key={r.mode}
              mode={r.mode}
              titol={r.titol}
              desc={r.desc}
              enSeleccionar={enTriarMode}
            />
          ))}
        </div>

        {/* Projectes recents */}
        <section className="inici__recents" aria-label="Projectes recents">
          <h2 className="inici__recents-titol">Projectes recents</h2>
          <div className="inici__recents-llista">
            {RECENTS.map((p) => (
              <ProjecteCard key={p.id} projecte={p} enSeleccionar={enSeleccionarProjecte} />
            ))}
          </div>
        </section>
      </main>
    </div>
  )
}

export default Inici