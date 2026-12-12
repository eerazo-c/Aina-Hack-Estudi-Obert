/* Pas 1 del mode Escriu: escriure/enganxar el text (04.5.1_Escriu_Guio).
   Full de text + "Què passarà" (3 passos) + "Proposta més clara" + peu.
   També permet pujar .txt, .docx i .odt: el backend en treu el text pla. El PDF
   necessita una dependència que l'equip encara no ha aprovat. */

import { useRef, useState } from 'react'
import { TextField, TextArea, Label, Button } from 'react-aria-components'
import { importarDocument } from '../../api'
import './EscriuGuio.css'

const PASSOS = [
  'Llegim el teu text i el partim en frases.',
  'Et proposem com fer-lo més clar.',
  'En fem veu, subtítols i lectura fàcil.',
]

/**
 * Primer pas del mode Escriu.
 * @param {Object} props
 * @param {string} props.valor — Text actual
 * @param {Function} props.enCanviar — Callback en canviar el text
 * @param {Function} [props.enContinua] — "Continua a l'editor"
 * @param {Function} [props.enRevisa] — "Revisa-les" (anar a Fes-ho més clar)
 */
function EscriuGuio({ valor, enCanviar, enContinua, enRevisa }) {
  const inputFitxer = useRef(null)
  const [errorFitxer, setErrorFitxer] = useState(null)
  const [carregantFitxer, setCarregantFitxer] = useState(false)

  /* El text del document el treu el backend: .txt, .docx i .odt. */
  const gestionaFitxer = async (esdeveniment) => {
    const fitxer = esdeveniment.target.files?.[0]
    esdeveniment.target.value = ''
    if (!fitxer) return

    setErrorFitxer(null)
    setCarregantFitxer(true)
    try {
      const dades = await importarDocument(fitxer)
      const contingut = (dades?.text || '').trim()
      if (!contingut) {
        setErrorFitxer('El document no té text.')
        return
      }
      enCanviar(contingut)
    } catch (error) {
      setErrorFitxer(error.message || 'No hem pogut llegir el fitxer.')
    } finally {
      setCarregantFitxer(false)
    }
  }

  return (
    <div className="escribu-guio">
      {/* Què passarà */}
      <section className="escribu-guio__quina">
        <h2 className="escribu-guio__quina-titol">Què passarà</h2>
        <ol className="escribu-guio__passos">
          {PASSOS.map((p, i) => (
            <li key={i} className="escribu-guio__pas">
              <span className="escribu-guio__pas-num" aria-hidden="true">{i + 1}</span>
              <span>{p}</span>
            </li>
          ))}
        </ol>
      </section>

      {/* Full de text */}
      <TextField
        className="escribu-guio__full"
        value={valor}
        onChange={enCanviar}
      >
        <Label className="escribu-guio__full-label">El teu text</Label>
        <TextArea className="escribu-guio__area" rows={8} />
      </TextField>

      {/* Pujar un document (l'alternativa a enganxar-lo) */}
      <div className="escribu-guio__fitxer">
        <Button
          className="escribu-guio__boto"
          onPress={() => inputFitxer.current?.click()}
          isDisabled={carregantFitxer}
        >
          Puja un .txt, .docx o .odt
        </Button>
        <input
          ref={inputFitxer}
          type="file"
          accept=".txt,.docx,.odt"
          className="escribu-guio__input-fitxer"
          onChange={gestionaFitxer}
          aria-label="Puja un document de text"
          hidden
        />
        {carregantFitxer && (
          <p className="escribu-guio__estat" role="status">
            Estem llegint el document…
          </p>
        )}
        {errorFitxer && (
          <p className="escribu-guio__error" role="alert">
            {errorFitxer}
          </p>
        )}
      </div>

      {/* Proposta més clara */}
      <section className="escribu-guio__proposta">
        <h2 className="escribu-guio__proposta-titol">Tenim 3 propostes per fer-ho més clar</h2>
        <p className="escribu-guio__proposta-desc">
          Frases més curtes i paraules més comunes. Tu decideixes quines et quedes.
        </p>
        <div className="escribu-guio__proposta-accions">
          <Button className="escribu-guio__boto escribu-guio__boto--principal" onPress={enRevisa}>
            Revisa-les
          </Button>
          <Button className="escribu-guio__boto" onPress={enContinua}>
            Ara no
          </Button>
        </div>
      </section>

      {/* Peu */}
      <div className="escribu-guio__peu">
        <p className="escribu-guio__peu-nota">
          Escriu-lo aquí, enganxa'l o puja un fitxer .txt, .docx o .odt.
        </p>
        <Button className="escribu-guio__continua" onPress={enContinua}>
          Continua a l'editor
        </Button>
      </div>
    </div>
  )
}

export default EscriuGuio
