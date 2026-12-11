// Component de marca en la línia de temps.
// Mostra el dubte del segment (confianca_baixa, audio_baix, soroll, null) amb un color.

import '../estils/tokens.css';
import './Marca.css';

export default function Marca({ dubte, activa, onClic, ordre }) {
  const color = dubte === 'confianca_baixa'
    ? 'var(--color-error)'
    : dubte === 'audio_baix'
    ? 'var(--primitiu-blau)'
    : dubte === 'soroll'
    ? 'var(--primitiu-corall)'
    : 'var(--color-signa)';

  return (
    <button
      className={`marca ${activa ? 'marca--activa' : ''}`}
      onClick={() => onClic?.(ordre)}
      aria-label={`Marcador ${ordre}${dubte ? ': ' + dubte : ''}`}
      style={{ '--marca-color': color }}
    >
      <span className="marca__punts" />
      <span className="marca__etiqueta">{ordre}</span>
    </button>
  );
}