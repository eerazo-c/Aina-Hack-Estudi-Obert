/* Preparació de la descàrrega dels subtítols del projecte transcrit. */

import { Button } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import BarraPassos from '../components/BarraPassos/BarraPassos'
import PublicarCap from '../components/PublicarCap/PublicarCap'
import './Publicar.css'

function Publicar({ enCanviaPantalla, projecte, onPublicar }) {
  return (
    <div className="publicar" data-tema="clar">
      <BarraSuperior enCanviarPantalla={enCanviaPantalla} />
      <main className="publicar__cos">
        <BarraPassos pasActual="publica" />
        <PublicarCap
          titol="Exporta els subtítols"
          desc={`El projecte «${projecte?.titol || 'Projecte nou'}» està llest per descarregar.`}
        />
        <section className="publicar__sortides" aria-label="Format d’exportació">
          <h2>Format disponible</h2>
          <article className="publicar__format">
            <h3>Subtítols SRT i VTT</h3>
            <p>Fitxers de subtítols sincronitzats amb la transcripció que has revisat.</p>
          </article>
          <p className="publicar__nota">
            Pots baixar els subtítols SRT o VTT. L’exportació de vídeo amb els subtítols incrustats encara no està connectada.
          </p>
        </section>
        {!projecte?.id && <p role="alert">No hi ha cap projecte transcrit per exportar.</p>}
        <div className="publicar__accions">
          <Button onPress={() => enCanviaPantalla?.('parla')}>Torna a l’editor</Button>
          <Button onPress={onPublicar} isDisabled={!projecte?.id}>Prepara la descàrrega</Button>
        </div>
      </main>
    </div>
  )
}

export default Publicar
