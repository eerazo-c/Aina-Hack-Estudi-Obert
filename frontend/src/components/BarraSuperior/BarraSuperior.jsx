/* Barra superior del lloc: logo + navegació.
   Component sticky amb illa de navegació i accions. */

import Logo from '../Logo/Logo'
import './BarraSuperior.css'

function BarraSuperior({ enCanviarPantalla }) {
  const pantalles = [
    { id: 'portada', etiqueta: 'Inici' },
    { id: 'projectes', etiqueta: 'Projectes' },
    { id: 'perfil', etiqueta: 'Perfil' },
  ]

  return (
    <header className="barra-superior" role="banner">
      <div className="barra-superior__esquerra">
        <Logo />

        {/* Illa de navegació lateral */}
        <div className="barra-superior__illa" role="tablist" aria-label="Navegació principal">
          {pantalles.map((p) => (
            <button
              key={p.id}
              className="barra-superior__enllaç"
              role="tab"
              aria-selected={p.id === 'portada'}
              onClick={() => enCanviarPantalla?.(p.id)}
            >
              {p.etiqueta}
            </button>
          ))}
        </div>
      </div>

      <div className="barra-superior__dreta">
        {/* A future: idioma, tema fosc, accés */}
      </div>
    </header>
  )
}

export default BarraSuperior