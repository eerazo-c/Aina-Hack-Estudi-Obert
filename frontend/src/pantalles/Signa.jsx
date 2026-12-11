/* Pantalla del mode Signa (F02).
   Flux: pujar vídeo → gravar amb càmera → processar (reconeixement de signes) →
   editor de signes. Reutilitza els components de captura de Parla i afegeix
   l'editor propi de signes (SignaEditor). */

import { useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ParlaPujada from '../components/ParlaPujada/ParlaPujada'
import ParlaGravacio from '../components/ParlaGravacio/ParlaGravacio'
import ParlaProcessant from '../components/ParlaProcessant/ParlaProcessant'
import SignaEditor from '../components/SignaEditor/SignaEditor'
import './Signa.css'

/* Capçalera del mode Signa (símbol blau + títol + descripció). */
function SignaCap({ desc }) {
  return (
    <div className="signa-cap">
      <svg
        className="signa-cap__simbol"
        viewBox="0 0 48 48"
        fill="none"
        aria-hidden="true"
        focusable="false"
      >
        <rect width="48" height="48" rx="8" fill="var(--color-signa)" />
        <circle cx="48" cy="48" r="30" fill="var(--color-fons)" />
      </svg>
      <h1 className="signa-cap__titol">Signa</h1>
      <p className="signa-cap__desc">{desc}</p>
    </div>
  )
}

/**
 * Pantalla completa del mode Signa.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació entre pantalles
 * @param {Function} [props.onCompleta] — Callback en acabar (anar a publicar)
 */
function Signa({ onCanviaPantalla, onCompleta }) {
  const [pas, setPas] = useState('pujada')

  const gestionaTriaFitxer = () => setPas('processant')
  const gestionaEnviaGravacio = () => setPas('processant')
  const gestionaCompletat = () => setPas('editor')

  return (
    <div className="pantalla-signa" data-tema="clar">
      <BarraSuperior enCanviarPantalla={onCanviaPantalla} />

      <main className="pantalla-signa__main">
        {pas === 'pujada' && (
          <>
            <SignaCap desc="Puja un vídeo on surtis signant o grava'l ara amb la càmera. Reconeixem els signes d'un vocabulari tancat." />
            <ParlaPujada
              enTriaFitxer={gestionaTriaFitxer}
              enGrava={() => setPas('gravacio')}
            />
          </>
        )}

        {pas === 'gravacio' && (
          <>
            <SignaCap desc="Grava't signant davant la càmera. Mantén les mans dins del marc." />
            <ParlaGravacio
              enEnvia={gestionaEnviaGravacio}
              enTorna={() => setPas('pujada')}
            />
          </>
        )}

        {pas === 'processant' && (
          <>
            <SignaCap desc="Estem mirant els teus signes..." />
            <ParlaProcessant
              titol="Estem mirant els teus signes"
              desc="Trigarà uns 40 segons. Pots tancar aquesta pestanya: ho desem tot."
              passos={[
                { titol: 'Detectem les mans', icona: '✋' },
                { titol: 'Reconeixem els signes', icona: '🤟' },
                { titol: 'Escrivim els subtítols', icona: '✍' },
              ]}
              onCompletat={gestionaCompletat}
              onCancela={() => setPas('pujada')}
            />
          </>
        )}

        {pas === 'editor' && (
          <>
            <SignaCap desc="Revisa els signes que hem reconegut. On dubtem, tria l'opció correcta." />
            <SignaEditor onDescripcio={() => {}} onPublicar={onCompleta} />
          </>
        )}
      </main>
    </div>
  )
}

export default Signa