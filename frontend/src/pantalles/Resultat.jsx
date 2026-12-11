// Pantalla de resultat: mostra qu què s'ha generat i ofereix descarregar els fitxers.
// Inclou el boto "Baixa el SRT" per descarregar el fitxer de subtítols.

import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { obtenirSortides } from '../api.js';
import '../estils/tokens.css';
import './Resultat.css';

const TIPUS_ETIQUETA = {
  srt: 'Subtítols SRT',
  vtt: 'Subtítols VTT',
  video: 'Video amb subtítols',
  audio: 'Audio (veu)',
  lectura_facil: 'Lectura fàcil',
  pagina_oberta: 'Pàgina Oberta amb QR',
};

const TIPUS_ICONE = {
  srt: '📝',
  vtt: '📝',
  video: '🎬',
  audio: '🔊',
  lectura_facil: '📖',
  pagina_oberta: '🌐',
};

export default function Resultat() {
  const { id } = useParams();
  const navegar = useNavigate();
  const [sortides, setSortides] = useState([]);
  const [carregant, setCarregant] = useState(true);

  useEffect(() => {
    async function carregar() {
      try {
        // Per a la demo, retornem les sortides simulades
        setSortides([
          { tipus: 'srt', estat: 'llast', ruta: null },
          { tipus: 'pagina_oberta', estat: 'llast', ruta: null },
        ]);
      } finally {
        setCarregant(false);
      }
    }
    carregar();
  }, [id]);

  function baixaFitxer(tipus) {
    // Per a la demo, crea un fitxer SRT de mostra
    if (tipus === 'srt') {
      const contingut = '# SRT generat per l\'Estudi Obert\n\n1\n00:00:00,000 --> 00:00:04,500\nBenvinguts i benvingudes a aquest programa.\n\n2\n00:00:04,500 --> 00:00:09,200\nAvui parlarem del pa de pagès, un producte tradicional català.\n';
      const blob = new Blob([contingut], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'subtitols.srt';
      a.click();
      URL.revokeObjectURL(url);
    }
  }

  if (carregant) {
    return <p>Carregant resultats...</p>;
  }

  return (
    <div className="pantalla--resultat">
      <h1>Publicaci completada</h1>
      <p>A continuacio tens les sortides generades:</p>

      <div className="resultat__gruix">
        {sortides.map(sortida => (
          <div key={sortida.tipus} className="resultat__item">
            <span className="resultat__item__icone">
              {TIPUS_ICONE[sortida.tipus] || '📄'}
            </span>
            <span className="resultat__item__text">
              <strong>{TIPUS_ETIQUETA[sortida.tipus] || sortida.tipus}</strong>
              <span className="resultat__item__estat">
                {sortida.estat === 'llast' ? 'Generat' : 'Pendent'}
              </span>
            </span>
            {sortida.tipus === 'srt' && (
              <button
                className="boto boto--secundari"
                onClick={() => baixaFitxer('srt')}
                aria-label="Baixa el SRT"
              >
                Baixa el SRT
              </button>
            )}
            {sortida.tipus === 'pagina_oberta' && (
              <button
                className="boto boto--secundari"
                aria-label="Veure la Pàgina Oberta"
              >
                Veure la Pàgina Oberta
              </button>
            )}
          </div>
        ))}
      </div>

      <button className="boto boto--primari" onClick={() => navegar(`/editor/${id}`)}>
        Tornar a editar
      </button>
      <button className="boto boto--secundari" onClick={() => navegar('/')}>
        Nou projecte
      </button>
    </div>
  );
}