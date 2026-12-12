/* App principal: gestiona la navegacio entre pantalles
   (Portada > Onboarding > Inici > Parla/Signa/Escriu > Publicar > Resultat > Pagina Oberta). */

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
import Resultat from './pantalles/Resultat'
import PaginaOberta from './pantalles/PaginaOberta'
import EstatsErrors from './pantalles/EstatsErrors'
import { useProjecte } from './hooks/useProjecte'
import './App.css'

function App() {
  const [pantalla, setPantalla] = useState('portada')
  // Pestanya amb què s'obre el perfil (des del botó Aa es demana «ajustos»).
  const [pestanyaPerfil, setPestanyaPerfil] = useState('perfil')
  // El projecte obert es conserva entre pantalles: Parla, Signa o Escriu hi desen
  // el projecte que crea l'API i Publicar i Resultat el tornen a llegir.
  const { projecte, desaProjecte, actualitzaProjecte } = useProjecte()

  const gestionaCanviPantalla = (novaPantalla, nouProjecte) => {
    // «Nou projecte» de la barra: si no arriba cap projecte, en creem un de buit.
    const projecteDesti =
      nouProjecte || (novaPantalla === 'parla' ? { titol: 'Projecte nou', mode: 'parla' } : null)
    if (projecteDesti) desaProjecte(projecteDesti)
    if (novaPantalla === 'perfil') {
      let pestanya = 'perfil'
      try {
        if (window.sessionStorage.getItem('estudi-obert-ajustos')) {
          pestanya = 'ajustos'
          window.sessionStorage.removeItem('estudi-obert-ajustos')
        }
      } catch {
        // Sense emmagatzematge: s'obre la pestanya de perfil.
      }
      setPestanyaPerfil(pestanya)
    }
    setPantalla(novaPantalla)
  }

  const gestionaEndavant = () => gestionaCanviPantalla('onboarding')
  const gestionaOnboardingCompletat = () => gestionaCanviPantalla('inici')

  // Des de la pantalla d'inici, el mode triat obre el seu flux
  const gestionaTriarMode = (mode) => {
    gestionaCanviPantalla(mode, { titol: 'Projecte nou', mode })
  }

  // "Mira com funciona": desplac\u0327a fins a la seccio "Com funciona"
  const gestionaMiraComFunciona = () => {
    const el = document.getElementById('com-funciona')
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  const gestionaSeleccionarProjecte = (projecteTriat) => {
    // Un projecte ja publicat s'obre al resultat: enllaç, QR i descàrregues.
    if (projecteTriat?.estat === 'publicat') {
      desaProjecte(projecteTriat)
      setPantalla('resultat')
      return
    }
    const desti =
      projecteTriat?.mode === 'signa'
        ? 'signa'
        : projecteTriat?.mode === 'escriu'
          ? 'escriu'
          : 'parla'
    gestionaCanviPantalla(desti, projecteTriat)
  }

  // «Edita» del resultat: obre l'editor del mode, encara que el projecte estigui publicat.
  const gestionaObrirEditor = (projecteTriat) => {
    if (!projecteTriat?.id) return
    const desti =
      projecteTriat.mode === 'signa'
        ? 'signa'
        : projecteTriat.mode === 'escriu'
          ? 'escriu'
          : 'parla'
    desaProjecte(projecteTriat)
    setPantalla(desti)
  }

  const gestionaCompletaSigna = () => gestionaCanviPantalla('publicar')
  const gestionaCompletaEscriu = () => gestionaCanviPantalla('publicar')
  const gestionaCompletaParla = () => gestionaCanviPantalla('publicar')
  const gestionaNovaProjecte = () =>
    gestionaCanviPantalla('parla', { titol: 'Projecte nou', mode: 'parla' })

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
          pestanyaInicial={pestanyaPerfil}
        />
      )}
      {pantalla === 'parla' && (
        <Parla
          onCanviaPantalla={gestionaCanviPantalla}
          projecteTitol={projecte?.titol || 'Projecte nou'}
          projecte={projecte}
          enProjecteCreat={desaProjecte}
          onCompleta={gestionaCompletaParla}
        />
      )}
      {pantalla === 'signa' && (
        <Signa
          onCanviaPantalla={gestionaCanviPantalla}
          projecte={projecte}
          enProjecteCreat={desaProjecte}
          onCompleta={gestionaCompletaSigna}
        />
      )}
      {pantalla === 'escriu' && (
        <Escriu
          onCanviaPantalla={gestionaCanviPantalla}
          projecte={projecte}
          enProjecteCreat={desaProjecte}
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
      {pantalla === 'resultat' && (
        <Resultat
          projecte={projecte}
          enCanviarPantalla={gestionaCanviPantalla}
          enEdita={() => gestionaObrirEditor(projecte)}
          enTornar={() => gestionaCanviPantalla('publicar')}
          enNouProjecte={() => gestionaCanviPantalla('inici')}
          enVeurePagina={() => gestionaCanviPantalla('pagina_oberta')}
        />
      )}
      {pantalla === 'pagina_oberta' && (
        <PaginaOberta projecte={projecte || undefined} teVideo={projecte?.mode !== 'escriu'} />
      )}
      {pantalla === 'estats' && <EstatsErrors onCanviaPantalla={gestionaCanviPantalla} />}
    </>
  )
}

export default App
