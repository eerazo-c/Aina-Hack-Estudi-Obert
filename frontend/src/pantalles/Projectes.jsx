/* Pantalla Projectes (04.2.2 / 04.2.3 buit).
   Llista els projectes reals de l'API, amb el botó per crear-ne un de nou i
   l'estat buit. Esborrar un projecte encara no té ruta al backend. */

import { useEffect, useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import LlistaProjectes from '../components/LlistaProjectes/LlistaProjectes'
import { llistarProjectes } from '../api'
import './Projectes.css'

/**
 * Pantalla de llista de projectes.
 * @param {Object} props
 * @param {Function} [props.enCanviarPantalla] — Navegació
 * @param {Function} [props.enSeleccionarProjecte] — Seleccionar projecte
 * @param {Function} [props.enNovaProjecte] — Crear projecte nou
 */
function Projectes({ enCanviarPantalla, enSeleccionarProjecte, enNovaProjecte }) {
  const [projectes, setProjectes] = useState([])
  const [carregant, setCarregant] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let vigent = true
    llistarProjectes()
      .then((llista) => {
        if (vigent) setProjectes(Array.isArray(llista) ? llista : [])
      })
      .catch((err) => {
        if (vigent) setError(err.message)
      })
      .finally(() => {
        if (vigent) setCarregant(false)
      })
    return () => {
      vigent = false
    }
  }, [])

  return (
    <div className="projectes" data-tema="clar">
      <BarraSuperior
        enCanviarPantalla={enCanviarPantalla}
        enNovaProjecte={enNovaProjecte}
      />

      <main>
        <LlistaProjectes
          projectes={projectes}
          carregant={carregant}
          error={error}
          enSeleccionar={enSeleccionarProjecte}
          enNova={enNovaProjecte}
          enComenca={enNovaProjecte}
        />
      </main>
    </div>
  )
}

export default Projectes