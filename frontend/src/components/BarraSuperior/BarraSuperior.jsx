/* Barra superior del lloc, segons el component «Barra superior» del Figma.
   variant="app" (per defecte): píldora negra amb logo, Projectes / Com funciona,
   «Obre amb un enllaç d'edició», «Nou projecte» i Ajuda / AA / perfil.
   variant="projecte": logo + títol + passos Entrada/Revisa/Publica + accions.
   variant="landing": illa blanca de la portada. */

import { Button } from 'react-aria-components'
import Logo from '../Logo/Logo'
import './BarraSuperior.css'

/* Icona d'interrogant (Ajuda) */
function IconaAjuda() {
  return (
    <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="10" cy="10" r="7.5" />
      <path d="M7.8 7.6a2.2 2.2 0 1 1 3 2c-.6.3-.8.8-.8 1.4" />
      <line x1="10" y1="14" x2="10" y2="14" />
    </svg>
  )
}

function Avatar() {
  return (
    <img
      className="barra-superior__avatar"
      src="/avatar.svg"
      alt=""
      width="36"
      height="36"
    />
  )
}

/* El logo torna a l'inici des de qualsevol pantalla de projecte. */
function LogoBoto({ mode, enCanviarPantalla }) {
  return (
    <Button
      className="barra-superior__logo"
      aria-label="Torna a l'inici"
      onPress={() => enCanviarPantalla?.('inici')}
    >
      <Logo mode={mode} />
    </Button>
  )
}

/* Desplaça suaument fins a un element per id */
function desplaçaA(id) {
  const el = document.getElementById(id)
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

const PASSOS = ['Entrada', 'Revisa', 'Publica']

/* Estat dels passos: fet (✓), actiu (punt del color del mode) o pendent (número). */
function Passos({ actual }) {
  return (
    <ol className="barra-superior__passos" aria-label="Passos del projecte">
      {PASSOS.map((nom, index) => {
        const fet = index < actual
        const actiu = index === actual
        return (
          <li key={nom} className={`barra-superior__pas${fet ? ' barra-superior__pas--fet' : ''}`}>
            <span
              className={`barra-superior__pas-icona${actiu ? ' barra-superior__pas-icona--actiu' : ''}`}
              aria-hidden="true"
            >
              {fet ? '✓' : actiu ? <span className="barra-superior__pas-punt" /> : index + 1}
            </span>
            <span>{nom}</span>
          </li>
        )
      })}
    </ol>
  )
}

function Utilitats({ enCanviarPantalla, enAjustos }) {
  const obreAjustos = () => {
    if (enAjustos) {
      enAjustos()
      return
    }
    // Des d'una altra pantalla, es marca que el perfil s'obri a Ajustos.
    try {
      window.sessionStorage.setItem('estudi-obert-ajustos', '1')
    } catch {
      // Sense emmagatzematge: s'obre el perfil i la persona pot triar Ajustos.
    }
    enCanviarPantalla?.('perfil')
  }

  return (
    <div className="barra-superior__utilitats">
      <Button
        className="barra-superior__util"
        aria-label="Ajuda"
        onPress={() => enCanviarPantalla?.('estats')}
      >
        <IconaAjuda />
        <span className="barra-superior__util-text">Ajuda</span>
      </Button>
      <Button
        className="barra-superior__util barra-superior__util--aa"
        aria-label="Mida del text i contrast"
        onPress={obreAjustos}
      >
        AA
      </Button>
      <Button
        className="barra-superior__perfil"
        aria-label="El meu perfil"
        onPress={() => enCanviarPantalla?.('perfil')}
      >
        <Avatar />
      </Button>
    </div>
  )
}


function BarraSuperior({
  variant = 'app',
  mode = 'tothom',
  mostraNavegacio = true,
  mostraProjectes = true,
  enSalta,
  enNovaProjecte,
  enObrirEnllac,
  enAjustos,
  enCanviarPantalla,
  titolProjecte,
  pas = 0,
  etiquetaContinua = 'Continua a publicar',
  enContinua,
  enProva,
  enEdita,
  enComparteix,
  etiquetaComparteix = 'Comparteix',
}) {
  if (variant === 'landing') {
    return (
      <header className="barra-superior barra-superior--landing" role="banner">
        <div className="barra-superior__illa">
          <LogoBoto mode={mode} enCanviarPantalla={enCanviarPantalla} />

          {mostraNavegacio && (
            <nav className="barra-superior__nav" aria-label="Navegació de la pàgina">
              <Button
                className="barra-superior__nav-enllac"
                onPress={() => desplaçaA('com-funciona')}
              >
                Com funciona
              </Button>
              <Button
                className="barra-superior__nav-enllac"
                onPress={() => desplaçaA('com-funciona')}
              >
                Per a qui
              </Button>
            </nav>
          )}

          <span className="barra-superior__espai" aria-hidden="true" />

          {(mostraProjectes || enSalta) && (
            <div className="barra-superior__accions">
              {mostraProjectes && (
                <Button
                  className="barra-superior__boto barra-superior__boto--tinta"
                  onPress={() => enCanviarPantalla?.('projectes')}
                >
                  Els meus projectes
                </Button>
              )}
              {enSalta && (
                <Button
                  className="barra-superior__boto barra-superior__boto--tinta"
                  onPress={enSalta}
                >
                  Salta
                </Button>
              )}
            </div>
          )}

          <Utilitats enCanviarPantalla={enCanviarPantalla} enAjustos={enAjustos} />
        </div>
      </header>
    )
  }

  if (variant === 'projecte') {
    return (
      <header className={`barra-superior barra-superior--${mode} barra-superior--projecte`} role="banner">
        <div className="barra-superior__illa">
          <LogoBoto mode={mode} enCanviarPantalla={enCanviarPantalla} />
          {titolProjecte && <span className="barra-superior__titol">{titolProjecte}</span>}
          <Passos actual={pas} />
          <span className="barra-superior__espai" aria-hidden="true" />
          {enProva && (
            <Button
              className="barra-superior__boto barra-superior__boto--vora"
              onPress={enProva}
            >
              Prova-ho com…
            </Button>
          )}
          {enEdita && (
            <Button
              className="barra-superior__boto barra-superior__boto--vora"
              onPress={enEdita}
            >
              Edita
            </Button>
          )}
          {enComparteix && (
            <Button
              className="barra-superior__boto barra-superior__boto--comparteix"
              onPress={enComparteix}
            >
              {etiquetaComparteix}
            </Button>
          )}
          {enContinua && (
            <Button
              className="barra-superior__boto barra-superior__boto--mode"
              onPress={enContinua}
            >
              {etiquetaContinua}
            </Button>
          )}
          <Utilitats enCanviarPantalla={enCanviarPantalla} enAjustos={enAjustos} />
        </div>
      </header>
    )
  }

  return (
    <header className={`barra-superior barra-superior--${mode}`} role="banner">
      <div className="barra-superior__illa">
        <LogoBoto mode={mode} enCanviarPantalla={enCanviarPantalla} />

        <nav className="barra-superior__nav" aria-label="Navegació principal">
          <Button
            className="barra-superior__nav-enllac"
            onPress={() => enCanviarPantalla?.('projectes')}
          >
            Projectes
          </Button>
          <Button
            className="barra-superior__nav-enllac"
            onPress={() => desplaçaA('com-funciona')}
          >
            Com funciona
          </Button>
        </nav>

        <span className="barra-superior__espai" aria-hidden="true" />

        {(enObrirEnllac || enNovaProjecte) && (
          <div className="barra-superior__accions">
            {enObrirEnllac && (
              <Button
                className="barra-superior__boto barra-superior__boto--blanc"
                onPress={enObrirEnllac}
              >
                Obre amb un enllaç d'edició
              </Button>
            )}
            {enNovaProjecte && (
              <Button
                className="barra-superior__boto barra-superior__boto--blanc"
                onPress={enNovaProjecte}
              >
                Nou projecte
              </Button>
            )}
          </div>
        )}

        <Utilitats enCanviarPantalla={enCanviarPantalla} enAjustos={enAjustos} />
      </div>
    </header>
  )
}

export default BarraSuperior