/* Resultat de la publicació (04.6.3): Pàgina Oberta, QR, informe d'accessibilitat,
   descàrregues i accions per compartir o tornar a editar. */

import { useEffect, useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import BotoPrincipal from '../components/BotoPrincipal/BotoPrincipal'
import Informe from '../components/Informe/Informe'
import {
  arreglarIndicador,
  obtenirInforme,
  obtenirUrlSubtitols,
  urlPaginaOberta,
} from '../api.js'
import './Resultat.css'

/**
 * Pantalla de resultat d'un projecte publicat.
 * @param {Object} props
 * @param {Object} [props.projecte] — Projecte obert
 * @param {Function} [props.enCanviarPantalla] — Navegació de la barra
 * @param {Function} [props.enEdita] — Obrir l'editor del projecte
 * @param {Function} [props.enTornar] — Tornar a publicar
 * @param {Function} [props.enNouProjecte] — Començar un projecte nou
 * @param {Function} [props.enVeurePagina] — Obrir la Pàgina Oberta
 */
function Resultat({
  projecte,
  enCanviarPantalla,
  enEdita,
  enTornar,
  enNouProjecte,
  enVeurePagina,
}) {
  const projecteId = projecte?.id
  const urlSrt = projecteId ? obtenirUrlSubtitols(projecteId, 'srt') : null
  const urlVtt = projecteId ? obtenirUrlSubtitols(projecteId, 'vtt') : null
  const urlPublica = projecteId ? urlPaginaOberta(projecteId) : null
  const publicat = projecte?.estat === 'publicat'
  const teVideo = publicat && projecte?.mode !== 'escriu'
  const titol = projecte?.titol || 'Projecte nou'

  const [informe, setInforme] = useState(null)
  const [copiat, setCopiat] = useState(false)
  const [avis, setAvis] = useState(null)
  const [arreglant, setArreglant] = useState(false)

  useEffect(() => {
    if (!projecteId) return undefined
    let vigent = true
    obtenirInforme(projecteId)
      .then((indicadors) => {
        if (vigent) setInforme(Array.isArray(indicadors) ? indicadors : [])
      })
      .catch(() => {
        if (vigent) setInforme([])
      })
    return () => {
      vigent = false
    }
  }, [projecteId])

  const gestionaCopia = async () => {
    if (!urlPublica) return
    setAvis(null)
    try {
      await navigator.clipboard.writeText(urlPublica)
      setCopiat(true)
      window.setTimeout(() => setCopiat(false), 2500)
    } catch {
      setAvis("No hem pogut copiar l'enllaç. Copia'l a mà.")
    }
  }

  const gestionaArreglar = async (indicadors) => {
    if (!projecteId || !indicadors?.length || arreglant) return
    setArreglant(true)
    setAvis(null)
    try {
      for (const indicador of indicadors) {
        await arreglarIndicador(projecteId, indicador, projecte?.variant, projecte?.veu)
      }
      setInforme(await obtenirInforme(projecteId))
      setAvis('Hem generat el que faltava. Torna a publicar perquè aparegui a la pàgina.')
    } catch (error) {
      setAvis(`No hem pogut arreglar-ho. ${error.message || ''}`.trim())
    } finally {
      setArreglant(false)
    }
  }

  return (
    <div className="resultat" data-tema="clar">
      <BarraSuperior
        variant="projecte"
        mode={projecte?.mode || 'tothom'}
        titolProjecte={titol}
        pas={2}
        enEdita={enEdita}
        enComparteix={gestionaCopia}
        etiquetaComparteix={copiat ? 'Copiat!' : 'Comparteix'}
        enCanviarPantalla={enCanviarPantalla}
      />

      <main className="resultat__main">
        <div className="resultat__esquerra">
          <div className="resultat__formes" aria-hidden="true">
            <span className="resultat__forma resultat__forma--coral" />
            <span className="resultat__forma resultat__forma--menta" />
            <span className="resultat__forma resultat__forma--tinta" />
            <span className="resultat__forma resultat__forma--blava" />
            <span className="resultat__forma resultat__forma--menta" />
            <span className="resultat__forma resultat__forma--coral" />
          </div>

          <h1 className="resultat__titol">Ja arriba a tothom.</h1>
          <p className="resultat__desc">
            Ara el poden entendre unes 168.000 persones més amb discapacitat
            auditiva, visual o intel·lectual a Catalunya (Idescat, 2025).
          </p>

          {informe === null ? (
            <p className="resultat__nota" role="status">
              Carregant l'informe d'accessibilitat…
            </p>
          ) : (
            <Informe indicadors={informe} onArregla={gestionaArreglar} />
          )}

          {avis && (
            <p className="resultat__avis" role="status">
              {avis}
            </p>
          )}
        </div>

        <div className="resultat__dreta">
          {publicat && urlPublica ? (
            <>
              <section className="resultat__targeta" aria-labelledby="resultat-pagina">
                <h2 className="resultat__targeta-titol" id="resultat-pagina">
                  La teva Pàgina Oberta
                </h2>

                <div className="resultat__enllac-camp">
                  <input
                    className="resultat__enllac-input"
                    type="text"
                    readOnly
                    value={urlPublica}
                    aria-label="Enllaç públic del projecte"
                    onFocus={(event) => event.target.select()}
                  />
                  <button type="button" className="resultat__copia" onClick={gestionaCopia}>
                    {copiat ? 'Copiat!' : 'Copia'}
                  </button>
                </div>

                <div className="resultat__qr-fila">
                  <img
                    className="resultat__qr"
                    src={`${urlPublica}/qr.svg`}
                    alt="Codi QR per obrir la pàgina pública"
                    width="150"
                    height="150"
                  />
                  <div className="resultat__qr-text">
                    <p className="resultat__qr-captio">Codi QR per a cartells i pantalles</p>
                    <p className="resultat__nota">
                      El pots descarregar i enganxar on vulguis.
                    </p>
                    <a
                      className="resultat__baixa resultat__baixa--petita"
                      href={`${urlPublica}/qr.svg`}
                      download="qr.svg"
                    >
                      Descarrega el QR
                    </a>
                  </div>
                </div>
              </section>

              <section className="resultat__info-card" aria-labelledby="resultat-guarda">
                <h2 className="resultat__info-titol" id="resultat-guarda">
                  Aquest enllaç és públic.
                </h2>
                <p>
                  Qualsevol persona que el tingui pot veure la pàgina. No hi ha
                  dades personals: només el contingut que has publicat.
                </p>
                <div className="resultat__accions-fila">
                  <button type="button" className="resultat__secundari" onClick={gestionaCopia}>
                    {copiat ? 'Enllaç copiat' : "Copia l'enllaç"}
                  </button>
                  <button type="button" className="resultat__secundari" onClick={enVeurePagina}>
                    Veure la Pàgina Oberta
                  </button>
                </div>
              </section>

              <section aria-labelledby="resultat-descarregues">
                <h2 className="resultat__seccio-titol" id="resultat-descarregues">
                  Descàrregues
                </h2>
                <div className="resultat__baixades">
                  <a
                    className="resultat__baixa resultat__baixa--principal"
                    href={urlSrt}
                    download
                  >
                    <span aria-hidden="true">↓</span> Baixa el SRT
                  </a>
                  <a className="resultat__baixa" href={urlVtt} download>
                    Baixa el VTT
                  </a>
                  {teVideo && (
                    <a className="resultat__baixa" href={`${urlPublica}/video.mp4`} download>
                      <span aria-hidden="true">↓</span> Vídeo .mp4
                    </a>
                  )}
                  <button type="button" className="resultat__baixa" onClick={enTornar}>
                    Exporta amb ajustos…
                  </button>
                </div>
                <p className="resultat__nota">
                  El .srt s'obre a CapCut, Premiere i YouTube per continuar editant.
                  El vídeo porta els subtítols dins. Tot porta «Generat amb IA».
                </p>
              </section>

              <div className="resultat__accions">
                <BotoPrincipal etiqueta="Veure la Pàgina Oberta" enPremer={enVeurePagina} />
                <BotoPrincipal etiqueta="Crea un projecte nou" enPremer={enNouProjecte} />
              </div>
            </>
          ) : (
            <p className="resultat__avis" role="alert">
              Encara no s'ha pogut publicar el projecte. Torna a la pantalla de
              publicar i tria almenys una sortida.
            </p>
          )}
        </div>
      </main>
    </div>
  )
}

export default Resultat
