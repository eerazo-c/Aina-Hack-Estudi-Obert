/* Logo d'Estudi Obert segons el set de marca del Figma.
   Símbol: la porta oberta amb una peça de color (l'accent del mode).
   Variants: `parla` (corall), `signa` (blau), `escriu` (menta) i `tothom`
   (les tres peces alhora). El text és «Estudi Obert» amb la tipografia de títols. */

import './Logo.css'

const MODES_AMB_ACCENT = ['parla', 'signa', 'escriu']

function SimbolMode() {
  return (
    <svg
      className="logo__simbol"
      viewBox="0 0 40 40"
      fill="none"
      aria-hidden="true"
      focusable="false"
    >
      {/* Peça de color del mode (la porta oberta) */}
      <path
        d="M31.6949 20.8475C33.0442 21.6265 34.2269 22.6637 35.1754 23.8997C36.1238 25.1358 36.8196 26.5466 37.2228 28.0516C37.6261 29.5566 37.729 31.1262 37.5256 32.671C37.3222 34.2157 36.8166 35.7052 36.0376 37.0545L29.2855 33.1562C29.8249 32.2219 29.9711 31.1116 29.6919 30.0695C29.4127 29.0274 28.7309 28.1389 27.7966 27.5995L31.6949 20.8475Z"
        fill="var(--logo-acent)"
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

function SimbolTothom() {
  return (
    <svg
      className="logo__simbol"
      viewBox="0 0 120 120"
      fill="none"
      aria-hidden="true"
      focusable="false"
    >
      <path
        d="M95.0848 62.5424C99.1327 64.8795 102.681 67.991 105.526 71.6992C108.372 75.4075 110.459 79.6399 111.669 84.1548C112.878 88.6697 113.187 93.3787 112.577 98.0129C111.967 102.647 110.45 107.116 108.113 111.164L87.8566 99.4687C89.4749 96.6658 89.9134 93.3348 89.0757 90.2085C88.238 87.0823 86.1928 84.4168 83.3898 82.7986L95.0848 62.5424Z"
        fill="var(--color-escriu)"
      />
      <path
        d="M56.4407 98.1356C47.0008 98.1356 37.9475 94.3856 31.2725 87.7106C24.5975 81.0356 20.8475 71.9823 20.8475 62.5424H44.2373C44.2373 65.7789 45.523 68.8829 47.8116 71.1715C50.1002 73.4601 53.2042 74.7458 56.4407 74.7458V98.1356Z"
        fill="currentColor"
      />
      <path
        d="M7.81941 10.8703C15.9946 6.15032 25.71 4.87127 34.8282 7.3145C43.9465 9.75773 51.7207 15.7231 56.4407 23.8983L36.1845 35.5932C34.5662 32.7903 31.9007 30.745 28.7745 29.9073C25.6482 29.0697 22.3173 29.5082 19.5143 31.1265L7.81941 10.8703Z"
        fill="var(--color-signa)"
      />
      <path
        d="M59.4915 23.8983C61.8286 19.8504 64.9401 16.3024 68.6484 13.4569C72.3566 10.6115 76.589 8.52426 81.1039 7.3145C85.6188 6.10473 90.3278 5.79609 94.962 6.40619C99.5962 7.01629 104.065 8.53319 108.113 10.8703L96.4178 31.1265C93.6149 29.5082 90.2839 29.0697 87.1577 29.9073C84.0314 30.745 81.366 32.7903 79.7477 35.5932L59.4915 23.8983Z"
        fill="var(--color-parla)"
      />
    </svg>
  )
}

/**
 * Logo de la marca.
 * @param {Object} props
 * @param {'parla'|'signa'|'escriu'|'tothom'} [props.mode] — Accent del símbol
 * @param {boolean} [props.ambText] — Mostra «estudi obert» al costat
 */
function Logo({ mode = 'tothom', ambText = true }) {
  const modeAmbAccent = MODES_AMB_ACCENT.includes(mode) ? mode : 'tothom'
  return (
    <div className={`logo logo--${modeAmbAccent}`}>
      {modeAmbAccent === 'tothom' ? <SimbolTothom /> : <SimbolMode />}
      {ambText && <span className="logo__text">estudi obert</span>}
    </div>
  )
}

export default Logo
