/* Pantalla del mode Signa (F02) connectada a l'API.
   Flux: pujar vídeo → gravar → processar (reconeixement) → editor de signes.
   Crea projecte (mode 'signa'), puja el fitxer, espera l'estat i carrega els
   segments amb els signes. Si l'API no respon, mostra avís i dades d'exemple. */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaPujada from '../components/ParlaPujada/ParlaPujada'
import ParlaGravacio from '../components/ParlaGravacio/ParlaGravacio'
import ParlaProcessant from '../components/ParlaProcessant/ParlaProcessant'
import SignaEditor from '../components/SignaEditor/SignaEditor'
import PermisosGravacio from '../components/PermisosGravacio/PermisosGravacio'
import ConsentimentGravacio from '../components/ConsentimentGravacio/ConsentimentGravacio'
import { crearProjecte, pujarFitxer, obtenirEstat, obtenirSegments } from '../api'
import './Signa.css'

const espera = (ms) => new Promise((resol) => setTimeout(resol, ms))

/* Converteix segons a "MM:SS" per a l'editor. */
function segonsAMmss(segons) {
  const mm = String(Math.floor(segons / 60)).padStart(2, '0')
  const ss = String(Math.round(segons % 60)).padStart(2, '0')
  return `${mm}:${ss}`
}

/* Normalitza les alternatives (poden arribar com a JSON text). */
function normalitzaSignes(signes) {
  return (signes || []).map((s) => {
    let alternatives
    if (typeof s.alternatives === 'string' && s.alternatives) {
      try {
        alternatives = JSON.parse(s.alternatives)
      } catch {
        alternatives = undefined
      }
    } else {
      alternatives = s.alternatives || undefined
    }
    return { id: s.id, glosa: s.glosa, alternatives }
  })
}

/* Capçalera del mode Signa (símbol blau + títol + descripció). */
function SignaCap({ desc }) {
  return (
    <div className="signa-cap">
      <svg
        className="signa-cap__simbol"
        viewBox="0 0 48 48"
        fill="none"
        aria-hidden="true"
        focusable="false"
      >
        <rect width="48" height="48" rx="8" fill="var(--color-signa)" />
        <circle cx="48" cy="48" r="30" fill="var(--color-fons)" />
      </svg>
      <h1 className="signa-cap__titol">Signa</h1>
      <p className="signa-cap__desc">{desc}</p>
    </div>
  )
}

/**
 * Pantalla completa del mode Signa amb connexió a l'API.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 * @param {Function} [props.onCompleta] — En acabar (anar a publicar)
 */
function Signa({ onCanviaPantalla, onCompleta }) {
  const [pas, setPas] = useState('pujada')
  const [projecteId, setProjecteId] = useState(null)
  const [frases, setFrases] = useState(null)
  const [errorApi, setErrorApi] = useState(null)

  async function processaFitxer(fitxer) {
    setErrorApi(null)
    setPas('processant')
    try {
      const projecte = await crearProjecte({ mode: 'signa', titol: 'Projecte nou' })
      setProjecteId(projecte.id)
      await pujarFitxer(projecte.id, fitxer)

      for (let i = 0; i < 20; i += 1) {
        await espera(1000)
        const estat = await obtenirEstat(projecte.id)
        if (estat.estat === 'llest' || estat.estat === 'error') break
      }

      const segments = await obtenirSegments(projecte.id)
      setFrases(
        segments.map((s) => ({
          id: s.id,
          inici: segonsAMmss(s.inici),
          text: s.text,
          signes: normalitzaSignes(s.signes),
        })),
      )
    } catch (error) {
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

  return (
    <div className="pantalla-signa" data-tema="clar">
      <BarraSuperior enCanviarPantalla={onCanviaPantalla} />

      <main className="pantalla-signa__main">
        {pas === 'pujada' && (
          <>
            <SignaCap desc="Puja un vídeo on surtis signant o grava'l ara amb la càmera. Reconeixem els signes d'un vocabulari tancat." />
            <ParlaPujada
              enTriaFitxer={gestionaTriaFitxer}
              enGrava={() => setPas('permisos')}
            />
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
            <SignaCap desc="Grava't signant davant la càmera. Mantén les mans dins del marc." />
            <ParlaGravacio
              enEnvia={gestionaEnviaGravacio}
              enTorna={() => setPas('pujada')}
            />
          </>
        )}

        {pas === 'processant' && (
          <>
            <SignaCap desc="Estem mirant els teus signes..." />
            <ParlaProcessant
              titol="Estem mirant els teus signes"
              desc="Trigarà uns 40 segons. Pots tancar aquesta pestanya: ho desem tot."
              passos={[
                { titol: 'Detectem les mans', icona: '✋' },
                { titol: 'Reconeixem els signes', icona: '🤟' },
                { titol: 'Escrivim els subtítols', icona: '✍' },
              ]}
              onCompletat={() => {}}
              onCancela={() => setPas('pujada')}
            />
          </>
        )}

        {pas === 'editor' && (
          <>
            <SignaCap desc="Revisa els signes que hem reconegut. On dubtem, tria l'opció correcta." />
            {errorApi && (
              <p className="pantalla-signa__avis" role="alert">
                ⚠️ {errorApi} Mostrem dades d'exemple.
              </p>
            )}
            <SignaEditor
              frases={frases ?? undefined}
              onDescripcio={() => {}}
              onPublicar={onCompleta}
            />
          </>
        )}
      </main>
    </div>
  )
}

export default Signa