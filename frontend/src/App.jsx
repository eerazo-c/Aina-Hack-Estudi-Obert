/* App principal: gestiona la navegació entre pantalles
   (Portada → Projectes → Parla → Publicar → Pàgina Oberta). */

import { useState } from 'react'
import Portada from './pantalles/Portada'
import Onboarding from './pantalles/Onboarding'
import Inici from './pantalles/Inici'
import Projectes from './pantalles/Projectes'
import Parla from './pantalles/Parla'
import Signa from './pantalles/Signa'
import Escriu from './pantalles/Escriu'
import Publicar from './pantalles/Publicar'
import PaginaOberta from './pantalles/PaginaOberta'
import Resultat from './pantalles/Resultat'
import './App.css'

function App() {
  const [pantalla, setPantalla] = useState('portada')
  const [projecteSeleccionat, setProjecteSeleccionat] = useState(null)

  const gestionaCanviPantalla = (novaPantalla, projecte) => {
    if (projecte) setProjecteSeleccionat(projecte)
    setPantalla(novaPantalla)
  }

  const gestionaEndavant = () => {
    gestionaCanviPantalla('onboarding')
  }

  // En acabar l'onboarding, anem a la pantalla d'inici (crear)
  const gestionaOnboardingCompletat = () => {
    gestionaCanviPantalla('inici')
  }

  // Des de la pantalla d'inici, el mode triat obre el seu flux
  const gestionaTriarMode = (mode) => {
    gestionaCanviPantalla(mode, { titol: 'Projecte nou', mode })
  }

  // "Mira com funciona · 1 min": desplaça fins a la secció "Com funciona"
  const gestionaMiraComFunciona = () => {
    const el = document.getElementById('com-funciona')
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  const gestionaSeleccionarProjecte = (projecte) => {
    // Cada projecte obre el flux del seu mode; per defecte, Parla.
    const desti =
      projecte?.mode === 'signa'
        ? 'signa'
        : projecte?.mode === 'escriu'
          ? 'escriu'
          : 'parla'
    gestionaCanviPantalla(desti, projecte)
  }

  const gestionaCompletaSigna = () => {
    gestionaCanviPantalla('publicar', projecteSeleccionat)
  }

  const gestionaCompletaEscriu = () => {
    gestionaCanviPantalla('publicar', projecteSeleccionat)
  }

  const gestionaNovaProjecte = () => {
    gestionaCanviPantalla('parla', { titol: 'Projecte nou', mode: 'parla' })
  }

  const gestionaCompletaParla = (projecte = projecteSeleccionat) => {
    if (projecte) setProjecteSeleccionat(projecte)
    gestionaCanviPantalla('publicar', projecte)
  }

  const gestionaProjecteCreat = (projecte) => setProjecteSeleccionat(projecte)

  return (
    <>
      {pantalla === 'portada' && (
        <Portada
          enCanviarPantalla={gestionaCanviPantalla}
          enPremerComenca={gestionaEndavant}
          enPremerMira={gestionaMiraComFunciona}
        />
      )}
      {pantalla === 'onboarding' && (
        <Onboarding
          onCanviaPantalla={gestionaCanviPantalla}
          onCompletat={gestionaOnboardingCompletat}
        />
      )}
      {pantalla === 'inici' && (
        <Inici
          onCanviaPantalla={gestionaCanviPantalla}
          enTriarMode={gestionaTriarMode}
          enSeleccionarProjecte={gestionaSeleccionarProjecte}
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
          projecte={projecteSeleccionat}
          onProjecteCreat={gestionaProjecteCreat}
          onCompleta={gestionaCompletaParla}
        />
      )}
      {pantalla === 'signa' && (
        <Signa
          onCanviaPantalla={gestionaCanviPantalla}
          onCompleta={gestionaCompletaSigna}
        />
      )}
      {pantalla === 'escriu' && (
        <Escriu
          onCanviaPantalla={gestionaCanviPantalla}
          onCompleta={gestionaCompletaEscriu}
        />
      )}
      {pantalla === 'publicar' && (
        <Publicar
          enCanviaPantalla={gestionaCanviPantalla}
          projecte={projecteSeleccionat}
          onPublicar={() => gestionaCanviPantalla('resultat', projecteSeleccionat)}
        />
      )}
      {pantalla === 'resultat' && (
        <Resultat
          projecte={projecteSeleccionat}
          enTornar={() => gestionaCanviPantalla('publicar', projecteSeleccionat)}
          enNouProjecte={() => gestionaCanviPantalla('inici')}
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
