/* App principal: gestiona la navegació entre pantalles
   (Portada → Projectes → Parla → Publicar → Pàgina Oberta). */

import { useState } from 'react'
import Portada from './pantalles/Portada'
import Projectes from './pantalles/Projectes'
import Parla from './pantalles/Parla'
import Signa from './pantalles/Signa'
import Publicar from './pantalles/Publicar'
import PaginaOberta from './pantalles/PaginaOberta'
import './App.css'

function App() {
  const [pantalla, setPantalla] = useState('portada')
  const [projecteSeleccionat, setProjecteSeleccionat] = useState(null)

  const gestionaCanviPantalla = (novaPantalla, projecte) => {
    if (projecte) setProjecteSeleccionat(projecte)
    setPantalla(novaPantalla)
  }

  const gestionaEndavant = () => {
    gestionaCanviPantalla('projectes')
  }

  // "Mira com funciona · 1 min": desplaça fins a la secció "Com funciona"
  const gestionaMiraComFunciona = () => {
    const el = document.getElementById('com-funciona')
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  const gestionaSeleccionarProjecte = (projecte) => {
    // Els projectes de Signa obren el flux Signa; la resta, el de Parla.
    const desti = projecte?.mode === 'signa' ? 'signa' : 'parla'
    gestionaCanviPantalla(desti, projecte)
  }

  const gestionaCompletaSigna = () => {
    gestionaCanviPantalla('publicar', projecteSeleccionat)
  }

  const gestionaNovaProjecte = () => {
    gestionaCanviPantalla('parla', { titol: 'Projecte nou', mode: 'parla' })
  }

  const gestionaCompletaParla = () => {
    gestionaCanviPantalla('publicar', projecteSeleccionat)
  }

  return (
    <>
      {pantalla === 'portada' && (
        <Portada
          enCanviarPantalla={gestionaCanviPantalla}
          enPremerComenca={gestionaEndavant}
          enPremerMira={gestionaMiraComFunciona}
        />
      )}
      {pantalla === 'projectes' && (
        <Projectes
          enCanviarPantalla={gestionaCanviPantalla}
          enSeleccionarProjecte={gestionaSeleccionarProjecte}
          enNovaProjecte={gestionaNovaProjecte}
        />
      )}
      {pantalla === 'parla' && (
        <Parla
          onCanviaPantalla={gestionaCanviPantalla}
          projecteTitol={projecteSeleccionat?.titol || 'Projecte nou'}
          onCompleta={gestionaCompletaParla}
        />
      )}
      {pantalla === 'signa' && (
        <Signa
          onCanviaPantalla={gestionaCanviPantalla}
          onCompleta={gestionaCompletaSigna}
        />
      )}
      {pantalla === 'publicar' && (
        <Publicar
          enCanviaPantalla={gestionaCanviPantalla}
          projecte={projecteSeleccionat}
        />
      )}
      {pantalla === 'pagina_oberta' && (
        <PaginaOberta
          projecte={projecteSeleccionat || undefined}
        />
      )}
    </>
  )
}

export default App
