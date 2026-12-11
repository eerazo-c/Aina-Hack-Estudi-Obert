/* "Prova-ho com…" (F10): diàleg per previsualitzar el contingut com el rebrà
   cada públic (persona sorda, lectura fàcil, només àudio). Accessible amb
   react-aria-components (Modal + Dialog). */

import { useState } from 'react'
import { Button, Dialog, Heading, Modal, ModalOverlay } from 'react-aria-components'
import './ProvaHo.css'

/* Text d'exemple (coincideix amb el de la Pàgina Oberta). */
const FRASE = 'Avui us ensenyo com fem el pa de pagès.'
const FACIL = [
  'Bon dia. Sóc la Carla.',
  'Avui ensenyo com es fa el pa.',
  'Primer barregem farina i aigua.',
]

const MODES = [
  { id: 'sord', etiqueta: 'Persona sorda' },
  { id: 'facil', etiqueta: 'Lectura fàcil' },
  { id: 'audio', etiqueta: 'Només àudio' },
]

/**
 * Diàleg "Prova-ho com…".
 * @param {Object} props
 * @param {boolean} props.obert — Si el diàleg és obert
 * @param {Function} [props.enTancar] — Callback per tancar
 */
function ProvaHo({ obert, enTancar }) {
  const [mode, setMode] = useState('sord')

  return (
    <ModalOverlay
      className="prova-ho__overlay"
      isOpen={obert}
      onOpenChange={(o) => {
        if (!o) enTancar?.()
      }}
    >
      <Modal className="prova-ho__modal">
        <Dialog className="prova-ho__dialog" aria-label="Prova-ho com">
          {({ close }) => (
            <>
              <div className="prova-ho__cap">
                <Heading slot="title" className="prova-ho__titol">
                  Prova-ho com…
                </Heading>
                <Button className="prova-ho__tanca" onPress={close} aria-label="Tanca">
                  ✕
                </Button>
              </div>

              {/* Selector de públic */}
              <div className="prova-ho__modes" role="group" aria-label="Tria el públic">
                {MODES.map((m) => (
                  <Button
                    key={m.id}
                    className={`prova-ho__mode ${
                      mode === m.id ? 'prova-ho__mode--triat' : ''
                    }`}
                    onPress={() => setMode(m.id)}
                    aria-pressed={mode === m.id}
                  >
                    {m.etiqueta}
                  </Button>
                ))}
              </div>

              {/* Previsualització */}
              <div className="prova-ho__preview">
                {mode === 'sord' && (
                  <div className="prova-ho__video">
                    <p className="prova-ho__subtitol">{FRASE}</p>
                  </div>
                )}

                {mode === 'facil' && (
                  <ul className="prova-ho__facil">
                    {FACIL.map((f, i) => (
                      <li key={i}>{f}</li>
                    ))}
                  </ul>
                )}

                {mode === 'audio' && (
                  <div className="prova-ho__audio">
                    <span aria-hidden="true">▶</span>
                    <div className="prova-ho__audio-pista" aria-hidden="true">
                      <span className="prova-ho__audio-nivell" />
                    </div>
                    <span className="prova-ho__audio-temps">00:12 / 02:04</span>
                  </div>
                )}
              </div>

              <p className="prova-ho__nota">
                Així ho veurà o ho sentirà qui triï aquesta manera de consumir el
                contingut.
              </p>
            </>
          )}
        </Dialog>
      </Modal>
    </ModalOverlay>
  )
}

export default ProvaHo