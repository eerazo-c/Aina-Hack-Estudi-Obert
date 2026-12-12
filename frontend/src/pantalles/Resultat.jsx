/* Resultat de la publicació (04.6.3_Resultat): enllaç públic, QR, descàrregues
   dels subtítols, el vídeo amb subtítols i accés a la Pàgina Oberta. */

import { Link } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import BotoPrincipal from '../components/BotoPrincipal/BotoPrincipal'
import { obtenirUrlSubtitols, urlPaginaOberta } from '../api.js'
import './Resultat.css'

/**
 * Pantalla de resultat d'un projecte publicat.
 * @param {Object} props
 * @param {Object} [props.projecte] — Projecte obert
 * @param {Function} [props.enCanviarPantalla] — Navegació de la barra
 * @param {Function} [props.enTornar] — Tornar a publicar
 * @param {Function} [props.enNouProjecte] — Començar un projecte nou
 * @param {Function} [props.enVeurePagina] — Obrir la Pàgina Oberta
 */
function Resultat({ projecte, enCanviarPantalla, enTornar, enNouProjecte, enVeurePagina }) {
  const projecteId = projecte?.id
  const urlSrt = projecteId ? obtenirUrlSubtitols(projecteId, 'srt') : null
  const urlVtt = projecteId ? obtenirUrlSubtitols(projecteId, 'vtt') : null
  const urlPublica = projecteId ? urlPaginaOberta(projecteId) : null
  const publicat = projecte?.estat === 'publicat'
  const teVideo = publicat && projecte?.mode !== 'escriu'
  const titol = projecte?.titol || 'Projecte nou'

  return (
    <div className="resultat" data-tema="clar">
      <BarraSuperior
        variant="projecte"
        mode={projecte?.mode || 'tothom'}
        titolProjecte={titol}
        pas={2}
        enCanviarPantalla={enCanviarPantalla}
      />

      <main className="resultat__main">
        <header className="resultat__cap">
          <p className="resultat__etiqueta">Publicació</p>
          <h1 className="resultat__titol">Ja està a punt</h1>
          <p className="resultat__desc">
            El projecte «{titol}» ja té els subtítols, la veu i la versió fàcil
            generats. Comparteix-lo amb un enllaç o un QR, o baixa els fitxers.
          </p>
        </header>

        {publicat && urlPublica ? (
          <div className="resultat__graella">
            <section
              className="resultat__targeta resultat__targeta--compartir"
              aria-labelledby="resultat-compartir"
            >
              <h2 className="resultat__targeta-titol" id="resultat-compartir">
                Comparteix-lo
              </h2>
              <img
                className="resultat__qr"
                src={`${urlPublica}/qr.svg`}
                alt="Codi QR per obrir la pàgina pública"
                width="180"
                height="180"
              />
              <Link
                className="resultat__enllac"
                href={urlPublica}
                target="_blank"
                rel="noreferrer"
              >
                {urlPublica}
              </Link>
              <BotoPrincipal etiqueta="Veure la Pàgina Oberta" enPremer={enVeurePagina} />
            </section>

            <section className="resultat__targeta" aria-labelledby="resultat-baixar">
              <h2 className="resultat__targeta-titol" id="resultat-baixar">
                Què pots baixar
              </h2>
              <ul className="resultat__baixades">
                {urlSrt && (
                  <li>
                    <a className="resultat__baixa" href={urlSrt} download>
                      Subtítols · SRT
                    </a>
                  </li>
                )}
                {urlVtt && (
                  <li>
                    <a className="resultat__baixa" href={urlVtt} download>
                      Subtítols · VTT
                    </a>
                  </li>
                )}
                {teVideo && (
                  <li>
                    <a
                      className="resultat__baixa"
                      href={`${urlPublica}/video.mp4`}
                      download
                    >
                      Vídeo amb subtítols · MP4
                    </a>
                  </li>
                )}
              </ul>
              <p className="resultat__nota">
                La veu i la lectura fàcil també són a la Pàgina Oberta, a punt
                d'escoltar i llegir.
              </p>
            </section>
          </div>
        ) : (
          <p className="resultat__avis" role="alert">
            Encara no s'ha pogut publicar el projecte. Torna a la pantalla de
            publicar i tria almenys una sortida.
          </p>
        )}

        <div className="resultat__accions">
          <BotoPrincipal
            variant="secundari"
            etiqueta="Torna a publicar"
            enPremer={enTornar}
          />
          <BotoPrincipal etiqueta="Crea un projecte nou" enPremer={enNouProjecte} />
        </div>
      </main>
    </div>
  )
}

export default Resultat
