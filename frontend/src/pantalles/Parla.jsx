/* Flux Parla: puja o grava, transcriu l’àudio i obre l’editor amb els segments reals. */

import { useEffect, useState } from 'react'
import { crearProjecte, editarSegment, obtenirEstat, obtenirSegments, obtenirUrlAudio, pujaFitxer } from '../api.js'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaCap from '../components/ParlaCap/ParlaCap'
import ParlaQuina from '../components/ParlaQuina/ParlaQuina'
import ParlaPujada from '../components/ParlaPujada/ParlaPujada'
import ParlaGravacio from '../components/ParlaGravacio/ParlaGravacio'
import ParlaProcessant from '../components/ParlaProcessant/ParlaProcessant'
import ParlaEditor from '../components/ParlaEditor/ParlaEditor'
import './Parla.css'

function Parla({ onCanviaPantalla, projecteTitol = 'Projecte nou', projecte, enProjecteCreat, onCompleta }) {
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
        projecteCreat = await crearProjecte('parla', projecteTitol)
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
        if (resultat.estat === 'llest' || resultat.estat === 'completat') {
          const segmentsCarregats = await obtenirSegments(projecteActual.id)
          if (actiu) {
            setSegments(segmentsCarregats)
            setPas('editor')
          }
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
      <BarraSuperior enCanviarPantalla={gestionaNavegacio} />
      <main>
        {error && <p className="parla__error" role="alert">{error}</p>}
        {(pas === 'pujada' || pas === 'gravacio') && <>
          <ParlaCap desc="Puja un vídeo o un àudio, o grava’l ara amb la càmera." />
          {pas === 'pujada' ? (
            <ParlaPujada enTriaFitxer={gestionaFitxer} enGrava={() => setPas('gravacio')} />
          ) : (
            <ParlaGravacio enEnvia={gestionaFitxer} enTorna={() => setPas('pujada')} />
          )}
          <ParlaQuina />
        </>}
        {(pas === 'pujant' || pas === 'processant') && <>
          <ParlaCap desc="Estem transcrivint el teu fitxer amb Whisper." />
          <ParlaProcessant estat={pas === 'pujant' ? { estat: 'pujant', missatge: 'Pujant el fitxer…' } : estatProc} titol="Estem transcrivint el teu fitxer" />
        </>}
        {pas === 'editor' && <>
          <ParlaCap desc="Revisa i desa els subtítols abans de publicar." />
          <ParlaEditor
            frases={segments}
            urlVideo={fitxerEsVideo ? urlOriginal : null}
            urlAudio={!fitxerEsVideo ? urlOriginal : null}
            desant={desant}
            onDesa={gestionaDesaEditor}
            onPublicar={gestionaPublicaEditor}
          />
        </>}
      </main>
    </div>
  )
}

export default Parla
