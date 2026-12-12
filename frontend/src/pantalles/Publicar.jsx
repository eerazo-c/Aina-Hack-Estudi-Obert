/* Pantalla de publicar amb react-aria-components per accessibilitat. */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import BarraPassos from '../components/BarraPassos/BarraPassos'
import PublicarCap from '../components/PublicarCap/PublicarCap'
import SortidaCheckbox from '../components/SortidaCheckbox/SortidaCheckbox'
import SelectorVeu from '../components/SelectorVeu/SelectorVeu'
import Informe from '../components/Informe/Informe'
import ProvaHo from '../components/ProvaHo/ProvaHo'
import PublicarAccions from '../components/PublicarAccions/PublicarAccions'
import './Publicar.css'

/**
 * Pantalla de publicació del projecte.
 * @param {Object} props
 * @param {Function} [props.enCanviaPantalla] — Callback per navegar
 * @param {Object} [props.projecte] — Objecte del projecte actual
 */
function Publicar({ enCanviaPantalla, projecte = { titol: 'Projecte nou' } }) {
  const [provaOberta, setProvaOberta] = useState(false)
  const [variant, setVariant] = useState('central')
  const [veu, setVeu] = useState('veu-1')
  const [sortides, setSortides] = useState({
    subtítols: true,
    veu: true,
    lectura_facil: false,
    video_vertical: false,
    pagina_oberta: true,
  })

  const gestionaCanviaSortida = (id, checked) => {
    setSortides((prev) => ({ ...prev, [id]: checked }))
  }

  const gestionaPublica = () => {
    console.log('Publicant amb sortides:', sortides)
    enCanviaPantalla?.('pagina_oberta')
  }

  const gestionaProva = () => setProvaOberta(true)

  return (
    <div className="publicar" data-tema="clar">
      <BarraSuperior enCanviarPantalla={enCanviaPantalla} />

      <main className="publicar__cos">
        {/* Barra de passos */}
        <BarraPassos pasActual="publica" />

        {/* Capçalera */}
        <PublicarCap titol="Com vols arribar?" desc="Ja hem marcat el que funciona per a més gent. Pots canviar-ho." />

        {/* Avís de dubtes pendents */}
        <div className="publicar__avís" role="alert">
          <span>⚠️</span>
          <p>Queden 3 frases per revisar</p>
          <p>Pots publicar igualment, però et recomanem revisar-les.</p>
        </div>

        {/* Llista de sortides */}
        <section className="publicar__sortides" aria-label="Sortides disponibles">
          <h2 className="sr-only">Tria quines sortides vols</h2>

          <SortidaCheckbox
            id="subtítols"
            titol="Subtítols per a persones sordes"
            desc="Segueixen la norma UNE 153010: dues línies, ritme de lectura i sons entre claudàtors."
            checked={sortides.subtítols}
            onCheckedChange={(checked) => gestionaCanviaSortida('subtítols', checked)}
          />

          <SortidaCheckbox
            id="veu"
            titol="Veu en la teva variant"
            desc="La teva veu, llegida en una variant del català."
            checked={sortides.veu}
            onCheckedChange={(checked) => gestionaCanviaSortida('veu', checked)}
          />

          <SortidaCheckbox
            id="lectura_facil"
            titol="Lectura fàcil"
            desc="Una versió amb frases curtes, amb text i àudio."
            checked={sortides.lectura_facil}
            onCheckedChange={(checked) => gestionaCanviaSortida('lectura_facil', checked)}
          />

          <SortidaCheckbox
            id="video_vertical"
            titol="Vídeo vertical per a xarxes"
            desc="Format 9:16 amb subtítols grans."
            checked={sortides.video_vertical}
            onCheckedChange={(checked) => gestionaCanviaSortida('video_vertical', checked)}
          />
        </section>

        {/* Tria de variant i veu (F08) */}
        <section className="publicar__veu" aria-label="Variant i veu">
          <h2 className="publicar__veu-titol">Veu en la teva variant</h2>
          <SelectorVeu
            variant={variant}
            veu={veu}
            enCanviarVariant={setVariant}
            enCanviarVeu={setVeu}
          />
        </section>

        {/* Informe d'accessibilitat */}
        <Informe />

        {/* Accions */}
        <PublicarAccions enPremerProva={gestionaProva} enPremerPublica={gestionaPublica} />
      </main>

      {/* Diàleg "Prova-ho com…" */}
      <ProvaHo obert={provaOberta} enTancar={() => setProvaOberta(false)} />
    </div>
  )
}

export default Publicar