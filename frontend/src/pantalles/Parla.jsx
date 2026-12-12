/* Flux Parla: rep fitxer o gravació, encua el processament i obre l'editor amb dades reals. */

import { useEffect, useState } from 'react'
import { crearProjecte, editarSegment, obtenirEstat, obtenirSegments, pujaFitxer } from '../api.js'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaCap from '../components/ParlaCap/ParlaCap'
import ParlaQuina from '../components/ParlaQuina/ParlaQuina'
import ParlaPujada from '../components/ParlaPujada/ParlaPujada'
import ParlaGravacio from '../components/ParlaGravacio/ParlaGravacio'
import ParlaProcessant from '../components/ParlaProcessant/ParlaProcessant'
import ParlaEditor from '../components/ParlaEditor/ParlaEditor'
import './Parla.css'

function Parla({ onCanviaPantalla, projecteTitol = 'Projecte nou', projecte, onProjecteCreat, onCompleta }) {
  const [pas, setPas] = useState('pujada')
  const [projecteActual, setProjecteActual] = useState(projecte)
  const [segments, setSegments] = useState([])
  const [fitxerActual, setFitxerActual] = useState(null)
  const [urlPrevisualitzacio, setUrlPrevisualitzacio] = useState(null)
  const [estatProc, setEstatProc] = useState(null)
  const [error, setError] = useState(null)
  const [desant, setDesant] = useState(false)
  const fitxerEsVideo = fitxerActual?.type?.startsWith('video/')
    || /\.(mp4|mov|webm|m4v)$/i.test(fitxerActual?.name || '')

  useEffect(() => () => {
    if (urlPrevisualitzacio) URL.revokeObjectURL(urlPrevisualitzacio)
  }, [urlPrevisualitzacio])

  async function gestionaFitxer(fitxer) {
    if (!fitxer) return
    setError(null)
    setFitxerActual(fitxer)
    setUrlPrevisualitzacio(URL.createObjectURL(fitxer))
    setPas('processant')
    try {
      let projecteCreat = projecteActual
      if (!projecteCreat?.id) {
        projecteCreat = await crearProjecte('parla', projecteTitol)
        setProjecteActual(projecteCreat)
        onProjecteCreat?.(projecteCreat)
      }
      await pujaFitxer(projecteCreat.id, fitxer)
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
        if (resultat.estat === 'llest') {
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
    if (!projecteActual?.id) return
    setDesant(true)
    setError(null)
    try {
      await Promise.all(segmentsNous.map(segment =>
        desarSegment(projecteActual.id, segment),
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
        {pas === 'pujada' && <>
          <ParlaCap desc="Puja un vídeo o un àudio, o grava’l ara amb la càmera." />
          <ParlaPujada enTriaFitxer={gestionaFitxer} enGrava={() => setPas('gravacio')} />
          <ParlaQuina />
        </>}
        {pas === 'gravacio' && <>
          <ParlaCap desc="Grava’t parlant davant la càmera. Podràs revisar la gravació abans d’enviar-la." />
          <ParlaGravacio enEnvia={gestionaFitxer} enTorna={() => setPas('pujada')} />
        </>}
        {pas === 'processant' && <>
          <ParlaCap desc="Estem transcrivint el teu fitxer." />
          <ParlaProcessant estat={estatProc} titol="Estem transcrivint el teu fitxer" />
        </>}
        {pas === 'editor' && <>
          <ParlaCap desc="Revisa i desa els subtítols abans de publicar." />
          <ParlaEditor
            frases={segments}
            urlVideo={fitxerEsVideo ? urlPrevisualitzacio : null}
            desant={desant}
            onDesa={gestionaDesaEditor}
            onPublicar={gestionaPublicaEditor}
          />
        </>}
      </main>
    </div>
  )
}

async function desarSegment(idProjecte, segment) {
  return editarSegment(idProjecte, segment.id, {
    text: segment.text,
    inici: segment.inici,
    fi: segment.fi,
  })
}

export default Parla
