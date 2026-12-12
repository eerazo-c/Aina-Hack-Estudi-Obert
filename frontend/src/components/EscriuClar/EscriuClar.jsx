/* Pas 2 del mode Escriu: "Fes-ho més clar" (04.5.3).
   Demana al backend (POST /api/clar) una versió en frases curtes i ensenya la
   comparació Abans/Ara. Si el model no respon, es pot continuar amb el text
   original: la pantalla no bloqueja el flux. */

import { useEffect, useState } from 'react'
import { Button } from 'react-aria-components'
import { clarificarText } from '../../api'
import './EscriuClar.css'

/* Parteix el text en frases per aparellar-les amb les propostes del model. */
function frasesOriginals(text) {
  return (
    (text || '')
      .match(/[^.!?\n]+[.!?]*/g)
      ?.map((frase) => frase.trim())
      .filter(Boolean) ?? []
  )
}

/* Mitjana de paraules per frase, arrodonida. */
function mitjanaParaules(frases) {
  if (!frases.length) return 0
  const paraules = frases.reduce(
    (total, frase) => total + frase.split(/\s+/).filter(Boolean).length,
    0,
  )
  return Math.round(paraules / frases.length)
}

/**
 * Segon pas: revisió de llenguatge clar.
 * @param {Object} props
 * @param {string} [props.text] — Text original de la persona
 * @param {Function} [props.enContinua] — Continuar a l'editor (rep el text final)
 */
function EscriuClar({ text = '', enContinua }) {
  const [propostes, setPropostes] = useState([])
  const [acceptades, setAcceptades] = useState({})
  const [carregant, setCarregant] = useState(true)
  const [error, setError] = useState(null)

  /* Les propostes arriben del backend; aquesta pantalla no edita el text, així
     que la petició es fa una vegada per text (el component es munta de nou en
     tornar-hi des del guió). */
  useEffect(() => {
    let vigent = true
    clarificarText(text)
      .then((resposta) => {
        if (!vigent) return
        const originals = frasesOriginals(text)
        const frases = Array.isArray(resposta?.frases) ? resposta.frases : []
        const noves = frases.map((ara, index) => ({
          id: index + 1,
          abans: originals[index] || '',
          ara,
        }))
        setPropostes(noves)
        setAcceptades(Object.fromEntries(noves.map((proposta) => [proposta.id, true])))
      })
      .catch((err) => {
        if (vigent) setError(err.message || 'No hem pogut demanar les propostes.')
      })
      .finally(() => {
        if (vigent) setCarregant(false)
      })
    return () => {
      vigent = false
    }
  }, [text])

  const originals = frasesOriginals(text)
  const frasesClares = propostes.map((proposta) => proposta.ara)

  const alterna = (id) => {
    setAcceptades((prev) => ({ ...prev, [id]: !prev[id] }))
  }

  const gestionaContinua = () => {
    const triades = propostes
      .filter((proposta) => acceptades[proposta.id])
      .map((proposta) => proposta.ara)
    enContinua?.(triades.length ? triades.join(' ') : text)
  }

  return (
    <div className="escribu-clar">
      {/* Com es llegeix */}
      <section className="escribu-clar__llegir">
        <p className="escribu-clar__llegir-titol">Llenguatge clar · model d'Aina</p>

        {carregant && (
          <p className="escribu-clar__estat" role="status">
            Estem preparant les propostes…
          </p>
        )}

        {error && (
          <p className="escribu-clar__error" role="alert">
            No hem pogut demanar propostes: {error} Pots continuar amb el teu text.
          </p>
        )}

        {!carregant && !error && propostes.length > 0 && (
          <>
            <div className="escribu-clar__llegir-metriques">
              <span className="escribu-clar__metrica escribu-clar__metrica--abans">
                Abans: {mitjanaParaules(originals)} paraules per frase
              </span>
              <span className="escribu-clar__metrica escribu-clar__metrica--ara">
                Ara: {mitjanaParaules(frasesClares)} paraules per frase
              </span>
            </div>
            <p className="escribu-clar__nota">
              Les propostes les fa el model de text de l'API d'Aina. Tu decideixes
              quines et quedes.
            </p>
          </>
        )}
      </section>

      {/* Propostes */}
      {propostes.length > 0 && (
        <ul className="escribu-clar__llista">
          {propostes.map((proposta) => (
            <li key={proposta.id} className="escribu-clar__proposta">
              <div className="escribu-clar__comparacio">
                {proposta.abans && (
                  <div className="escribu-clar__abans">
                    <span className="escribu-clar__etiqueta">Abans</span>
                    <p>{proposta.abans}</p>
                  </div>
                )}
                <div className="escribu-clar__ara">
                  <span className="escribu-clar__etiqueta escribu-clar__etiqueta--ara">Ara</span>
                  <p>{proposta.ara}</p>
                </div>
              </div>
              <Button
                className={`escribu-clar__toggle ${
                  acceptades[proposta.id] ? 'escribu-clar__toggle--triada' : ''
                }`}
                onPress={() => alterna(proposta.id)}
                aria-pressed={acceptades[proposta.id]}
              >
                {acceptades[proposta.id] ? '✓ Queda-me-la' : 'Descarta'}
              </Button>
            </li>
          ))}
        </ul>
      )}

      {/* Continua */}
      <div className="escribu-clar__accions">
        <Button className="escribu-clar__continua" onPress={gestionaContinua}>
          Continua a l'editor
        </Button>
      </div>
    </div>
  )
}

export default EscriuClar