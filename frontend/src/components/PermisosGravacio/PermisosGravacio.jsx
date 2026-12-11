/* Pantalla "Primera gravació · 1 de 2": permisos de càmera i micròfon (04.1.7).
   Explica què es demana i què se'n fa abans que el navegador demani permís. */

import { Button } from 'react-aria-components'
import './PermisosGravacio.css'

const PUNTS = [
  {
    titol: 'Només mentre graves',
    desc: 'No es grava res fins que prems «Grava».',
  },
  {
    titol: "Ho pots desactivar quan vulguis",
    desc: "Des de la icona del cadenat, al costat de l'adreça.",
  },
  {
    titol: 'Si no tens càmera o no vols',
    desc: 'Pots pujar un vídeo o fer servir Escriu.',
  },
]

/**
 * Permisos de gravació (pas 1 de 2).
 * @param {Object} props
 * @param {Function} [props.enDonaPermis] — "Dona permís"
 * @param {Function} [props.enAraNo] — "Ara no, pujaré un vídeo"
 */
function PermisosGravacio({ enDonaPermis, enAraNo }) {
  return (
    <div className="permisos">
      <p className="permisos__etapa">Primera gravació · 1 de 2</p>
      <h1 className="permisos__titol">Per gravar-te, necessitem la càmera i el micròfon</h1>
      <p className="permisos__desc">
        El navegador et demanarà permís ara. Això és el que en fem:
      </p>

      <ul className="permisos__punts">
        {PUNTS.map((p) => (
          <li key={p.titol} className="permisos__punt">
            <span className="permisos__punt-marca" aria-hidden="true">✓</span>
            <div>
              <p className="permisos__punt-titol">{p.titol}</p>
              <p className="permisos__punt-desc">{p.desc}</p>
            </div>
          </li>
        ))}
      </ul>

      <div className="permisos__accions">
        <Button className="permisos__boto permisos__boto--principal" onPress={enDonaPermis}>
          Dona permís
        </Button>
        <Button className="permisos__boto" onPress={enAraNo}>
          Ara no, pujaré un vídeo
        </Button>
      </div>

      <div className="permisos__bloqueig">
        <p className="permisos__bloqueig-titol">Has dit que no sense voler?</p>
        <p className="permisos__bloqueig-desc">
          Toca el cadenat de la barra d'adreces › Càmera i micròfon › Permet.
          Després torna a aquesta pàgina.
        </p>
      </div>
    </div>
  )
}

export default PermisosGravacio