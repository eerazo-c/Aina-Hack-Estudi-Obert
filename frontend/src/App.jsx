/* App principal: gestiona la navegació entre pantalles (Portada → Projectes). */

import { useState } from 'react'
import Portada from './pantalles/Portada'
import Projectes from './pantalles/Projectes'
import './App.css'

function App() {
  const [pantalla, setPantalla] = useState('portada')

  const gestionaCanviPantalla = (novaPantalla) => {
    setPantalla(novaPantalla)
  }

  const gestionaEndavant = () => {
    setPantalla('projectes')
  }

  const gestionaSeleccionarProjecte = (titol) => {
    console.log(`Projecte seleccionat: ${titol}`)
  }

  const gestionaNovaProjecte = () => {
    console.log('Nova projecte → obrir modal de creació')
  }

  return (
    <>
      {pantalla === 'portada' && (
        <Portada
          enCanviarPantalla={gestionaCanviPantalla}
          enPremerEndavant={gestionaEndavant}
          enPremerReprodueix={gestionaEndavant}
        />
      )}
      {pantalla === 'projectes' && (
        <Projectes
          enCanviarPantalla={gestionaCanviPantalla}
          enSeleccionarProjecte={gestionaSeleccionarProjecte}
          enNovaProjecte={gestionaNovaProjecte}
        />
      )}
    </>
  )
}

export default App
