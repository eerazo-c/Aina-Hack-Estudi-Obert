/* Resultat de l’exportació: ofereix el SRT generat pel backend per al projecte actual. */

import { Button } from 'react-aria-components'
import { obtenirUrlSubtitols } from '../api.js'
import '../estils/tokens.css'
import './Resultat.css'

function Resultat({ projecte, enTornar, enNouProjecte }) {
  const urlSrt = projecte?.id ? obtenirUrlSubtitols(projecte.id, 'srt') : null
  const urlVtt = projecte?.id ? obtenirUrlSubtitols(projecte.id, 'vtt') : null

  return (
    <main className="pantalla--resultat">
      <h1>Subtítols a punt</h1>
      <p>La transcripció revisada de «{projecte?.titol || 'Projecte'}» ja es pot descarregar.</p>
      {urlSrt && urlVtt ? (
        <div className="resultat__baixades">
          <a className="resultat__baixa" href={urlSrt}>Baixa el SRT</a>
          <a className="resultat__baixa" href={urlVtt}>Baixa el VTT</a>
        </div>
      ) : (
        <p role="alert">No hi ha cap projecte preparat per exportar.</p>
      )}
      <p className="resultat__nota">
        Aquest fitxer conté els subtítols sincronitzats. Encara no es genera un vídeo amb els subtítols incrustats.
      </p>
      <div className="resultat__accions">
        <Button onPress={enTornar}>Torna a publicar</Button>
        <Button onPress={enNouProjecte}>Crea un projecte nou</Button>
      </div>
    </main>
  )
}

export default Resultat
