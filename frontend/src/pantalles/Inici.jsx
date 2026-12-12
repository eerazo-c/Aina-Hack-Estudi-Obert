/* Pantalla Inici / Primera visita (04.2.1_Inici).
   "Com vols crear avui?" amb els tres recorreguts i els projectes recents,
   tal com al Figma: barra fosca, targetes grans i files de projectes amb estat. */

import { useEffect, useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import TargetaRecorregut from '../components/TargetaRecorregut/TargetaRecorregut'
import ProjecteFila from '../components/ProjecteFila/ProjecteFila'
import { llistarProjectes } from '../api'
import './Inici.css'

const RECORREGUTS = [
  { mode: 'parla', titol: 'Parla', desc: 'Puja o grava un vídeo parlant.' },
  { mode: 'signa', titol: 'Signa', desc: "Grava't en llengua de signes." },
  { mode: 'escriu', titol: 'Escriu', desc: 'Escriu o enganxa el teu guió.' },
]

const MAX_RECENTS = 4

/**
 * Pantalla d'inici: triar com crear.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 * @param {Function} [props.enTriarMode] — Callback amb el mode triat
 * @param {Function} [props.enSeleccionarProjecte] — Callback en triar un projecte recent
 */
function Inici({ onCanviaPantalla, enTriarMode, enSeleccionarProjecte }) {
  const [projectes, setProjectes] = useState([])

  useEffect(() => {
    let vigent = true
    llistarProjectes()
      .then((llista) => {
        if (!vigent) return
        const projectes = Array.isArray(llista) ? llista : []
        // Els recents no barregen errors de processament amb projectes utilitzables.
        setProjectes(projectes.filter((projecte) => projecte.estat !== 'error').slice(0, MAX_RECENTS))
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [])

  return (
    <div className="inici" data-tema="clar">
      <BarraSuperior enCanviarPantalla={onCanviaPantalla} />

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
          {projectes.length === 0 ? (
            <p className="inici__buit">
              Encara no hi ha projectes. Comença amb Parla, Signa o Escriu.
            </p>
          ) : (
            <div className="inici__recents-llista">
              {projectes.map((projecte) => (
                <ProjecteFila
                  key={projecte.id}
                  projecte={projecte}
                  enSeleccionar={enSeleccionarProjecte}
                />
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default Inici
