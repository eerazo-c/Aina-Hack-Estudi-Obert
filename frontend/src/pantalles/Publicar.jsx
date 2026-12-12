/* Pantalla de publicar: tria de sortides, variant i veu del projecte obert.
   Construeix el cos que espera POST /api/projectes/{id}/publica, espera que el
   worker acabi i només llavors continua cap al resultat. */

import { useEffect, useState } from 'react'
import { Button } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import SortidaCheckbox from '../components/SortidaCheckbox/SortidaCheckbox'
import SelectorVeu from '../components/SelectorVeu/SelectorVeu'
import Informe from '../components/Informe/Informe'
import ProvaHo from '../components/ProvaHo/ProvaHo'
import {
  obtenirEstat,
  obtenirSegments,
  obtenirVeus,
  publicarProjecte,
  obtenirInforme,
  arreglarIndicador,
} from '../api'
import { llegeixPreferencies } from '../hooks/usePreferencies'
import './Publicar.css'

const espera = (ms) => new Promise((resolucio) => setTimeout(resolucio, ms))
const MAXIM_ESPERA_PUBLICACIO_S = 120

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
  // Variant i veu de partida: les que s'han triat al perfil (es desen al navegador).
  const [variant, setVariant] = useState(() => llegeixPreferencies().variant)
  const [veu, setVeu] = useState(() => llegeixPreferencies().veu)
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
    if (publicant) return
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

      // El worker genera les sortides i la Pàgina Oberta en segon pla: no es pot
      // navegar fins que l'estat sigui «publicat» o «error».
      let estatFinal = null
      for (let segon = 0; segon < MAXIM_ESPERA_PUBLICACIO_S; segon += 1) {
        estatFinal = await obtenirEstat(projecteId)
        if (estatFinal.estat === 'publicat' || estatFinal.estat === 'error') break
        await espera(1000)
      }

      if (estatFinal?.estat === 'error') {
        setAvis(`No s'ha pogut publicar. ${estatFinal.missatge || ''}`.trim())
        return
      }
      if (estatFinal?.estat !== 'publicat') {
        setAvis(
          'La publicació encara s\'està preparant. Torna-ho a provar d\'aquí a uns segons.',
        )
        return
      }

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
        etiquetaContinua={publicant ? 'Publicant…' : 'Publica'}
        enContinua={gestionaPublica}
        enProva={gestionaProva}
        enCanviarPantalla={enCanviaPantalla}
      />

      <main className="publicar__cos">
        <div className="publicar__esquerra">
          <div className="publicar__formes" aria-hidden="true">
            <span className="publicar__forma publicar__forma--blava" />
            <span className="publicar__forma publicar__forma--coral" />
            <span className="publicar__forma publicar__forma--tinta" />
            <span className="publicar__forma publicar__forma--menta" />
          </div>

          <h1 className="publicar__titol">Com vols arribar?</h1>
          <p className="publicar__desc">
            Ja hem marcat el que funciona per a més gent. Pots canviar-ho.
          </p>

          {publicant && (
            <p className="publicar__estat" role="status">
              Estem preparant les sortides i la Pàgina Oberta…
            </p>
          )}

          {dubtes > 0 && (
            <div className="publicar__avís" role="alert">
              <strong>
                ! Queden {dubtes} {dubtes === 1 ? 'frase' : 'frases'} per revisar
              </strong>
              <p>Pots publicar igualment, però et recomanem revisar-les.</p>
              <Button
                className="publicar__enllac"
                onPress={() =>
                  enCanviaPantalla?.(
                    projecte?.mode === 'signa'
                      ? 'signa'
                      : projecte?.mode === 'escriu'
                        ? 'escriu'
                        : 'parla',
                  )
                }
              >
                Revisa-les →
              </Button>
            </div>
          )}

          {avis && (
            <div className="publicar__avís" role="alert">
              <strong>! {avis}</strong>
              <Button className="publicar__enllac" onPress={gestionaSegueixSensePublicar}>
                Vés a la Pàgina Oberta igualment →
              </Button>
            </div>
          )}
        </div>

        <div className="publicar__sortides" aria-label="Sortides disponibles">
          <SortidaCheckbox
            id="subtitols"
            titol="Subtítols per a persones sordes"
            desc="Segueixen la norma UNE 153010: dues línies, ritme de lectura i sons entre claudàtors."
            checked={sortides.subtitols}
            onCheckedChange={(checked) => gestionaCanviaSortida('subtitols', checked)}
            enEnllac={() => enCanviaPantalla?.('estats')}
          />

          <SortidaCheckbox
            id="veu"
            punt="var(--color-parla)"
            titol="Veu en la teva variant"
            desc="La teva veu, llegida en una variant del català."
            checked={sortides.veu}
            onCheckedChange={(checked) => gestionaCanviaSortida('veu', checked)}
            enEnllac={() => enCanviaPantalla?.('estats')}
          >
            <SelectorVeu
              variant={variant}
              veu={veuValida}
              veus={veus ?? undefined}
              enCanviarVariant={gestionaCanviVariant}
              enCanviarVeu={setVeu}
            />
          </SortidaCheckbox>

          <SortidaCheckbox
            id="lectura_facil"
            punt="var(--color-escriu)"
            titol="Lectura fàcil"
            desc="Una versió amb frases curtes, amb text i àudio."
            checked={sortides.lectura_facil}
            onCheckedChange={(checked) => gestionaCanviaSortida('lectura_facil', checked)}
            enEnllac={() => enCanviaPantalla?.('estats')}
          />

          {projecte?.mode !== 'escriu' && (
            <SortidaCheckbox
              id="video"
              punt="var(--color-signa)"
              titol="Deixa baixar el vídeo"
              desc="A la Pàgina Oberta, qui mira podrà baixar el vídeo amb subtítols. El text i l'àudio sempre es poden baixar."
              checked={sortides.video}
              onCheckedChange={(checked) => gestionaCanviaSortida('video', checked)}
              enEnllac={() => enCanviaPantalla?.('estats')}
            />
          )}

          <Informe indicadors={informe} onArregla={gestionaArreglar} />
        </div>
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