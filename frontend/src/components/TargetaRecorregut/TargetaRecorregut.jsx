/* Targeta de recorregut (Parla / Signa / Escriu) de la pantalla Inici.
   Targeta de color sòlid amb peça de la marca, títol, descripció i "Comença". */

import { Button } from 'react-aria-components'
import './TargetaRecorregut.css'

/* Peça de la marca (porta oberta) en un sol color, com a les targetes del Figma. */
function SimbolMarca() {
  return (
    <svg viewBox="0 0 40 40" fill="none" aria-hidden="true" focusable="false">
      <path
        d="M31.6949 20.8475C33.0442 21.6265 34.2269 22.6637 35.1754 23.8997C36.1238 25.1358 36.8196 26.5466 37.2228 28.0516C37.6261 29.5566 37.729 31.1262 37.5256 32.671C37.3222 34.2157 36.8166 35.7052 36.0376 37.0545L29.2855 33.1562C29.8249 32.2219 29.9711 31.1116 29.6919 30.0695C29.4127 29.0274 28.7309 28.1389 27.7966 27.5995L31.6949 20.8475Z"
        fill="currentColor"
      />
      <path
        d="M18.8136 32.7119C15.6669 32.7119 12.6492 31.4619 10.4242 29.2369C8.19915 27.0119 6.94916 23.9941 6.94916 20.8475H14.7458C14.7458 21.9263 15.1743 22.961 15.9372 23.7238C16.7001 24.4867 17.7347 24.9153 18.8136 24.9153V32.7119Z"
        fill="currentColor"
      />
      <path
        d="M6.94916 19.8305C6.94916 16.6839 8.19915 13.6661 10.4242 11.4411C12.6492 9.2161 15.6669 7.9661 18.8136 7.9661V15.7627C17.7347 15.7627 16.7001 16.1913 15.9372 16.9541C15.1743 17.717 14.7458 18.7517 14.7458 19.8305H6.94916Z"
        fill="currentColor"
      />
      <path
        d="M19.8305 7.9661C21.3886 7.9661 22.9314 8.27298 24.3708 8.86923C25.8103 9.46547 27.1182 10.3394 28.2199 11.4411C29.3216 12.5428 30.1955 13.8507 30.7918 15.2902C31.388 16.7297 31.6949 18.2725 31.6949 19.8305H23.8983C23.8983 18.7517 23.4697 17.717 22.7069 16.9541C21.944 16.1913 20.9094 15.7627 19.8305 15.7627V7.9661Z"
        fill="currentColor"
      />
    </svg>
  )
}

/**
 * Targeta per triar un recorregut de creació.
 * @param {Object} props
 * @param {string} props.mode — 'parla' | 'signa' | 'escriu'
 * @param {string} props.titol — Títol del recorregut
 * @param {string} props.desc — Descripció
 * @param {Function} [props.enSeleccionar] — Callback amb el mode
 */
function TargetaRecorregut({ mode, titol, desc, enSeleccionar }) {
  return (
    <Button
      className={`targeta-recorregut targeta-recorregut--${mode}`}
      onPress={() => enSeleccionar?.(mode)}
      aria-label={`${titol}. ${desc}`}
    >
      <span className="targeta-recorregut__simbol" aria-hidden="true">
        <SimbolMarca />
      </span>
      <span className="targeta-recorregut__titol">{titol}</span>
      <span className="targeta-recorregut__desc">{desc}</span>
      <span className="targeta-recorregut__comenca">
        Comença <span aria-hidden="true">→</span>
      </span>
    </Button>
  )
}

export default TargetaRecorregut