/* Diàleg d'esborrar projecte (04.2.4_Projectes_Esborra).
   Confirmació accessible amb react-aria (Modal + Dialog). Avís que no es pot desfer. */

import { Button, Dialog, Heading, Modal, ModalOverlay } from 'react-aria-components'
import './DialogEsborrar.css'

/**
 * Diàleg per confirmar l'esborrat d'un projecte.
 * @param {Object} props
 * @param {boolean} props.obert — Si és obert
 * @param {string} props.titolProjecte — Nom del projecte a esborrar
 * @param {Function} [props.enCancelar] — Cancel·lar
 * @param {Function} [props.enConfirmar] — Confirmar l'esborrat
 */
function DialogEsborrar({ obert, titolProjecte, enCancelar, enConfirmar }) {
  return (
    <ModalOverlay
      className="dialog-esborrar__overlay"
      isOpen={obert}
      onOpenChange={(o) => {
        if (!o) enCancelar?.()
      }}
    >
      <Modal className="dialog-esborrar__modal">
        <Dialog className="dialog-esborrar__dialog" aria-label="Esborrar projecte">
          {({ close }) => (
            <>
              <Heading slot="title" className="dialog-esborrar__titol">
                Vols esborrar «{titolProjecte}»?
              </Heading>
              <p className="dialog-esborrar__desc">
                S'esborraran el vídeo, els subtítols, la veu, la versió fàcil i la
                Pàgina Oberta. Qui tingui l'enllaç ja no la podrà veure.
              </p>

              <p className="dialog-esborrar__avis">
                <span aria-hidden="true">⚠</span> No es pot desfer
              </p>

              <div className="dialog-esborrar__accions">
                <Button className="dialog-esborrar__boto" onPress={close}>
                  Cancel·la
                </Button>
                <Button
                  className="dialog-esborrar__boto dialog-esborrar__boto--perill"
                  onPress={() => {
                    enConfirmar?.()
                    close()
                  }}
                >
                  Sí, esborra-ho tot
                </Button>
              </div>
            </>
          )}
        </Dialog>
      </Modal>
    </ModalOverlay>
  )
}

export default DialogEsborrar