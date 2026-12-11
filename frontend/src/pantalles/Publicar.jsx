// Pantalla de publicaci: l'usuari tria quines sortides generar.
// En enviar, crida POST /api/projectes/{id}/publica i redirigeix a Resultat.

import { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { publicarProjecte } from '../api.js';
import '../estils/tokens.css';
import './Publicar.css';

const SORTIDES_OPTIONS = [
  { valor: 'srt', etiqueta: 'Subtítols SRT', descripcio: 'Fitxer de subtítols .srt' },
  { valor: 'vtt', etiqueta: 'Subtítols VTT', descripcio: 'Fitxer WebVTT' },
  { valor: 'video', etiqueta: 'Video amb subtítols', descripcio: 'Video amb subtítols gravats' },
  { valor: 'audio', etiqueta: 'Audio (veu)', descripcio: 'Veu generada per Matxa' },
  { valor: 'lectura_facil', etiqueta: 'Lectura fàcil', descripcio: 'Text fàcil + audio' },
];

export default function Publicar() {
  const { id } = useParams();
  const navegar = useNavigate();
  const [sortides, setSortides] = useState(['srt']);
  const [variant, setVariant] = useState('central');
  const [veu, setVeu] = useState('');
  const [publicant, setPublicant] = useState(false);
  const [error, setError] = useState(null);

  function alternarSortida(valor) {
    setSortides(prev =>
      prev.includes(valor) ? prev.filter(s => s !== valor) : [...prev, valor]
    );
  }

  async function gestionaPublicar() {
    if (sortides.length === 0) {
      setError('Selecciona almenys una sortida.');
      return;
    }
    setPublicant(true);
    setError(null);
    try {
      await publicarProjecte(id, sortides, variant, veu);
      navegar(`/resultat/${id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setPublicant(false);
    }
  }

  return (
    <div className="pantalla--publicar">
      <h1>Publica el projecte</h1>
      <p>Selecciona les sortides que vols generar:</p>

      {error && <p className="error">{error}</p>}

      <div className="publicar__gruix">
        {SORTIDES_OPTIONS.map(opcio => (
          <label key={opcio.valor} className="publicar__opcio">
            <input
              type="checkbox"
              checked={sortides.includes(opcio.valor)}
              onChange={() => alternarSortida(opcio.valor)}
            />
            <span className="publicar__opcio__cap">
              <span className="publicar__opcio__etiqueta">{opcio.etiqueta}</span>
              <span className="publicar__opcio__desc">{opcio.descripcio}</span>
            </span>
          </label>
        ))}
      </div>

      <div className="publicar__veus">
        <label className="etiqueta" htmlFor="variant-select">Variant</label>
        <select id="variant-select" className="campo" value={variant} onChange={e => setVariant(e.target.value)}>
          <option value="central">Central</option>
          <option value="balear">Balear</option>
          <option value="nord-occidental">Nord-occidental</option>
          <option value="valencia">Valencia</option>
        </select>

        <label className="etiqueta" htmlFor="veu-input">Veu (opcional)</label>
        <input
          id="veu-input"
          className="campo"
          placeholder="Nom de la veu"
          value={veu}
          onChange={e => setVeu(e.target.value)}
        />
      </div>

      <button
        className="boto boto--primari boto--grossa"
        onClick={gestionaPublicar}
        disabled={publicant || sortides.length === 0}
      >
        {publicant ? 'Publicant...' : 'Publicar'}
      </button>

      <button className="boto boto--secundari" onClick={() => navegar(`/editor/${id}`)}>
        Tornar a l'editor
      </button>
    </div>
  );
}