/* Pàgina Oberta (04.7.1_Pagina_Oberta_Subtitols).
   Vista pública i mòbil del contingut publicat: reproductor amb subtítols,
   informació del projecte, transcripció/versió fàcil/àudio segons el mode,
   descàrregues i el dock "Com ho vols".
   Al producte final la genera el backend com a HTML estàtic (GET /p/{id});
   aquí la reproduïm com a pantalla React i, si hi ha projecte, n'ensenya les
   dades reals (títol, transcripció dels segments i variant triada). */

import { useEffect, useState } from 'react'
import { Button, Link } from 'react-aria-components'
import Logo from '../components/Logo/Logo'
import ReproductorVideo from '../components/ReproductorVideo/ReproductorVideo'
import DockComHoVols from '../components/DockComHoVols/DockComHoVols'
import DialogAvisError from '../components/DialogAvisError/DialogAvisError'
import { obtenirSegments, urlPaginaOberta } from '../api'
import './PaginaOberta.css'

/* Nom del mode del projecte, per a la línia d'informació. */
const NOMS_MODE = { parla: 'Parla', signa: 'Signa', escriu: 'Escriu' }

/* Data de creació en format curt (o null si no es pot llegir). */
function dataCurta(valor) {
  if (!valor) return null
  const data = new Date(valor)
  return Number.isNaN(data.getTime()) ? null : data.toLocaleDateString('ca-ES')
}

/* Segons → mm:ss, per citar el moment d'un avís. */
function minutCurta(segons) {
  const total = Math.max(0, Math.floor(Number(segons) || 0))
  const minuts = String(Math.floor(total / 60)).padStart(2, '0')
  const resta = String(total % 60).padStart(2, '0')
  return `${minuts}:${resta}`
}

/* Textos d'exemple mentre no hi ha segments (projecte d'exemple "Pa de pagès amb la Carla"). */
const TRANSCRIPCIO =
  "Bon dia, sóc la Carla. Treballo al forn de Cal Puig, a Vic. Avui us ensenyo " +
  "com fem el pa de pagès. Primer barregem 1 kg de farina amb l'aigua. I ara la " +
  'sal, una mica, que si no el pa queda fat. Deixem reposar la massa tota la nit, ' +
  "tapada amb un drap. L'endemà la formem amb les mans, sense pressa. El forn ha " +
  "d'estar ben calent, a uns 250 graus. Al cap de tres quarts d'hora, ja el podem " +
  'treure. Això és el pa de pagès. Bon profit!'

const TEXT_FACIL = [
  'Bon dia. Sóc la Carla.',
  'Faig pa al forn de Cal Puig, a Vic.',
  'Primer barregem farina i aigua.',
  'Hi posem una mica de sal.',
  'Deixem la massa tota la nit.',
  'Al matí fem el pa amb les mans.',
  'El forn està molt calent.',
  'Al cap de 45 minuts, el pa ja està.',
]

/* Fitxers que pot deixar la publicació a publicat/. Es comprova quins hi són. */
const CANDIDATS_DESCARREGA = [
  { nom: 'Subtítols · VTT', fitxer: 'subtitols.vtt' },
  { nom: 'Subtítols · SRT', fitxer: 'subtitols.srt' },
  { nom: 'Lectura fàcil · TXT', fitxer: 'lectura_facil.txt' },
  { nom: 'Àudio · MP3', fitxer: 'veu.mp3' },
  { nom: 'Vídeo · MP4', fitxer: 'video.mp4' },
]

/**
 * Pantalla pública del contingut.
 * @param {Object} props
 * @param {Object} [props.projecte] — { titol, autor, durada, variant }
 * @param {Function} [props.enAvisarError] — Callback "Avisa d'un error"
 */
function PaginaOberta({
  projecte = {
    titol: 'Pa de pagès amb la Carla',
    autor: 'Carla',
    durada: '2 min',
    variant: 'Central',
  },
  teVideo = true,
}) {
  const [mode, setMode] = useState('subtitols')
  const [avisObert, setAvisObert] = useState(false)
  const [avisEnviat, setAvisEnviat] = useState(null)
  const [descarregables, setDescarregables] = useState(null)
  const [ajustosOberts, setAjustosOberts] = useState(false)
  const [mida, setMida] = useState('normal')
  const [contrast, setContrast] = useState('normal')

  const projecteId = projecte?.id
  const publicat = Boolean(projecteId && projecte.estat === 'publicat')
  // URL de la pàgina pública: només té sentit (i només respon) quan s'ha publicat.
  const url = publicat ? urlPaginaOberta(projecteId) : null

  /* Només s'ofereixen els fitxers que existeixen de debò a publicat/. */
  useEffect(() => {
    if (!publicat || !url) {
      return undefined
    }
    let vigent = true
    const candidats = CANDIDATS_DESCARREGA.filter(
      (fitxer) => teVideo || fitxer.fitxer !== 'video.mp4',
    )
    Promise.all(
      candidats.map(async (fitxer) => {
        try {
          const resposta = await fetch(`${url}/${fitxer.fitxer}`, {
            headers: { Range: 'bytes=0-0' },
          })
          return resposta.ok ? fitxer : null
        } catch {
          return null
        }
      }),
    ).then((resultats) => {
      if (vigent) setDescarregables(resultats.filter(Boolean))
    })
    return () => {
      vigent = false
    }
  }, [publicat, url, teVideo])

  /* La transcripció surt dels segments reals del projecte. Es desa amb el
     projecte al qual pertany per no ensenyar mai el text d'un altre. */
  const [segmentsDesats, setSegmentsDesats] = useState({
    projecteId: null,
    text: null,
    primer: null,
  })

  useEffect(() => {
    if (!projecteId) return undefined
    let vigent = true
    obtenirSegments(projecteId)
      .then((segments) => {
        if (!vigent) return
        const text = segments
          .map((segment) => (segment.text || '').trim())
          .filter(Boolean)
          .join(' ')
        const primer = segments[0]
          ? { inici: segments[0].inici, text: (segments[0].text || '').trim() }
          : null
        setSegmentsDesats({ projecteId, text: text || null, primer })
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [projecteId])

  const dadesSegments =
    segmentsDesats.projecteId === projecteId
      ? segmentsDesats
      : { text: null, primer: null }
  const transcripcio = dadesSegments.text

  /* Lectura fàcil publicada: el backend la deixa a publicat/lectura_facil.txt. */
  const [facilDesat, setFacilDesat] = useState({ projecteId: null, frases: null })

  useEffect(() => {
    if (!publicat || !url) return undefined
    let vigent = true
    fetch(`${url}/lectura_facil.txt`)
      .then((resposta) => (resposta.ok ? resposta.text() : ''))
      .then((contingut) => {
        if (!vigent) return
        const frases = contingut
          .split('\n')
          .map((linia) => linia.trim())
          .filter(Boolean)
        setFacilDesat({ projecteId, frases: frases.length ? frases : null })
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [publicat, projecteId, url])

  const teProjecte = Boolean(projecteId)
  const frasesFacils =
    facilDesat.projecteId === projecteId && facilDesat.frases
      ? facilDesat.frases
      : teProjecte
        ? []
        : TEXT_FACIL

  const textTranscripcio = teProjecte ? (transcripcio || '') : TRANSCRIPCIO
  // Línia d'informació: dades reals si hi ha projecte; si no, les de l'exemple.
  const meta = projecte?.mode
    ? [NOMS_MODE[projecte.mode] || projecte.mode, dataCurta(projecte.creat_el)]
        .filter(Boolean)
        .join(' · ')
    : `${projecte.autor} · ${projecte.durada}`
  const variant = projecte?.variant || 'Central'
  const autor = projecte?.autor || "la persona que l'ha publicat"
  const minutAvis = minutCurta(dadesSegments.primer?.inici ?? 9)
  const fraseAvis =
    dadesSegments.primer?.text ||
    (teProjecte ? '' : 'Avui us ensenyo com fem el pa de pagès.')
  const potAvisar = !teProjecte || Boolean(dadesSegments.primer?.text)

  return (
    <div
      className="pagina-oberta"
      data-tema="clar"
      data-mida={mida}
      data-contrast={contrast}
    >
      {/* Barra: logo + mida i contrast */}
      <header className="pagina-oberta__barra">
        <Logo />
        {publicat && (
          <Link
            className="pagina-oberta__enllac"
            href={urlPaginaOberta(projecteId)}
            target="_blank"
            rel="noreferrer"
          >
            Obre la pàgina pública
          </Link>
        )}
        <Button
          className="pagina-oberta__contrast"
          aria-label="Mida del text i contrast"
          aria-expanded={ajustosOberts}
          onPress={() => setAjustosOberts((obert) => !obert)}
        >
          Aa <span>Mida i contrast</span>
        </Button>
      </header>

      {ajustosOberts && (
        <div className="pagina-oberta__ajustos" role="group" aria-label="Mida i contrast">
          <Button
            className={`pagina-oberta__ajustos-boto${
              mida === 'gran' ? ' pagina-oberta__ajustos-boto--triat' : ''
            }`}
            onPress={() => setMida(mida === 'gran' ? 'normal' : 'gran')}
            aria-pressed={mida === 'gran'}
          >
            {mida === 'gran' ? 'Text normal' : 'Text més gran'}
          </Button>
          <Button
            className={`pagina-oberta__ajustos-boto${
              contrast === 'alt' ? ' pagina-oberta__ajustos-boto--triat' : ''
            }`}
            onPress={() => setContrast(contrast === 'alt' ? 'normal' : 'alt')}
            aria-pressed={contrast === 'alt'}
          >
            {contrast === 'alt' ? 'Contrast normal' : 'Contrast alt'}
          </Button>
        </div>
      )}

      <div className="pagina-oberta__cos">
        {/* Mitjans: vídeo amb subtítols, o només àudio si no hi ha vídeo */}
        {teVideo ? (
          <ReproductorVideo
            urlVideo={publicat ? `${url}/video.mp4` : undefined}
            urlSubtitols={publicat ? `${url}/subtitols.vtt` : undefined}
          />
        ) : (
          <div
            className="pagina-oberta__media-audio"
            role="region"
            aria-label="Àudio del contingut (sense vídeo)"
          >
            {publicat ? (
              <audio className="pagina-oberta__audio-real" controls src={`${url}/veu.mp3`}>
                El teu navegador no pot reproduir l'àudio.
              </audio>
            ) : (
              <>
                <span className="pagina-oberta__media-audio-temps">
                  00:08 / 00:31 · Velocitat 1×
                </span>
                <div className="pagina-oberta__media-audio-fila">
                  <button
                    type="button"
                    className="pagina-oberta__media-audio-play"
                    aria-label="Reprodueix l'àudio"
                  >
                    <span aria-hidden="true">▶</span>
                  </button>
                  <span className="pagina-oberta__media-audio-pista" aria-hidden="true">
                    <span className="pagina-oberta__media-audio-nivell" />
                  </span>
                </div>
              </>
            )}
            <p className="pagina-oberta__media-audio-etiqueta">Sense vídeo</p>
          </div>
        )}

      {/* Contingut */}
      <main className="pagina-oberta__contingut">
        <div className="pagina-oberta__capcalera">
          <h1 className="pagina-oberta__titol">{projecte.titol}</h1>
          <p className="pagina-oberta__meta">
            {meta}
            {!teVideo ? ' · Sense vídeo' : ''}
          </p>
        </div>

        {/* Variant de la veu */}
        <div className="pagina-oberta__variant">
          <span className="pagina-oberta__variant-etiqueta">Variant de la veu</span>
          <span className="pagina-oberta__variant-valor">{variant}</span>
        </div>

        {/* Marca IA + avís d'error */}
        <div className="pagina-oberta__marca-ia">
          <p>
            Subtítols, veu i versió fàcil fets amb IA i revisats per{' '}
            {autor}. Si veus o sents alguna cosa que no està bé,
            avisa-la: marcarem el moment del vídeo.
          </p>
          {potAvisar && (
            <Button className="pagina-oberta__avisar" onPress={() => setAvisObert(true)}>
              Avisa d'un error
            </Button>
          )}
        </div>
        {/* Confirmació d'avís enviat */}
        {avisEnviat && (
          <div className="pagina-oberta__avis-enviat" role="status">
            <p className="pagina-oberta__avis-enviat-titol">
              Gràcies! Avís enviat a {autor}.
            </p>
            <p className="pagina-oberta__avis-enviat-detall">
              Minut {avisEnviat.minut} · {avisEnviat.motiu}
            </p>
          </div>
        )}

        {/* Bloc segons el mode triat */}
        {mode === 'subtitols' && (
          <section
            className="pagina-oberta__bloc"
            aria-label={teVideo ? 'Transcripció' : 'Llegeix-ho'}
          >
            <h2 className="pagina-oberta__bloc-titol">
              {teVideo ? 'Transcripció' : 'Llegeix-ho'}
            </h2>
            <p className="pagina-oberta__bloc-text">
              {textTranscripcio || 'Encara no hi ha transcripció publicada.'}
            </p>
          </section>
        )}

        {(mode === 'escolta' || mode === 'audio') && (
          <section
            className="pagina-oberta__bloc"
            aria-label={mode === 'audio' ? 'Només àudio' : 'Escolta-ho'}
          >
            <h2 className="pagina-oberta__bloc-titol">
              {mode === 'audio' ? 'Només àudio' : 'Escolta-ho'}
            </h2>
            {publicat ? (
              <audio className="pagina-oberta__audio-real" controls src={`${url}/veu.mp3`}>
                El teu navegador no pot reproduir l'àudio.
              </audio>
            ) : (
              <div className="pagina-oberta__audio" role="group" aria-label="Reproductor d'àudio">
                <span className="pagina-oberta__audio-play" aria-hidden="true">▶</span>
                <div className="pagina-oberta__audio-pista" aria-hidden="true">
                  <span className="pagina-oberta__audio-nivell" />
                </div>
                <span className="pagina-oberta__audio-temps">00:12 / 02:04</span>
              </div>
            )}
            {mode === 'escolta' && (
              <p className="pagina-oberta__bloc-text">
                {textTranscripcio || 'Encara no hi ha transcripció publicada.'}
              </p>
            )}
          </section>
        )}

        {mode === 'facil' && (
          <section className="pagina-oberta__bloc" aria-label="Versió fàcil">
            <h2 className="pagina-oberta__bloc-titol">Versió fàcil</h2>
            {frasesFacils.length ? (
              <ul className="pagina-oberta__facil">
                {frasesFacils.map((frase, i) => (
                  <li key={i}>{frase}</li>
                ))}
              </ul>
            ) : (
              <p className="pagina-oberta__nota">
                Encara no hi ha versió fàcil publicada.
              </p>
            )}
          </section>
        )}

        {/* Baixa-ho */}
        <section className="pagina-oberta__baixa" aria-label="Baixa-ho">
          <h2 className="pagina-oberta__bloc-titol">Baixa-ho</h2>
          <div className="pagina-oberta__fitxers">
            {publicat ? (
              descarregables === null ? (
                <p className="pagina-oberta__nota" role="status">
                  Comprovant els fitxers…
                </p>
              ) : descarregables.length ? (
                descarregables.map((fitxer) => (
                  <Link
                    key={fitxer.fitxer}
                    className="pagina-oberta__fitxer"
                    href={`${url}/${fitxer.fitxer}`}
                    download
                  >
                    {fitxer.nom}
                  </Link>
                ))
              ) : (
                <p className="pagina-oberta__nota">
                  Encara no hi ha cap fitxer per baixar en aquesta publicació.
                </p>
              )
            ) : (
              <p className="pagina-oberta__nota">
                Quan el projecte estigui publicat, aquí hi haurà els subtítols i el vídeo
                per baixar.
              </p>
            )}
          </div>
          <p className="pagina-oberta__nota">
            Tot el que hi ha en aquesta pàgina ho ha revisat qui l'ha publicada.
          </p>
        </section>

        {/* Comparteix: el QR el genera el backend en publicar */}
        {publicat && (
          <section className="pagina-oberta__bloc" aria-labelledby="titol-comparteix">
            <h2 className="pagina-oberta__bloc-titol" id="titol-comparteix">
              Comparteix
            </h2>
            <img
              className="pagina-oberta__qr"
              src={`${url}/qr.svg`}
              alt="Codi QR per obrir aquesta pàgina"
              width="160"
              height="160"
            />
            <p className="pagina-oberta__bloc-text">
              <Link href={url} target="_blank" rel="noreferrer">
                {url}
              </Link>
            </p>
          </section>
        )}
      </main>
      </div>

      {/* Dock "Com ho vols" */}
      <div className="pagina-oberta__dock">
        <DockComHoVols mode={mode} enCanviarMode={setMode} teVideo={teVideo} />
      </div>

      {/* Diàleg "Avisa d'un error" */}
      <DialogAvisError
        obert={avisObert}
        minut={minutAvis}
        frase={fraseAvis}
        enCancelar={() => setAvisObert(false)}
        enEnviar={(avis) => setAvisEnviat(avis)}
      />
    </div>
  )
}

export default PaginaOberta