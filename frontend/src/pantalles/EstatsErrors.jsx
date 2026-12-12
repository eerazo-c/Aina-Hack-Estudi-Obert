/* Pantalla de referència "Estats i errors" (04.9.1).
   Mostra els estats i errors del producte: cada un diu què ha passat, que el
   treball està desat i què es pot fer. Icona + text + color, mai només color. */

import { useState } from 'react'
import { Button, Checkbox } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import './EstatsErrors.css'

/* Capçalera d'estat: icona + etiqueta (Atenció / Informació). */
function Etiqueta({ tipus }) {
  const esAtencio = tipus === 'atencio'
  return (
    <span className={`estat-card__etiqueta estat-card__etiqueta--${tipus}`}>
      <span aria-hidden="true">{esAtencio ? '⚠' : 'ℹ'}</span>
      {esAtencio ? 'Atenció' : 'Informació'}
    </span>
  )
}

/**
 * Pantalla de referència d'estats i errors.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 */
function EstatsErrors({ onCanviaPantalla }) {
  const [accepta, setAccepta] = useState(false)
  const [signe, setSigne] = useState(null)
  const [missatge, setMissatge] = useState(null)

  const anarAInici = () => onCanviaPantalla?.('inici')
  const avisa = (text) => setMissatge(text)

  return (
    <div className="estats" data-tema="clar">
      <BarraSuperior enCanviarPantalla={onCanviaPantalla} />
      <main className="estats__main">
        <header className="estats__cap">
          <h1 className="estats__titol">Estats i errors</h1>
          <p className="estats__desc">
            Cada error diu què ha passat, que el treball està desat i què pots fer.
            Icona + text + color, mai només color.
          </p>
        </header>

        {missatge && (
          <p className="estats__missatge" role="status">
            {missatge}
          </p>
        )}

        <div className="estats__graella">
          {/* 1. Vídeo massa llarg */}
          <article className="estat-card">
            <Etiqueta tipus="atencio" />
            <h2 className="estat-card__titol">El vídeo dura 4:12</h2>
            <p className="estat-card__desc">
              El màxim és de 3 minuts. Pots retallar-lo aquí mateix o triar-ne un
              altre.
            </p>
            <div className="estat-card__retall" aria-hidden="true">
              {Array.from({ length: 8 }).map((_, i) => (
                <span key={i} className="estat-card__miniatura" />
              ))}
            </div>
            <div className="estat-card__accions">
              <Button
                className="estat-card__boto estat-card__boto--principal"
                onPress={() =>
                  avisa("Encara no podem retallar el vídeo des d'aquí. Tria'n un altre o torna a Inici.")
                }
              >
                Retalla'l
              </Button>
              <Button className="estat-card__boto" onPress={anarAInici}>
                Tria'n un altre
              </Button>
            </div>
          </article>

          {/* 2. Àudio baix */}
          <article className="estat-card">
            <Etiqueta tipus="atencio" />
            <h2 className="estat-card__titol">Gairebé no se sent la veu</h2>
            <p className="estat-card__desc">
              Hi ha molt soroll o el so és baix. Els subtítols poden tenir errors.
              Et marcarem les frases dubtoses.
            </p>
            <div className="estat-card__accions">
              <Button
                className="estat-card__boto estat-card__boto--principal"
                onPress={anarAInici}
              >
                Continua igualment
              </Button>
              <Button className="estat-card__boto" onPress={anarAInici}>
                Puja'n un altre
              </Button>
            </div>
          </article>

          {/* 3. Signe no reconegut */}
          <article className="estat-card">
            <Etiqueta tipus="atencio" />
            <h2 className="estat-card__titol">Aquest signe no el reconeixem</h2>
            <p className="estat-card__desc">
              Tria el que volies dir o escriu la paraula. El desarem al glossari.
            </p>
            <div className="estat-card__opcions" role="group" aria-label="Opcions de signe">
              {['FORN', 'FOC', 'CUINA'].map((g) => (
                <Button
                  key={g}
                  className={`estat-card__opcio ${signe === g ? 'estat-card__opcio--triada' : ''}`}
                  onPress={() => setSigne(g)}
                  aria-pressed={signe === g}
                >
                  {g}
                </Button>
              ))}
            </div>
            <p className="estat-card__altre">No és cap d'aquests: escriu la paraula…</p>
            <div className="estat-card__accions">
              <Button
                className="estat-card__boto estat-card__boto--principal"
                onPress={() =>
                  avisa(
                    signe
                      ? `Signe «${signe}» desat al glossari (demostració).`
                      : 'Tria un signe abans de confirmar.',
                  )
                }
                isDisabled={!signe}
              >
                Confirma
              </Button>
            </div>
          </article>

          {/* 4. Aina no respon */}
          <article className="estat-card">
            <Etiqueta tipus="informacio" />
            <h2 className="estat-card__titol">Aina no respon ara mateix</h2>
            <p className="estat-card__desc">
              Seguim en mode reserva amb resultats desats. Quan torni, ho
              actualitzarem automàticament.
            </p>
            <div className="estat-card__accions">
              <Button className="estat-card__boto estat-card__boto--principal" onPress={anarAInici}>
                D'acord
              </Button>
            </div>
          </article>

          {/* 5. Connexió perduda */}
          <article className="estat-card">
            <Etiqueta tipus="atencio" />
            <h2 className="estat-card__titol">S'ha perdut la connexió</h2>
            <p className="estat-card__desc">
              El teu treball està desat. Torna-ho a provar quan tinguis connexió.
            </p>
            <div className="estat-card__accions">
              <Button
                className="estat-card__boto estat-card__boto--principal"
                onPress={() => window.location.reload()}
              >
                Torna-ho a provar
              </Button>
            </div>
          </article>

          {/* 6. Abans de gravar (consentiment) */}
          <article className="estat-card">
            <Etiqueta tipus="informacio" />
            <h2 className="estat-card__titol">Abans de gravar</h2>
            <p className="estat-card__desc">
              Desarem el vídeo 30 dies al servidor del projecte i després
              l'esborrarem. No l'usarem per entrenar cap model. En Signa es veurà la
              teva cara.
            </p>
            <Checkbox
              className="estat-card__consent"
              isSelected={accepta}
              onChange={setAccepta}
            >
              He llegit i accepto com es desa el vídeo
            </Checkbox>
            <div className="estat-card__accions">
              <Button
                className="estat-card__boto estat-card__boto--principal"
                isDisabled={!accepta}
                onPress={() => {
                  setAccepta(true)
                  avisa('Consentiment acceptat. Pots continuar des de Parla, Signa o Escriu.')
                }}
              >
                Accepto i continuo
              </Button>
            </div>
          </article>
        </div>
      </main>
    </div>
  )
}

export default EstatsErrors