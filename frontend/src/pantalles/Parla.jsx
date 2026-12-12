/* Flux de parla: pujada, transcripció, glossari, revisió i exportació de subtítols. */
import { useEffect, useMemo, useRef, useState } from 'react'
import { Button, TextField } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaCap from '../components/ParlaCap/ParlaCap'
import { actualitzarGlossari, crearProjecte, obtenirEstat, obtenirSegments, pujarFitxer, urlAudio, urlSubtitols } from '../serveis/api'
import './Parla.css'

function Parla({ onCanviaPantalla, projecteTitol = 'Projecte nou', onCompleta }) {
  const [titol, setTitol] = useState(projecteTitol)
  const [fitxer, setFitxer] = useState(null)
  const [projecte, setProjecte] = useState(null)
  const [estat, setEstat] = useState('')
  const [missatge, setMissatge] = useState('')
  const [segments, setSegments] = useState([])
  const [parelles, setParelles] = useState([{ original: '', correcte: '' }])
  const [temps, setTemps] = useState(0)
  const audio = useRef(null)
  const glossari = useMemo(() => Object.fromEntries(parelles.filter((p) => p.original.trim()).map((p) => [p.original.trim(), p.correcte.trim()])), [parelles])

  useEffect(() => {
    if (!projecte?.id || !['encuat', 'processant'].includes(estat)) return undefined
    let actiu = true
    const consultar = async () => {
      try {
        const resultat = await obtenirEstat(projecte.id)
        if (!actiu) return
        setEstat(resultat.estat)
        setMissatge(resultat.missatge)
        if (['llest', 'completat'].includes(resultat.estat)) setSegments(await obtenirSegments(projecte.id))
      } catch (error) { if (actiu) { setEstat('error'); setMissatge(error.message) } }
    }
    const interval = setInterval(consultar, 2000)
    consultar()
    return () => { actiu = false; clearInterval(interval) }
  }, [projecte, estat])

  const gestionaPuja = async () => {
    try {
      setMissatge('')
      const nouProjecte = await crearProjecte(titol, glossari)
      setProjecte(nouProjecte)
      const resposta = await pujarFitxer(nouProjecte.id, fitxer)
      setEstat(resposta.estat)
      setMissatge('Àudio encuat per processar.')
    } catch (error) { setEstat('error'); setMissatge(error.message) }
  }
  const gestionaGlossari = async () => {
    try {
      await actualitzarGlossari(projecte.id, glossari)
      setSegments(await obtenirSegments(projecte.id))
      setMissatge('Glossari actualitzat.')
    } catch (error) { setMissatge(error.message) }
  }
  const formataTemps = (segons) => `${String(Math.floor(segons / 60)).padStart(2, '0')}:${String(Math.floor(segons % 60)).padStart(2, '0')}`
  const segmentActiu = segments.find((s) => temps >= (s.inici ?? s.start) && temps < (s.fi ?? s.end))

  return <div className="pantalla-parla" data-tema="clar"><BarraSuperior enCanviarPantalla={onCanviaPantalla}/><main>
    <ParlaCap desc="Transcriu l’àudio en català, revisa els subtítols i exporta’ls."/>
    {!projecte && <section className="parla-flux">
      <label>Nom del projecte<input value={titol} onChange={(e) => setTitol(e.target.value)} /></label>
      <label className="parla-drop">Arrossega un àudio aquí o tria un fitxer
        <input type="file" accept="audio/wav,audio/mpeg,audio/ogg,.wav,.mp3,.ogg" onChange={(e) => setFitxer(e.target.files?.[0] || null)} />
      </label>
      <details><summary>Glossari</summary>{parelles.map((p, i) => <div className="parla-parella" key={i}>
        <input aria-label="Terme original" placeholder="Terme original" value={p.original} onChange={(e) => setParelles((llista) => llista.map((x, n) => n === i ? { ...x, original: e.target.value } : x))}/>
        <input aria-label="Terme correcte" placeholder="Terme correcte" value={p.correcte} onChange={(e) => setParelles((llista) => llista.map((x, n) => n === i ? { ...x, correcte: e.target.value } : x))}/>
      </div>)}<Button onPress={() => setParelles((p) => [...p, { original: '', correcte: '' }])}>Afegeix terme</Button></details>
      <Button isDisabled={!fitxer || !titol.trim()} onPress={gestionaPuja}>Transcriu l’àudio</Button>
    </section>}
    {missatge && <p role="status">{missatge}</p>}
    {['encuat', 'processant'].includes(estat) && <p aria-live="polite">{estat === 'encuat' ? 'En cua…' : 'Processant àudio amb Whisper-ca…'}</p>}
    {estat === 'error' && <p role="alert">No s’ha pogut transcriure l’àudio: {missatge}</p>}
    {segments.length > 0 && <section className="parla-resultat">
      <audio ref={audio} controls src={urlAudio(projecte.id)} onTimeUpdate={(e) => setTemps(e.currentTarget.currentTime)} aria-label="Àudio original"/>
      <div className="parla-exporta"><a href={urlSubtitols(projecte.id, 'srt')}>Descarrega .srt</a><a href={urlSubtitols(projecte.id, 'vtt')}>Descarrega .vtt</a></div>
      <details><summary>Actualitza el glossari</summary>{parelles.map((p, i) => <div className="parla-parella" key={i}><input aria-label="Terme original" value={p.original} onChange={(e) => setParelles((ll) => ll.map((x,n) => n===i?{...x,original:e.target.value}:x))}/><input aria-label="Terme correcte" value={p.correcte} onChange={(e) => setParelles((ll) => ll.map((x,n) => n===i?{...x,correcte:e.target.value}:x))}/></div>)}<Button onPress={gestionaGlossari}>Aplica glossari</Button></details>
      <ol className="parla-segments">{segments.map((s, i) => <li key={s.id ?? i} className={segmentActiu === s ? 'parla-segment parla-segment--actiu' : 'parla-segment'}><button onClick={() => { audio.current.currentTime = s.inici ?? s.start; audio.current.play() }}><span>{formataTemps(s.inici ?? s.start)} – {formataTemps(s.fi ?? s.end)}</span><span>{s.text}</span><small>Bloc: màxim 2 línies · 37 caràcters per línia</small></button></li>)}</ol>
      <Button onPress={onCompleta}>Continua a publicar</Button>
    </section>}
  </main></div>
}
export default Parla
