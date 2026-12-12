/* Pantalla de publicar: tria de sortides, variant i veu del projecte obert.
   Construeix el cos que espera POST /api/projectes/{id}/publica i continua cap a
   la Pàgina Oberta. Si el backend encara no té la ruta, ho diu en català i deixa
   seguir perquè la demo no es quedi aquí. */

import { useEffect, useState } from 'react'
import { Button } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import PublicarCap from '../components/PublicarCap/PublicarCap'
import SortidaCheckbox from '../components/SortidaCheckbox/SortidaCheckbox'
import SelectorVeu from '../components/SelectorVeu/SelectorVeu'
import Informe from '../components/Informe/Informe'
import ProvaHo from '../components/ProvaHo/ProvaHo'
import PublicarAccions from '../components/PublicarAccions/PublicarAccions'
import { obtenirSegments, obtenirVeus, publicarProjecte, obtenirInforme, arreglarIndicador } from '../api'
import './Publicar.css'

/* Cada casella del formulari es tradueix a les claus de `sortides` del contracte. */
const SORTIDES_CONTRACTE = {
  subtitols: ['srt', 'vtt'],
  video: ['video'],
  veu: ['audio'],
  lectura_facil: ['lectura_facil'],
}

/**
 * Pantalla de publicació del projecte.
 * @param {Object} props
 * @param {Function} [props.enCanviaPantalla] — Callback per navegar
 * @param {Object} [props.projecte] — Projecte obert (el desa useProjecte)
 * @param {Function} [props.enProjecteActualitzat] — Callback amb l'estat després de publicar
 */
function Publicar({ enCanviaPantalla, projecte, enProjecteActualitzat }) {
  const [provaOberta, setProvaOberta] = useState(false)
  const [variant, setVariant] = useState('central')
  // Veu per defecte: la 0 és la de Matxa central (el selector s'ajusta quan arriben les veus reals).
  const [veu, setVeu] = useState('0')
  const [veus, setVeus] = useState(null)
  const [sortides, setSortides] = useState({
    subtitols: true,
    video: true,
    veu: true,
    lectura_facil: false,
  })
  const [avis, setAvis] = useState(null)
  const [publicant, setPublicant] = useState(false)
  // Dubtes i textos reals del projecte, desats amb el projecte al qual pertanyen.
  const [segmentsDesats, setSegmentsDesats] = useState({
    projecteId: null,
    quants: null,
    frases: [],
  })

  const projecteId = projecte?.id

  /* Compta els segments amb dubte i guarda els textos per a «Prova-ho com». */
  useEffect(() => {
    if (!projecteId) return undefined
    let vigent = true
    obtenirSegments(projecteId)
      .then((segments) => {
        if (!vigent) return
        setSegmentsDesats({
          projecteId,
          quants: segments.filter((segment) => segment.dubte).length,
          frases: segments.map((segment) => (segment.text || '').trim()).filter(Boolean),
        })
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [projecteId])

  const dubtes = segmentsDesats.projecteId === projecteId ? segmentsDesats.quants : null
  const frases = segmentsDesats.projecteId === projecteId ? segmentsDesats.frases : []

  /* Informe d'accessibilitat: els indicadors els calcula el backend. */
  const [informeDesat, setInformeDesat] = useState({ projecteId: null, indicadors: [] })

  useEffect(() => {
    if (!projecteId) return undefined
    let vigent = true
    obtenirInforme(projecteId)
      .then((indicadors) => {
        if (vigent) setInformeDesat({ projecteId, indicadors })
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [projecteId])

  const informe = informeDesat.projecteId === projecteId ? informeDesat.indicadors : []

  /* «Arregla-ho»: el backend genera el que falta i es torna a carregar l'informe. */
  const gestionaArreglar = async (indicadors) => {
    if (!projecteId || !indicadors?.length) return
    setAvis(null)
    try {
      for (const indicador of indicadors) {
        await arreglarIndicador(projecteId, indicador, variant, veuValida)
      }
      setInformeDesat({ projecteId, indicadors: await obtenirInforme(projecteId) })
    } catch (error) {
      setAvis(`No hem pogut arreglar-ho. ${error.message || ''}`.trim())
    }
  }

  /* Les veus són del backend (GET /api/veus). Mentre no hi siguin, el selector
     fa servir les veus d'exemple i no es bloqueja res. */
  useEffect(() => {
    let vigent = true
    obtenirVeus()
      .then((llista) => {
        if (vigent && Array.isArray(llista) && llista.length) setVeus(llista)
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [])

  /* La veu que s'envia ha de ser sempre del catàleg i de la variant triada: si la
     triada no hi és, s'usa la primera de la variant (mai un identificador inventat). */
  const veusDisponibles = veus?.length ? veus : []
  const delVariant = veusDisponibles.filter((v) => !v.variant || v.variant === variant)
  const opcionsVeu = delVariant.length ? delVariant : veusDisponibles
  const veuValida = opcionsVeu.some((v) => v.id === veu) ? veu : (opcionsVeu[0]?.id ?? veu)

  const gestionaCanviaSortida = (id, checked) => {
    setSortides((prev) => ({ ...prev, [id]: checked }))
  }

  const gestionaCanviVariant = (nouVariant) => {
    // La veu vàlida de la nova variant la resol `veuValida` en el render següent.
    setVariant(nouVariant)
  }

  const sortidesTriades = () =>
    Object.entries(SORTIDES_CONTRACTE).flatMap(([casella, claus]) => {
      // Sense vídeo (Escriu) no es pot cremar res: la casella no existeix.
      if (casella === 'video' && projecte?.mode === 'escriu') return []
      return sortides[casella] ? claus : []
    })

  const gestionaPublica = async () => {
    setAvis(null)
    if (!projecteId) {
      setAvis('No hi ha cap projecte obert. Torna a crear-lo des de Parla, Signa o Escriu.')
      return
    }
    const triades = sortidesTriades()
    if (triades.length === 0) {
      setAvis('Tria almenys una sortida per publicar.')
      return
    }

    setPublicant(true)
    try {
      await publicarProjecte(projecteId, { sortides: triades, variant, veu: veuValida })
      enProjecteActualitzat?.({ estat: 'publicat', variant, veu: veuValida })
      enCanviaPantalla?.('resultat')
    } catch (error) {
      setAvis(`No hem pogut publicar el projecte. ${error.message || ''}`.trim())
    } finally {
      setPublicant(false)
    }
  }

  const gestionaProva = () => setProvaOberta(true)
  const gestionaSegueixSensePublicar = () => enCanviaPantalla?.('resultat')

  return (
    <div className="publicar" data-tema="clar">
      <BarraSuperior
        variant="projecte"
        mode={projecte?.mode || 'tothom'}
        titolProjecte={projecte?.titol || 'Projecte nou'}
        pas={2}
        etiquetaContinua="Publica"
        enContinua={gestionaPublica}
        enProva={gestionaProva}
        enCanviarPantalla={enCanviaPantalla}
      />

      <main className="publicar__cos">
        {/* Capçalera */}
        <PublicarCap
          mode={projecte?.mode || 'parla'}
          titol="Com vols arribar?"
          desc={
            projecte?.titol
              ? `Projecte «${projecte.titol}». Ja hem marcat el que funciona per a més gent: pots canviar-ho.`
              : 'Ja hem marcat el que funciona per a més gent. Pots canviar-ho.'
          }
        />

        {/* Avís de dubtes pendents (dels segments reals) */}
        {dubtes > 0 && (
          <div className="publicar__avís" role="alert">
            <span>⚠️</span>
            <p>
              Queden {dubtes} {dubtes === 1 ? 'frase' : 'frases'} per revisar
            </p>
            <p>Pots publicar igualment, però et recomanem revisar-les.</p>
          </div>
        )}

        {/* Error de publicació */}
        {avis && (
          <div className="publicar__avís" role="alert">
            <span>⚠️</span>
            <p>{avis}</p>
            <Button className="publicar__segueix" onPress={gestionaSegueixSensePublicar}>
              Vés a la Pàgina Oberta igualment
            </Button>
          </div>
        )}

        {/* Llista de sortides */}
        <section className="publicar__sortides" aria-label="Sortides disponibles">
          <h2 className="sr-only">Tria quines sortides vols</h2>

          <SortidaCheckbox
            id="subtitols"
            titol="Subtítols per a persones sordes"
            desc="Segueixen la norma UNE 153010: dues línies, ritme de lectura i sons entre claudàtors."
            checked={sortides.subtitols}
            onCheckedChange={(checked) => gestionaCanviaSortida('subtitols', checked)}
          />

          {/* El mode Escriu no té vídeo: només s'ofereix la quema de subtítols si n'hi ha. */}
          {projecte?.mode !== 'escriu' && (
            <SortidaCheckbox
              id="video"
              titol="Vídeo amb els subtítols a dins"
              desc="El teu vídeo amb els subtítols cremats, per compartir tal qual."
              checked={sortides.video}
              onCheckedChange={(checked) => gestionaCanviaSortida('video', checked)}
            />
          )}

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

          {/* El vídeo vertical (9:16) és F14 i queda fora de l'abast de la demo. */}
        </section>

        {/* Tria de variant i veu (F08) */}
        <section className="publicar__veu" aria-label="Variant i veu">
          <h2 className="publicar__veu-titol">Veu en la teva variant</h2>
          <SelectorVeu
            variant={variant}
            veu={veuValida}
            veus={veus ?? undefined}
            enCanviarVariant={gestionaCanviVariant}
            enCanviarVeu={setVeu}
          />
        </section>

        {/* Informe d'accessibilitat */}
        <Informe
          indicadors={informe.length ? informe : undefined}
          onArregla={gestionaArreglar}
        />

        {/* Accions */}
        <PublicarAccions
          enPremerProva={gestionaProva}
          enPremerPublica={gestionaPublica}
          publicant={publicant}
        />
      </main>

      {/* Diàleg "Prova-ho com…" */}
      <ProvaHo
        obert={provaOberta}
        enTancar={() => setProvaOberta(false)}
        frases={frases}
        projecteId={projecteId}
        teFacil={Boolean(informe.find((fila) => fila.indicador === 'facil' && fila.correcte))}
        teVeu={Boolean(informe.find((fila) => fila.indicador === 'audio' && fila.correcte))}
      />
    </div>
  )
}

export default Publicar