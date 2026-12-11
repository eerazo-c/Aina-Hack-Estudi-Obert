/* Pas 2 del mode Escriu: "Fes-ho més clar" (04.5.3).
   Propostes de llenguatge clar frase a frase, amb comparació Abans/Ara.
   L'usuari decideix quines es queda. */

import { useState } from 'react'
import { Button } from 'react-aria-components'
import './EscriuClar.css'

/* Propostes d'exemple: abans (original) → ara (clar). */
const PROPOSTES = [
  {
    id: 'p1',
    abans: 'El mercat municipal obrirà els diumenges a partir del mes de gener.',
    ara: 'El mercat obrirà també els diumenges. Començarà al gener.',
  },
  {
    id: 'p2',
    abans: "D'acord amb la resolució aprovada pel ple del districte.",
    ara: 'Ho ha decidit el ple del barri.',
  },
  {
    id: 'p3',
    abans: 'Amb l\'objectiu de dinamitzar el comerç de proximitat i facilitar la conciliació.',
    ara: 'Això ajuda les botigues del barri.',
  },
]

/**
 * Segon pas: revisió de llenguatge clar.
 * @param {Object} props
 * @param {Function} [props.enContinua] — Continuar a l'editor
 */
function EscriuClar({ enContinua }) {
  // Estat de cada proposta: aceptada (true) o no
  const [acceptades, setAcceptades] = useState(
    Object.fromEntries(PROPOSTES.map((p) => [p.id, true])),
  )

  const alterna = (id) => {
    setAcceptades((prev) => ({ ...prev, [id]: !prev[id] }))
  }

  return (
    <div className="escribu-clar">
      {/* Com es llegeix */}
      <section className="escribu-clar__llegir">
        <p className="escribu-clar__llegir-titol">Llenguatge clar · CatDecide</p>
        <div className="escribu-clar__llegir-metriques">
          <span className="escribu-clar__metrica escribu-clar__metrica--abans">
            Abans: 36 paraules per frase · difícil
          </span>
          <span className="escribu-clar__metrica escribu-clar__metrica--ara">
            Ara: 9 paraules per frase · fàcil
          </span>
        </div>
        <p className="escribu-clar__nota">
          Ho valora CatDecide, el model d'Aina, a partir de la llargada de les
          frases i de les paraules.
        </p>
      </section>

      {/* Propostes */}
      <ul className="escribu-clar__llista">
        {PROPOSTES.map((p) => (
          <li key={p.id} className="escribu-clar__proposta">
            <div className="escribu-clar__comparacio">
              <div className="escribu-clar__abans">
                <span className="escribu-clar__etiqueta">Abans</span>
                <p>{p.abans}</p>
              </div>
              <div className="escribu-clar__ara">
                <span className="escribu-clar__etiqueta escribu-clar__etiqueta--ara">Ara</span>
                <p>{p.ara}</p>
              </div>
            </div>
            <Button
              className={`escribu-clar__toggle ${
                acceptades[p.id] ? 'escribu-clar__toggle--triada' : ''
              }`}
              onPress={() => alterna(p.id)}
              aria-pressed={acceptades[p.id]}
            >
              {acceptades[p.id] ? '✓ Queda-me-la' : 'Descarta'}
            </Button>
          </li>
        ))}
      </ul>

      {/* Continua */}
      <div className="escribu-clar__accions">
        <Button className="escribu-clar__continua" onPress={enContinua}>
          Continua a l'editor
        </Button>
      </div>
    </div>
  )
}

export default EscriuClar