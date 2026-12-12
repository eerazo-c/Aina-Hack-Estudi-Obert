/* Pantalla d'onboarding (04.1.2 Benvinguda + 04.1.3 La teva veu).
   Pas 1: "Com treballes?" (amb so / sense so). Pas 2: "Com vols sonar?" (variant + veu). */

import { useState } from 'react'
import { Button } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import EleccioSo from '../components/EleccioSo/EleccioSo'
import EleccioVeu from '../components/EleccioVeu/EleccioVeu'
import './Onboarding.css'

/**
 * Pantalla d'onboarding (primera visita).
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 * @param {Function} [props.onCompletat] — Quan s'acaba l'onboarding
 */
function Onboarding({ onCanviaPantalla, onCompletat }) {
  const [pas, setPas] = useState(1)
  const [so, setSo] = useState('amb-so')
  const [variant, setVariant] = useState('central')
  const [veu, setVeu] = useState('veu-1')

  const acaba = () => onCompletat?.({ so, variant, veu })

  return (
    <div className="onboarding" data-tema="clar">
      <BarraSuperior variant="landing" enCanviarPantalla={onCanviaPantalla} />

      <main className="onboarding__main">
        {pas === 1 && (
          <>
            <header className="onboarding__cap">
              <p className="onboarding__pas">Pas 1 de 2 · Només t'ho preguntem una vegada</p>
              <h1 className="onboarding__titol">Com treballes?</h1>
            </header>

            <EleccioSo valor={so} enCanviar={setSo} />

            <div className="onboarding__peu">
              <p className="onboarding__peu-nota">
                Mida, contrast, color i moviment. Ho pots canviar quan vulguis des
                del botó Aa, a totes les pantalles.
              </p>
              <Button className="onboarding__continua" onPress={() => setPas(2)}>
                Continua
              </Button>
            </div>
          </>
        )}

        {pas === 2 && (
          <>
            <header className="onboarding__cap">
              <p className="onboarding__pas">Pas 2 de 2 · Ho pots canviar al teu perfil</p>
              <h1 className="onboarding__titol">Com vols sonar?</h1>
            </header>

            <EleccioVeu
              variant={variant}
              veu={veu}
              enCanviarVariant={setVariant}
              enCanviarVeu={setVeu}
            />

            <div className="onboarding__peu">
              <Button className="onboarding__salta" onPress={acaba}>
                Salta
              </Button>
              <Button className="onboarding__continua" onPress={acaba}>
                Continua
              </Button>
            </div>
          </>
        )}
      </main>
    </div>
  )
}

export default Onboarding