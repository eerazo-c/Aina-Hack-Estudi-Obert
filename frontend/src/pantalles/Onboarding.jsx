/* Pantalla d'onboarding (04.1.2 Benvinguda + 04.1.3 La teva veu).
   Pas 1: "Com treballes?" (amb so / sense so). Pas 2: "Com vols sonar?" (variant + veu). */

import { useEffect, useState } from 'react'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import BotoPrincipal from '../components/BotoPrincipal/BotoPrincipal'
import EleccioSo from '../components/EleccioSo/EleccioSo'
import EleccioVeu from '../components/EleccioVeu/EleccioVeu'
import { obtenirVeus } from '../api'
import { usePreferencies } from '../hooks/usePreferencies'
import './Onboarding.css'

const TOTAL_PASSOS = 2

/**
 * Pantalla d'onboarding (primera visita).
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 * @param {Function} [props.onCompletat] — Quan s'acaba l'onboarding
 */
function Onboarding({ onCanviaPantalla, onCompletat }) {
  const [pas, setPas] = useState(1)
  const { preferencies, canviaPreferencia } = usePreferencies()
  const [veus, setVeus] = useState([])
  const { so, variant, veu } = preferencies

  // Les veus són les reals del backend; si no hi són, el selector mostra les d'exemple.
  useEffect(() => {
    let vigent = true
    obtenirVeus()
      .then((llista) => {
        if (vigent) setVeus(Array.isArray(llista) ? llista : [])
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [])

  const acaba = () => onCompletat?.({ so, variant, veu })

  // En canviar de variant es tria la primera veu d'aquella variant, si n'hi ha.
  const canviaVariant = (novaVariant) => {
    canviaPreferencia('variant')(novaVariant)
    const primera = veus.find((v) => v.variant === novaVariant)
    if (primera) canviaPreferencia('veu')(primera.id)
  }

  // En triar una veu, la variant passa a ser la seva (cada veu és d'un dialecte).
  const canviaVeu = (idVeu) => {
    canviaPreferencia('veu')(idVeu)
    const triada = veus.find((v) => v.id === idVeu)
    if (triada?.variant) canviaPreferencia('variant')(triada.variant)
  }

  return (
    <div className="onboarding" data-tema="fosc">
      <BarraSuperior
        variant="landing"
        mostraNavegacio={false}
        mostraProjectes={false}
        enSalta={acaba}
        enCanviarPantalla={onCanviaPantalla}
      />

      <main className="onboarding__main">
        {pas === 1 && (
          <>
            <header className="onboarding__cap">
              <p className="onboarding__pas">
                Pas 1 de {TOTAL_PASSOS} · Només t'ho preguntem una vegada
              </p>
              <h1 className="onboarding__titol">Com treballes?</h1>
            </header>

            <EleccioSo valor={so} enCanviar={canviaPreferencia('so')} />

            <div className="onboarding__peu onboarding__peu--pas1">
              <div className="onboarding__ajustos-grup">
                <span className="onboarding__ajustos">
                  <span aria-hidden="true">AA</span> Mida, contrast, color i moviment
                </span>
                <p className="onboarding__peu-nota">
                  Ho pots canviar quan vulguis des del botó Aa, a totes les pantalles.
                </p>
              </div>
              <BotoPrincipal etiqueta="Continua" enPremer={() => setPas(2)} />
            </div>
          </>
        )}

        {pas === 2 && (
          <>
            <header className="onboarding__cap">
              <p className="onboarding__pas">
                Pas 2 de {TOTAL_PASSOS} · Ho pots canviar al teu perfil
              </p>
              <h1 className="onboarding__titol">Com vols sonar?</h1>
            </header>

            <EleccioVeu
              variant={variant}
              veu={veu}
              veus={veus}
              enCanviarVariant={canviaVariant}
              enCanviarVeu={canviaVeu}
            />

            <div className="onboarding__peu">
              <BotoPrincipal variant="secundari" etiqueta="Salta" enPremer={acaba} />
              <BotoPrincipal etiqueta="Continua" enPremer={acaba} />
              <p className="onboarding__peu-nota">
                La veu és sintètica (Matxa, d'Aina). Ho diem sempre a qui t'escolta.
              </p>
            </div>
          </>
        )}
      </main>
    </div>
  )
}

export default Onboarding