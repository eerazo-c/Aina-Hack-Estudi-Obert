/* Pantalla Parla connectada a l'API: crear projecte → pujar fitxer → esperar
   l'estat → carregar segments → editor. Si el backend no respon, mostra un avís
   i segueix amb dades d'exemple perquè la demo no es trenqui. */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaCap from '../components/ParlaCap/ParlaCap'
import ParlaQuina from '../components/ParlaQuina/ParlaQuina'
import ParlaPujada from '../components/ParlaPujada/ParlaPujada'
import ParlaGravacio from '../components/ParlaGravacio/ParlaGravacio'
import ParlaProcessant from '../components/ParlaProcessant/ParlaProcessant'
import ParlaEditor from '../components/ParlaEditor/ParlaEditor'
import PermisosGravacio from '../components/PermisosGravacio/PermisosGravacio'
import ConsentimentGravacio from '../components/ConsentimentGravacio/ConsentimentGravacio'
import { crearProjecte, pujarFitxer, obtenirEstat, obtenirSegments } from '../api'
import './Parla.css'

const espera = (ms) => new Promise((resol) => setTimeout(resol, ms))

/**
 * Pantalla completa del mode Parla amb flux integrat i connexió a l'API.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació entre pantalles
 * @param {string} [props.projecteTitol] — Títol del projecte
 * @param {Function} [props.onCompleta] — En acabar (anar a publicar)
 */
function Parla({ onCanviaPantalla, projecteTitol = 'Projecte nou', onCompleta }) {
  const [pas, setPas] = useState('pujada') // pujada | gravacio | processant | editor
  const [projecteId, setProjecteId] = useState(null)
  const [frases, setFrases] = useState(null)
  const [errorApi, setErrorApi] = useState(null)

  // Crea el projecte, puja el fitxer i espera el processament.
  async function processaFitxer(fitxer) {
    setErrorApi(null)
    setPas('processant')
    try {
      const projecte = await crearProjecte({ mode: 'parla', titol: projecteTitol })
      setProjecteId(projecte.id)
      await pujarFitxer(projecte.id, fitxer)

      // Esperem el worker (màxim ~20 s).
      for (let i = 0; i < 20; i += 1) {
        await espera(1000)
        const estat = await obtenirEstat(projecte.id)
        if (estat.estat === 'llest' || estat.estat === 'error') break
      }

      const segments = await obtenirSegments(projecte.id)
      setFrases(
        segments.map((s) => ({
          id: s.id,
          inici: s.inici,
          fi: s.fi,
          text: s.text,
          dubte: s.dubte ?? null,
        })),
      )
    } catch (error) {
      // Fallback: no trenquem la demo si l'API no respon.
      setErrorApi(error.message || "No s'ha pogut connectar amb el servidor.")
    } finally {
      setPas('editor')
    }
  }

  const gestionaTriaFitxer = (fitxer) => {
    if (fitxer) processaFitxer(fitxer)
  }

  const gestionaEnviaGravacio = (blob) => {
    const fitxer = new File([blob], 'gravacio.webm', {
      type: blob.type || 'video/webm',
    })
    processaFitxer(fitxer)
  }

  const gestionaIniciaGravacio = () => setPas('permisos')
  const gestionaTorna = () => {
    setErrorApi(null)
    setPas('pujada')
  }
  const gestionaCancelaProcessament = () => {
    setErrorApi(null)
    setPas('pujada')
  }

  const gestionaDesaEditor = () => {
    // Properament: actualitzarSegment per a cada frase editada.
    console.log('Desar segments del projecte', projecteId)
  }
  const gestionaPublicaDirecta = () => onCompleta?.()

  const gestionaCanviaPantalla = (nova) => {
    if (nova === 'projectes') {
      setPas('pujada')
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

        {pas === 'permisos' && (
          <PermisosGravacio
            enDonaPermis={() => setPas('consentiment')}
            enAraNo={() => setPas('pujada')}
          />
        )}

        {pas === 'consentiment' && (
          <ConsentimentGravacio
            enAccepta={() => setPas('gravacio')}
            enAraNo={() => setPas('pujada')}
          />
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
            <ParlaProcessant
              onCompletat={() => {}}
              onCancela={gestionaCancelaProcessament}
            />
          </>
        )}

        {pas === 'editor' && (
          <>
            <ParlaCap desc="Revisa els subtítols que hem generat. Pots editar-los o afegir-hi el que falte." />
            {errorApi && (
              <p className="pantalla-parla__avis" role="alert">
                ⚠️ {errorApi} Mostrem dades d'exemple.
              </p>
            )}
            <ParlaEditor
              frases={frases ?? undefined}
              onDesa={gestionaDesaEditor}
              onPublicar={gestionaPublicaDirecta}
            />
          </>
        )}
      </main>
    </div>
  )
}

export default Parla
