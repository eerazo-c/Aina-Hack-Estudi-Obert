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
import CampTitol from '../components/CampTitol/CampTitol'
import { crearProjecte, pujarFitxer, obtenirEstat, obtenirSegments, actualitzarSegment, actualitzarSigne, urlVideoProjecte } from '../api'
import './Signa.css'

const espera = (ms) => new Promise((resol) => setTimeout(resol, ms))

/* Títol per defecte a partir del fitxer: el nom sense extensió. */
function titolDelFitxer(fitxer) {
  const nom = (fitxer?.name || '').replace(/\.[^.]+$/, '').trim()
  if (!nom || /^gravacio$/i.test(nom)) {
    return `Gravació del ${new Date().toLocaleDateString('ca-ES')}`
  }
  return nom.charAt(0).toUpperCase() + nom.slice(1)
}

/* MediaPipe analitza uns 26 ms per fotograma: un vídeo de 2 minuts triga més d'un minut.
   Es consulta l'estat fins a 3 minuts i s'atura abans si ja ha acabat o ha fallat. */
const MAXIM_ESPERA_S = 180

/* Converteix segons a "MM:SS" per a l'editor. */
function segonsAMmss(segons) {
  const mm = String(Math.floor(segons / 60)).padStart(2, '0')
  const ss = String(Math.round(segons % 60)).padStart(2, '0')
  return `${mm}:${ss}`
}

/* Normalitza les alternatives (poden arribar com a JSON text).
   Només els signes dubtosos obren el selector: si no, tots sortirien amb «?». */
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
    const dubte = Boolean(s.revisar) || s.glosa === '?'
    const opcions = Array.isArray(alternatives) && alternatives.length ? alternatives : undefined
    return { id: s.id, glosa: s.glosa, alternatives: dubte ? opcions : undefined }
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
 * @param {Function} [props.enProjecteCreat] — Callback quan l'API crea el projecte
 * @param {Function} [props.onCompleta] — En acabar (anar a publicar)
 */
function Signa({ onCanviaPantalla, enProjecteCreat, onCompleta }) {
  const [pas, setPas] = useState('pujada')
  const [titol, setTitol] = useState('')
  const [titolProjecte, setTitolProjecte] = useState('Projecte nou')
  const [projecteId, setProjecteId] = useState(null)
  const [frases, setFrases] = useState(null)
  const [errorApi, setErrorApi] = useState(null)

  async function processaFitxer(fitxer) {
    setErrorApi(null)
    setPas('processant')
    try {
      const projecte = await crearProjecte({
        mode: 'signa',
        titol: titol.trim() || titolDelFitxer(fitxer),
      })
      setTitolProjecte(projecte.titol)
      setProjecteId(projecte.id)
      enProjecteCreat?.(projecte)
      await pujarFitxer(projecte.id, fitxer)

      let estatFinal = null
      for (let i = 0; i < MAXIM_ESPERA_S; i += 1) {
        await espera(1000)
        const estat = await obtenirEstat(projecte.id)
        estatFinal = estat
        if (estat.estat === 'llest' || estat.estat === 'error') break
      }

      const segments = await obtenirSegments(projecte.id)
      // Si el processament ha fallat, es mostra el missatge del backend (en català).
      if (estatFinal?.estat === 'error') {
        setErrorApi(estatFinal.missatge || 'No hem pogut reconèixer els signes del vídeo.')
      }
      // Sense segments reconeguts, l'editor mostra les frases d'exemple.
      setFrases(
        segments.length
          ? segments.map((s) => ({
              id: s.id,
              inici: segonsAMmss(s.inici),
              // Els segons fan falta per saltar al moment del vídeo en triar un signe.
              iniciSegons: s.inici,
              text: s.text || '',
              signes: normalitzaSignes(s.signes),
            }))
          : null,
      )
    } catch (error) {
      setErrorApi(error.message || "No s'ha pogut connectar amb el servidor.")
    } finally {
      setPas('editor')
    }
  }

  /* Desa la glosa triada per al signe dubtós (PATCH /signes). Si falla, ho avisa
     sense tallar la revisió: la persona pot continuar triant la resta. */
  const gestionaTriarSigne = async (signeId, glosa) => {
    if (!projecteId || typeof signeId !== 'number') return
    try {
      await actualitzarSigne(projecteId, signeId, glosa)
    } catch (error) {
      setErrorApi(error.message || 'No hem pogut desar el signe triat.')
    }
  }

  /* Desa el text escrit a mà en un segment (per exemple, si el signe no és al vocabulari). */
  const gestionaEditarText = async (segmentId, text) => {
    if (!projecteId || typeof segmentId !== 'number') return
    try {
      await actualitzarSegment(projecteId, segmentId, { text })
    } catch (error) {
      setErrorApi(error.message || 'No hem pogut desar el text.')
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
      <BarraSuperior
        variant="projecte"
        mode="signa"
        titolProjecte={titolProjecte}
        pas={pas === 'editor' ? 1 : 0}
        enContinua={pas === 'editor' ? onCompleta : undefined}
        enCanviarPantalla={onCanviaPantalla}
      />

      <main className="pantalla-signa__main">
        {pas === 'pujada' && (
          <>
            <SignaCap desc="Puja un vídeo on surtis signant o grava'l ara amb la càmera. Reconeixem els signes d'un vocabulari tancat." />
            <CampTitol valor={titol} enCanviar={setTitol} />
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
              enTriar={gestionaTriarSigne}
              enEditarText={gestionaEditarText}
              videoUrl={projecteId ? urlVideoProjecte(projecteId) : undefined}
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