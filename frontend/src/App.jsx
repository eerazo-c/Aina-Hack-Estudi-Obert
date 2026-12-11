/* App principal: gestiona la navegació entre pantalles
   (Portada → Projectes → Parla → Publicar → Pàgina Oberta). */

import { useState } from 'react'
import Portada from './pantalles/Portada'
import Onboarding from './pantalles/Onboarding'
import Inici from './pantalles/Inici'
import Projectes from './pantalles/Projectes'
import Perfil from './pantalles/Perfil'
import Parla from './pantalles/Parla'
import Signa from './pantalles/Signa'
import Escriu from './pantalles/Escriu'
import Publicar from './pantalles/Publicar'
import PaginaOberta from './pantalles/PaginaOberta'
import EstatsErrors from './pantalles/EstatsErrors'
import { useProjecte } from './hooks/useProjecte'
import './App.css'

function App() {
  const [pantalla, setPantalla] = useState('portada')
  // El projecte obert es conserva entre pantalles: Parla o Signa hi desen el
  // projecte que crea l'API i Publicar el torna a llegir per publicar-lo.
  const { projecte, desaProjecte, actualitzaProjecte } = useProjecte()

  const gestionaCanviPantalla = (novaPantalla, nouProjecte) => {
    if (nouProjecte) desaProjecte(nouProjecte)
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
    gestionaCanviPantalla('publicar')
  }

  const gestionaCompletaEscriu = () => {
    gestionaCanviPantalla('publicar')
  }

  const gestionaNovaProjecte = () => {
    gestionaCanviPantalla('parla', { titol: 'Projecte nou', mode: 'parla' })
  }

  const gestionaCompletaParla = () => {
    gestionaCanviPantalla('publicar')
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
      {pantalla === 'perfil' && (
        <Perfil
          onCanviaPantalla={gestionaCanviPantalla}
          enSeleccionarProjecte={gestionaSeleccionarProjecte}
        />
      )}
      {pantalla === 'parla' && (
        <Parla
          onCanviaPantalla={gestionaCanviPantalla}
          projecteTitol={projecte?.titol || 'Projecte nou'}
          enProjecteCreat={desaProjecte}
          onCompleta={gestionaCompletaParla}
        />
      )}
      {pantalla === 'signa' && (
        <Signa
          onCanviaPantalla={gestionaCanviPantalla}
          enProjecteCreat={desaProjecte}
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
          projecte={projecte}
          enProjecteActualitzat={actualitzaProjecte}
        />
      )}
      {pantalla === 'pagina_oberta' && (
        <PaginaOberta
          projecte={projecte || undefined}
          teVideo={projecte?.mode !== 'escriu'}
        />
      )}
      {pantalla === 'estats' && (
        <EstatsErrors onCanviaPantalla={gestionaCanviPantalla} />
      )}
    </>
  )
}

export default App
