/* Pantalla del mode Escriu (F03).
   Flux: escriure/enganxar text → "Fes-ho més clar" (llenguatge clar) → editor
   de frases amb proposta de veu. En continuar, el text editat es puja a l'API i
   el projecte queda a punt per publicar. */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import EscriuGuio from '../components/EscriuGuio/EscriuGuio'
import EscriuClar from '../components/EscriuClar/EscriuClar'
import EscriuEditor from '../components/EscriuEditor/EscriuEditor'
import CampTitol from '../components/CampTitol/CampTitol'
import { actualitzarSegment, crearProjecte, obtenirEstat, obtenirSegments, pujarText } from '../api'
import './Escriu.css'

/* El worker és asíncron: el text s'ha de convertir en segments abans de publicar. */
const espera = (ms) => new Promise((resolucio) => setTimeout(resolucio, ms))
const MAXIM_ESPERA_PROCESSAT_S = 60

/* Capçalera del mode Escriu (símbol menta + títol + descripció). */
function EscriuCap({ titol, desc }) {
  return (
    <div className="escribu-cap">
      <svg className="escribu-cap__simbol" viewBox="0 0 48 48" fill="none" aria-hidden="true" focusable="false">
        <rect width="48" height="48" rx="8" fill="var(--color-escriu)" />
        <circle cx="48" cy="48" r="30" fill="var(--color-fons)" />
      </svg>
      <h1 className="escribu-cap__titol">{titol}</h1>
      <p className="escribu-cap__desc">{desc}</p>
    </div>
  )
}

const TEXT_INICIAL =
  "El mercat municipal obrirà els diumenges a partir del mes de gener, d'acord " +
  "amb la resolució aprovada pel ple, amb l'objectiu de dinamitzar el comerç de " +
  'proximitat i facilitar la conciliació de les famílies del barri.'

/* Temps orientatiu per frase, amb la mateixa regla que el backend
   (processos/escriu.py): 15 caràcters per segon i un mínim d'1,2 s. El backend
   els recalcula en publicar; aquí només serveixen per situar-se a l'editor. */
const CARACTERS_PER_SEGON = 15
const MINIM_SEGONS_PER_FRASE = 1.2

function segonsAMmss(segons) {
  const total = Math.round(segons)
  const minuts = String(Math.floor(total / 60)).padStart(2, '0')
  const restants = String(total % 60).padStart(2, '0')
  return `${minuts}:${restants}`
}

/* Parteix el text en frases (punt, interrogació o exclamació) per a l'editor.
   Sense frases no es mostra res: l'editor cau a les seves d'exemple. */
function frasesDelText(text) {
  const trossos = (text.match(/[^.!?\n]+[.!?]*/g) || [])
    .map((tros) => tros.trim())
    .filter(Boolean)

  let inici = 0
  return trossos.map((tros, posicio) => {
    const frase = {
      id: posicio + 1,
      inici: segonsAMmss(inici),
      text: tros,
    }
    inici += Math.max(tros.length / CARACTERS_PER_SEGON, MINIM_SEGONS_PER_FRASE)
    return frase
  })
}

/* Títol del projecte a partir del text: la primera frase, escurçada si cal. */
function titolDelText(text) {
  const primera = (text || '').trim().split(/[.!?\n]/)[0].trim()
  if (!primera) return 'Projecte escrit'
  return primera.length > 60 ? `${primera.slice(0, 57)}…` : primera
}

/**
 * Pantalla completa del mode Escriu.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació entre pantalles
 * @param {Function} [props.onCompleta] — Continuar a publicar
 * @param {Function} [props.enProjecteCreat] — Callback quan l'API crea el projecte
 */
function Escriu({ onCanviaPantalla, onCompleta, enProjecteCreat }) {
  const [pas, setPas] = useState('guio')
  const [text, setText] = useState(TEXT_INICIAL)
  const [titol, setTitol] = useState('')
  const [enviant, setEnviant] = useState(false)
  const [error, setError] = useState(null)
  // Les frases de l'editor surten del que ha escrit la persona, no d'un exemple.
  const frases = frasesDelText(text)

  /* En acceptar les propostes, el text canvia i l'editor en surt amb les frases. */
  const gestionaContinuaClar = (textNou) => {
    if (textNou && textNou !== text) setText(textNou)
    setPas('editor')
  }

  /* Crea el projecte, hi puja el text editat i continua cap a publicar. */
  const gestionaPublicar = async (frasesEditades) => {
    if (enviant) return
    setError(null)
    setEnviant(true)
    try {
      const textFinal =
        Array.isArray(frasesEditades) && frasesEditades.length
          ? frasesEditades.map((frase) => frase.text).join(' ')
          : text
      const projecte = await crearProjecte('escriu', titol.trim() || titolDelText(textFinal))
      enProjecteCreat?.(projecte)
      await pujarText(projecte.id, textFinal)

      // El worker converteix el text en segments: cal esperar-lo abans de
      // publicar, o la pantalla de publicar no trobaria cap segment.
      let preparat = false
      for (let segon = 0; segon < MAXIM_ESPERA_PROCESSAT_S; segon += 1) {
        const estat = await obtenirEstat(projecte.id)
        if (estat.estat === 'llest') {
          preparat = true
          break
        }
        if (estat.estat === 'error') {
          throw new Error(estat.missatge || 'No hem pogut preparar el projecte.')
        }
        await espera(1000)
      }
      if (!preparat) {
        throw new Error('El projecte triga massa a preparar-se. Torna-ho a provar.')
      }

      // Desa les frases revisades i, si en tenen, com les ha de llegir la veu.
      if (Array.isArray(frasesEditades) && frasesEditades.length) {
        const segments = await obtenirSegments(projecte.id)
        const quants = Math.min(segments.length, frasesEditades.length)
        for (let index = 0; index < quants; index += 1) {
          const frase = frasesEditades[index]
          const canvis = { text: frase.text }
          if (frase.textVeu) canvis.text_veu = frase.textVeu
          await actualitzarSegment(projecte.id, segments[index].id, canvis)
        }
      }

      onCompleta?.()
    } catch (err) {
      setError(err.message || 'No hem pogut desar el text del projecte.')
    } finally {
      setEnviant(false)
    }
  }

  return (
    <div className="pantalla-escribu" data-tema="clar">
      <BarraSuperior
        variant="projecte"
        mode="escriu"
        titolProjecte={titol || 'Projecte nou'}
        pas={pas === 'editor' ? 1 : 0}
        enCanviarPantalla={onCanviaPantalla}
      />

      <main className="pantalla-escribu__main">
        {error && (
          <p className="pantalla-escribu__error" role="alert">
            {error}
          </p>
        )}

        {enviant && (
          <p className="pantalla-escribu__estat" role="status">
            Estem preparant el projecte…
          </p>
        )}

        {pas === 'guio' && (
          <>
            <EscriuCap
              titol="Escriu"
              desc="Escriu, enganxa o puja el teu text. El convertirem en veu, subtítols i lectura fàcil."
            />
            <CampTitol valor={titol} enCanviar={setTitol} />
            <EscriuGuio
              valor={text}
              enCanviar={setText}
              enRevisa={() => setPas('clar')}
              enContinua={() => setPas('editor')}
            />
          </>
        )}

        {pas === 'clar' && (
          <>
            <EscriuCap
              titol="Fes-ho més clar"
              desc="Et proposem canvis frase a frase. Tu decideixes quins et quedes."
            />
            <EscriuClar text={text} enContinua={gestionaContinuaClar} />
          </>
        )}

        {pas === 'editor' && (
          <>
            <EscriuCap
              titol="Frases"
              desc="Revisa les frases i decideix com les ha de dir la veu."
            />
            <EscriuEditor frases={frases.length ? frases : undefined} onPublicar={gestionaPublicar} />
          </>
        )}
      </main>
    </div>
  )
}

export default Escriu