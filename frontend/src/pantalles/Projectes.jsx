/* Pantalla Projectes (04.2.2 / 04.2.3 buit / 04.2.4 esborra).
   Llista de projectes amb targetes, botó per crear-ne un de nou, estat buit i
   diàleg per esborrar. */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import LlistaProjectes from '../components/LlistaProjectes/LlistaProjectes'
import DialogEsborrar from '../components/DialogEsborrar/DialogEsborrar'
import '../estils/base.css'
import '../estils/tokens.css'
import './Projectes.css'

const PROJECTES_INICIALS = [
  { id: 1, titol: 'Pa de pagès amb la Carla', mode: 'parla', estat: 'correcte', data: '12/12/2026' },
  { id: 2, titol: 'Com arribar al mercat', mode: 'signa', estat: 'revisar', data: '11/12/2026' },
  { id: 3, titol: 'Entrevista al mercat de Sant Antoni', mode: 'escriu', estat: 'correcte', data: '10/12/2026' },
  { id: 4, titol: "Horaris d'estiu de la biblioteca", mode: 'parla', estat: 'esborrany', data: '09/12/2026' },
]

/**
 * Pantalla de llista de projectes.
 * @param {Object} props
 * @param {Function} [props.enCanviarPantalla] — Navegació
 * @param {Function} [props.enSeleccionarProjecte] — Seleccionar projecte
 * @param {Function} [props.enNovaProjecte] — Crear projecte nou
 */
function Projectes({ enCanviarPantalla, enSeleccionarProjecte, enNovaProjecte }) {
  const [projectes, setProjectes] = useState(PROJECTES_INICIALS)
  const [perEsborrar, setPerEsborrar] = useState(null)

  const confirmaEsborrar = () => {
    if (perEsborrar) {
      setProjectes((prev) => prev.filter((p) => p.id !== perEsborrar.id))
    }
    setPerEsborrar(null)
  }

  return (
    <div className="projectes" data-tema="clar">
      <BarraSuperior enCanviarPantalla={enCanviarPantalla} />

      <main>
        <LlistaProjectes
          projectes={projectes}
          enSeleccionar={enSeleccionarProjecte}
          enNova={enNovaProjecte}
          enEsborrar={setPerEsborrar}
          enComenca={enNovaProjecte}
          enObreEnllac={enNovaProjecte}
        />
      </main>

      <DialogEsborrar
        obert={Boolean(perEsborrar)}
        titolProjecte={perEsborrar?.titol || ''}
        enCancelar={() => setPerEsborrar(null)}
        enConfirmar={confirmaEsborrar}
      />
    </div>
  )
}

export default Projectes