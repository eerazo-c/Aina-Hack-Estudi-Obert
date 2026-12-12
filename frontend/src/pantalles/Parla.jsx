/* Flux Parla: puja o grava, transcriu l’àudio i obre l’editor amb els segments reals. */

import { useEffect, useState } from 'react'
import { crearProjecte, editarSegment, obtenirEstat, obtenirSegments, obtenirUrlAudio, pujaFitxer } from '../api.js'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaCap from '../components/ParlaCap/ParlaCap'
import ParlaQuina from '../components/ParlaQuina/ParlaQuina'
import ParlaPujada from '../components/ParlaPujada/ParlaPujada'
import CapturaGravacio from '../components/CapturaGravacio/CapturaGravacio'
import ParlaProcessant from '../components/ParlaProcessant/ParlaProcessant'
import EditorSubtitols from '../components/EditorSubtitols/EditorSubtitols'
import './Parla.css'

/* Títol per defecte a partir del fitxer: el nom sense extensió és millor que
   «Projecte nou», que és el que es veuria a la Pàgina Oberta. */
function titolDelFitxer(fitxer) {
  const nom = (fitxer?.name || '').replace(/\.[^.]+$/, '').trim()
  if (!nom || /^gravacio$/i.test(nom)) {
    return `Gravació del ${new Date().toLocaleDateString('ca-ES')}`
  }
  return nom.charAt(0).toUpperCase() + nom.slice(1)
}

function Parla({ onCanviaPantalla, projecte, enProjecteCreat, onCompleta }) {
  const [pas, setPas] = useState(projecte?.id ? 'processant' : 'pujada')
  const [projecteActual, setProjecteActual] = useState(projecte)
  const [segments, setSegments] = useState([])
  const [fitxerActual, setFitxerActual] = useState(null)
  const [urlPrevisualitzacio, setUrlPrevisualitzacio] = useState(null)
  const [estatProc, setEstatProc] = useState(null)
  const [error, setError] = useState(null)
  const [desant, setDesant] = useState(false)

  const fitxerEsVideo = fitxerActual?.type?.startsWith('video/')
    || /\.(mp4|mov|webm|m4v)$/i.test(fitxerActual?.name || '')
  const urlOriginal = urlPrevisualitzacio
    || (projecteActual?.id ? obtenirUrlAudio(projecteActual.id) : null)

  useEffect(() => () => {
    if (urlPrevisualitzacio) URL.revokeObjectURL(urlPrevisualitzacio)
  }, [urlPrevisualitzacio])

  async function gestionaFitxer(fitxer) {
    if (!fitxer) return
    setError(null)
    setFitxerActual(fitxer)
    setUrlPrevisualitzacio(URL.createObjectURL(fitxer))
    setPas('pujant')
    try {
      let projecteCreat = projecteActual
      if (!projecteCreat?.id) {
        projecteCreat = await crearProjecte('parla', titolDelFitxer(fitxer))
        setProjecteActual(projecteCreat)
        enProjecteCreat?.(projecteCreat)
      }
      await pujaFitxer(projecteCreat.id, fitxer)
      setPas('processant')
    } catch (err) {
      setError(err.message)
      setPas('pujada')
    }
  }

  useEffect(() => {
    if (pas !== 'processant' || !projecteActual?.id) return undefined
    let actiu = true
    let temporitzador

    async function consultarEstat() {
      try {
        const resultat = await obtenirEstat(projecteActual.id)
        if (!actiu) return
        setEstatProc(resultat)
        if (resultat.estat === 'llest' || resultat.estat === 'completat'
            || resultat.estat === 'publicat') {
          const segmentsCarregats = await obtenirSegments(projecteActual.id)
          if (actiu) {
            setSegments(segmentsCarregats)
            setPas('editor')
          }
        } else if (resultat.estat === 'creat') {
          // Projecte sense fitxer: torna a la pujada en lloc de consultar per sempre.
          if (actiu) setPas('pujada')
        } else if (resultat.estat === 'error') {
          setError(resultat.missatge || 'No s’ha pogut processar el fitxer.')
          setPas('pujada')
        } else {
          temporitzador = window.setTimeout(consultarEstat, 1000)
        }
      } catch (err) {
        if (actiu) {
          setError(err.message)
          setPas('pujada')
        }
      }
    }

    consultarEstat()
    return () => {
      actiu = false
      window.clearTimeout(temporitzador)
    }
  }, [pas, projecteActual?.id])

  function gestionaNavegacio(novaPantalla) {
    if (novaPantalla === 'projectes') {
      setPas('pujada')
      onCanviaPantalla?.(novaPantalla)
    }
  }

  async function gestionaDesaEditor(segmentsNous) {
    if (!projecteActual?.id) return false
    setDesant(true)
    setError(null)
    try {
      await Promise.all(segmentsNous.map(segment =>
        editarSegment(projecteActual.id, segment.id, {
          text: segment.text,
          inici: segment.inici,
          fi: segment.fi,
        }),
      ))
      return true
    } catch (err) {
      setError(err.message)
      return false
    } finally {
      setDesant(false)
    }
  }

  function gestionaPublicaEditor() {
    onCompleta?.(projecteActual)
  }

  return (
    <div className="pantalla-parla" data-tema="clar">
      <BarraSuperior
        variant="projecte"
        mode="parla"
        titolProjecte={projecteActual?.titol || 'Projecte nou'}
        pas={pas === 'editor' ? 1 : 0}
        enContinua={pas === 'editor' ? gestionaPublicaEditor : undefined}
        enCanviarPantalla={gestionaNavegacio}
      />

      {error && <p className="parla__error" role="alert">{error}</p>}

      {(pas === 'pujada' || pas === 'gravacio') ? (
        <main className="pantalla-captura pantalla-captura--parla">
          <section className="pantalla-captura__cap">
            <ParlaCap desc="Puja un vídeo on parlis o grava'l ara amb la càmera." />
            <ParlaQuina mode="parla" />
            {pas === 'gravacio' && (
              <section className="pantalla-captura__consells">
                <h2>Consells</h2>
                <ul>
                  <li>Mira a la càmera i parla a poc a poc.</li>
                  <li>Busca un lloc amb poc soroll.</li>
                  <li>Posa't a una distància que et vegi bé.</li>
                </ul>
              </section>
            )}
          </section>

          <section className="pantalla-captura__mitja">
            {pas === 'pujada' ? (
              <ParlaPujada
                mode="parla"
                enTriaFitxer={gestionaFitxer}
                enGrava={() => setPas('gravacio')}
              />
            ) : (
              <CapturaGravacio
                mode="parla"
                enEnvia={gestionaFitxer}
                enTorna={() => setPas('pujada')}
              />
            )}
          </section>
        </main>
      ) : (
        <main>
          {(pas === 'pujant' || pas === 'processant') && (
            <ParlaProcessant
              mode="parla"
              titol="Estem escoltant el teu vídeo"
              actiu={pas === 'pujant' ? 0 : 1}
              estat={pas === 'pujant' ? { missatge: 'Pujant el fitxer…' } : estatProc}
            />
          )}
          {pas === 'editor' && (
            <EditorSubtitols
              frases={segments}
              urlVideo={fitxerEsVideo ? urlOriginal : null}
              urlAudio={!fitxerEsVideo ? urlOriginal : null}
              desant={desant}
              onDesa={gestionaDesaEditor}
              onPublicar={gestionaPublicaEditor}
            />
          )}
        </main>
      )}
    </div>
  )
}

export default Parla
