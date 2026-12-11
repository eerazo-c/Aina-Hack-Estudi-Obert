/* Pantalla Parla completa: gestiona el flux del mode Parla (pujada → gravació → processament → editor). */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaCap from '../components/ParlaCap/ParlaCap'
import ParlaQuina from '../components/ParlaQuina/ParlaQuina'
import ParlaPujada from '../components/ParlaPujada/ParlaPujada'
import ParlaGravacio from '../components/ParlaGravacio/ParlaGravacio'
import ParlaProcessant from '../components/ParlaProcessant/ParlaProcessant'
import ParlaEditor from '../components/ParlaEditor/ParlaEditor'
import './Parla.css'

/**
 * Pantalla completa del mode Parla amb flux integrat.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Callback per navegar a altres pantalles
 * @param {string} [props.projecteTitol] — Títol del projecte actual
 * @param {Function} [props.onCompleta] — Callback quan es completa el procés Parla
 */
function Parla({ onCanviaPantalla, projecteTitol = 'Projecte nou', onCompleta }) {
  const [pas, setPas] = useState('pujada') // pujada | gravacio | processant | editor

  const gestionaPujada = () => setPas('pujada')
  const gestionaTriaFitxer = (fitxer) => {
    console.log('Fitxer triat:', fitxer.name)
    setPas('processant')
  }
  const gestionaIniciaGravacio = () => setPas('gravacio')
  const gestionaEnviaGravacio = (blob) => {
    console.log('Gravació rebuda:', blob.size, 'bytes')
    setPas('processant')
  }
  const gestionaTorna = () => setPas('pujada')
  const gestionaCompletatProcessament = () => setPas('editor')
  const gestionaCancelaProcessament = () => setPas('pujada')

  // Quan l'usuari desa o publica des de l'editor
  const gestionaDesaEditor = () => {
    console.log('Desa els subtítols')
    // Aquí aniria la crida al backend per desar els segments editats
    setPas('pujada') // o navegar a la pantalla de publicació
  }
  const gestionaPublicaDirecta = () => {
    console.log('Publica directament')
    onCompleta?.()
  }

  // Barra superior amb el nom del projecte
  const gestionaCanviaPantalla = (nova) => {
    if (nova === 'projectes') {
      gestionaPujada()
      onCanviaPantalla?.(nova)
    }
  }

  return (
    <div className="pantalla-parla" data-tema="clar">
      <BarraSuperior enCanviarPantalla={gestionaCanviaPantalla} />

      <main>
        {pas === 'pujada' && (
          <>
            <ParlaCap desc="Puja un vídeo on parlis o grava'l ara amb la càmera." />
            <ParlaPujada enTriaFitxer={gestionaTriaFitxer} enGrava={gestionaIniciaGravacio} />
            <ParlaQuina />
          </>
        )}

        {pas === 'gravacio' && (
          <>
            <ParlaCap desc="Grava't parlant davant la càmera. No cal bon maquillatge: només veu i paraules." />
            <ParlaGravacio enEnvia={gestionaEnviaGravacio} enTorna={gestionaTorna} />
          </>
        )}

        {pas === 'processant' && (
          <>
            <ParlaCap desc="Estem treballant en el teu vídeo..." />
            <ParlaProcessant onCompletat={gestionaCompletatProcessament} onCancela={gestionaCancelaProcessament} />
          </>
        )}

        {pas === 'editor' && (
          <>
            <ParlaCap desc="Revisa els subtítols que hem generat. Pots editar-los o afegir-hi el que falte." />
            <ParlaEditor onDesa={gestionaDesaEditor} onPublicar={gestionaPublicaDirecta} />
          </>
        )}
      </main>
    </div>
  )
}

export default Parla