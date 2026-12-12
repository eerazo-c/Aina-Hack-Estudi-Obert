/* Resultat de la publicacio (04.6.3_Resultat): enllac public, QR, descarregues
   dels subtitols i acces a la Pagina Oberta. */

import { Button, Link } from 'react-aria-components'
import { obtenirUrlSubtitols, urlPaginaOberta } from '../api.js'
import './Resultat.css'

function Resultat({ projecte, enTornar, enNouProjecte, enVeurePagina }) {
  const projecteId = projecte?.id
  const urlSrt = projecteId ? obtenirUrlSubtitols(projecteId, 'srt') : null
  const urlVtt = projecteId ? obtenirUrlSubtitols(projecteId, 'vtt') : null
  const urlPublica = projecteId ? urlPaginaOberta(projecteId) : null
  const publicat = projecte?.estat === 'publicat'

  return (
    <main className="pantalla--resultat">
      <h1>Ja est\u00e0 a punt</h1>
      <p>
        El projecte &laquo;{projecte?.titol || 'Projecte'}&raquo; ja t\u00e9 els subt\u00ectols, la veu i la
        versi\u00f3 f\u00e0cil generats.
      </p>

      {publicat && urlPublica ? (
        <section className="resultat__compartir" aria-label="Compartir">
          <img
            className="resultat__qr"
            src={`${urlPublica}/qr.svg`}
            alt="Codi QR per obrir la p\u00e0gina p\u00fablica"
            width="160"
            height="160"
          />
          <p>
            <Link href={urlPublica} target="_blank" rel="noreferrer">
              {urlPublica}
            </Link>
          </p>
          <Button onPress={enVeurePagina}>Veure la P\u00e0gina Oberta</Button>
        </section>
      ) : (
        <p role="alert">Encara no s'ha pogut publicar el projecte.</p>
      )}

      {urlSrt && urlVtt ? (
        <div className="resultat__baixades">
          <a className="resultat__baixa" href={urlSrt}>
            Baixa els subt\u00ectols (.srt)
          </a>
          <a className="resultat__baixa" href={urlVtt}>
            Baixa els subt\u00ectols (.vtt)
          </a>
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
