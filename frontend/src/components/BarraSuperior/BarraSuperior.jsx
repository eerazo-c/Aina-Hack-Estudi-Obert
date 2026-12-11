/* Barra superior del lloc.
   variant="landing": illa blanca amb logo, navegació, accions (Els meus projectes,
   Obre amb un enllaç d'edició) i Ajuda/Aa/perfil, com al Figma de la Landing.
   variant="app" (per defecte): logo + pestanyes de navegació de l'aplicació. */

import { Button } from 'react-aria-components'
import Logo from '../Logo/Logo'
import BotoPrincipal from '../BotoPrincipal/BotoPrincipal'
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

/* Icona de mida de text (Aa) */
function IconaMida() {
  return (
    <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M2 16 6 5l4 11M3.2 12.5h5.6" />
      <path d="M13 16l2.6-7 2.6 7M13.7 13.5h3.8" />
    </svg>
  )
}

/* Desplaça suaument fins a un element per id */
function desplaçaA(id) {
  const el = document.getElementById(id)
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function BarraSuperior({ variant = 'app', enCanviarPantalla }) {
  if (variant === 'landing') {
    return (
      <header className="barra-superior barra-superior--landing" role="banner">
        <div className="barra-superior__illa">
          <Logo />

          {/* Navegació */}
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

          <span className="barra-superior__espai" aria-hidden="true" />

          {/* Accions */}
          <div className="barra-superior__accions">
            <BotoPrincipal
              variant="secundari"
              mida="petit"
              etiqueta="Els meus projectes"
              enPremer={() => enCanviarPantalla?.('projectes')}
            />
            <BotoPrincipal
              variant="principal"
              mida="petit"
              etiqueta="Obre amb un enllaç d'edició"
              enPremer={() => enCanviarPantalla?.('projectes')}
            />
          </div>

          {/* Utilitats */}
          <Button
            className="barra-superior__util"
            aria-label="Ajuda"
            onPress={() => enCanviarPantalla?.('estats')}
          >
            <IconaAjuda />
            <span className="barra-superior__util-text">Ajuda</span>
          </Button>
          <Button className="barra-superior__util" aria-label="Mida del text i contrast">
            <IconaMida />
          </Button>
          <Button className="barra-superior__perfil" aria-label="El meu perfil" />
        </div>
      </header>
    )
  }

  // Variant per a l'aplicació
  const pantalles = [
    { id: 'portada', etiqueta: 'Inici' },
    { id: 'projectes', etiqueta: 'Projectes' },
    { id: 'perfil', etiqueta: 'Perfil' },
  ]

  return (
    <header className="barra-superior" role="banner">
      <div className="barra-superior__esquerra">
        <Logo />
        <div className="barra-superior__illa-nav" role="tablist" aria-label="Navegació principal">
          {pantalles.map((p) => (
            <Button
              key={p.id}
              className="barra-superior__enllaç"
              onPress={() => enCanviarPantalla?.(p.id)}
            >
              {p.etiqueta}
            </Button>
          ))}
        </div>
      </div>
      <div className="barra-superior__dreta" />
    </header>
  )
}

export default BarraSuperior