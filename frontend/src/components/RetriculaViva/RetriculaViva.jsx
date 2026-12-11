/* Retícula viva: quadrats i quarts de cercle animats.
   Decoratiu, accessible (aria-hidden). */

import './RetriculaViva.css'

function RetriculaViva() {
  return (
    <div className="retacula-viva" aria-hidden="true">
      <div className="retacula-viva__mòdul retacula-viva__mòdul--parla" />
      <div className="retacula-viva__quart" />
      <div className="retacula-viva__quart" />
      <div className="retacula-viva__mòdul" />
      <div className="retacula-viva__quart" />
      <div className="retacula-viva__quart" />
      <div className="retacula-viva__quart" />
      <div className="retacula-viva__mòdul" />
      <div className="retacula-viva__quart" />
      <div className="retacula-viva__quart" />
      <div className="retacula-viva__mòdul" />
      <div className="retacula-viva__quart" />
    </div>
  )
}

export default RetriculaViva