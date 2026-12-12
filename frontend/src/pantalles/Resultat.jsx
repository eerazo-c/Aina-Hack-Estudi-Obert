/* Resultat de la publicació (04.6.3_Resultat): enllaç públic, QR, descàrregues
   dels subtítols, el vídeo amb subtítols i accés a la Pàgina Oberta. */

import { Button, Link } from 'react-aria-components'
import { obtenirUrlSubtitols, urlPaginaOberta } from '../api.js'
import './Resultat.css'

function Resultat({ projecte, enTornar, enNouProjecte, enVeurePagina }) {
  const projecteId = projecte?.id
  const urlSrt = projecteId ? obtenirUrlSubtitols(projecteId, 'srt') : null
  const urlVtt = projecteId ? obtenirUrlSubtitols(projecteId, 'vtt') : null
  const urlPublica = projecteId ? urlPaginaOberta(projecteId) : null
  const publicat = projecte?.estat === 'publicat'
  const teVideo = publicat && projecte?.mode !== 'escriu'

  return (
    <main className="pantalla--resultat">
      <h1>Ja està a punt</h1>
      <p>
        El projecte &laquo;{projecte?.titol || 'Projecte'}&raquo; ja té els subtítols, la veu i la
        versió fàcil generats.
      </p>

      {publicat && urlPublica ? (
        <section className="resultat__compartir" aria-label="Compartir">
          <img
            className="resultat__qr"
            src={`${urlPublica}/qr.svg`}
            alt="Codi QR per obrir la pàgina pública"
            width="160"
            height="160"
          />
          <p>
            <Link href={urlPublica} target="_blank" rel="noreferrer">
              {urlPublica}
            </Link>
          </p>
          <Button onPress={enVeurePagina}>Veure la Pàgina Oberta</Button>
        </section>
      ) : (
        <p role="alert">Encara no s'ha pogut publicar el projecte.</p>
      )}

      {urlSrt && urlVtt ? (
        <div className="resultat__baixades">
          <a className="resultat__baixa" href={urlSrt}>
            Baixa els subtítols (.srt)
          </a>
          <a className="resultat__baixa" href={urlVtt}>
            Baixa els subtítols (.vtt)
          </a>
          {teVideo ? (
            <a className="resultat__baixa" href={`${urlPublica}/video.mp4`} download>
              Baixa el vídeo amb subtítols (.mp4)
            </a>
          ) : null}
        </div>
      ) : null}

      <div className="resultat__accions">
        <Button onPress={enTornar}>Torna a publicar</Button>
        <Button onPress={enNouProjecte}>Crea un projecte nou</Button>
      </div>
    </main>
  )
}

export default Resultat
