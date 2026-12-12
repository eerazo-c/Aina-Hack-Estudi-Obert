/* Diàleg "Avisa d'un error" de la Pàgina Oberta (04.7.5 / 04.7.9).
   Qui mira pot marcar què no està bé en un moment del contingut. Accessible amb
   react-aria (Modal + Dialog). */

import { useState } from 'react'
import { Button, Dialog, Heading, Modal, ModalOverlay } from 'react-aria-components'
import './DialogAvisError.css'

const MOTIUS = ['Una paraula', 'No va al temps', 'La veu', 'Lectura fàcil', 'Altre']

/**
 * Diàleg per avisar d'un error en el contingut.
 * @param {Object} props
 * @param {boolean} props.obert — Si és obert
 * @param {string} [props.minut='00:09'] — Moment del contingut
 * @param {string} [props.frase] — Frase del moment
 * @param {Function} [props.enCancelar] — Cancel·lar
 * @param {Function} [props.enEnviar] — Enviar l'avís (rep el motiu)
 */
function DialogAvisError({ obert, minut = '00:09', frase, enCancelar, enEnviar }) {
  const [motiu, setMotiu] = useState(null)
  const [comentari, setComentari] = useState('')

  return (
    <ModalOverlay
      className="avis-error__overlay"
      isOpen={obert}
      onOpenChange={(o) => {
        if (!o) enCancelar?.()
      }}
    >
      <Modal className="avis-error__modal">
        <Dialog className="avis-error__dialog" aria-label="Avisa d'un error">
          {({ close }) => (
            <>
              <Heading slot="title" className="avis-error__titol">
                Avisa d'un error
              </Heading>

              <p className="avis-error__moment">Al minut {minut} diu:</p>
              <p className="avis-error__frase">«{frase}»</p>

              <p className="avis-error__pregunta">Què no està bé?</p>
              <div className="avis-error__motius" role="group" aria-label="Què no està bé">
                {MOTIUS.map((m) => (
                  <Button
                    key={m}
                    className={`avis-error__motiu ${motiu === m ? 'avis-error__motiu--triat' : ''}`}
                    onPress={() => setMotiu(m)}
                    aria-pressed={motiu === m}
                  >
                    {m}
                  </Button>
                ))}
              </div>

              <label className="avis-error__comentari-label" htmlFor="avis-comentari">
                Comentari (opcional)
              </label>
              <textarea
                id="avis-comentari"
                className="avis-error__comentari"
                value={comentari}
                onChange={(e) => setComentari(e.target.value)}
                placeholder="«pagès» porta accent…"
                rows={2}
              />

              <p className="avis-error__nota">
                No et demanem cap dada. Qui ho ha publicat ho veurà i ho corregirà.
              </p>

              <div className="avis-error__accions">
                <Button className="avis-error__boto" onPress={close}>
                  Cancel·la
                </Button>
                <Button
                  className="avis-error__boto avis-error__boto--principal"
                  onPress={() => {
                    enEnviar?.({ minut, motiu: motiu || 'Altre' })
                    close()
                  }}
                >
                  Envia l'avís
                </Button>
              </div>
            </>
          )}
        </Dialog>
      </Modal>
    </ModalOverlay>
  )
}

export default DialogAvisError