// Pantalla d'inici: crear un nou projecte o seleccionar-ne un de existent.
// Després d'escollir mode, es procesa (stub) i es va a l'editor.

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { crearProjecte } from '../api.js';
import '../estils/tokens.css';

export default function Landing() {
  const navegar = useNavigate();
  const [mode, setMode] = useState('parla');
  const [titol, setTitol] = useState('');
  const [creant, setCreant] = useState(false);

  async function gestionaCrear() {
    if (!titol.trim()) return;
    setCreant(true);
    try {
      const projecte = await crearProjecte(mode, titol);
      navegar(`/parla/${projecte.id}`);
    } catch (err) {
      alert(err.message);
    } finally {
      setCreant(false);
    }
  }

  return (
    <div className="pantalla--landing">
      <h1 style={{ fontSize: 'var(--tipus-titol-1)', color: 'var(--color-text)' }}>
        Benvingut/da a l'Estudi Obert
      </h1>
      <p style={{ fontSize: 'var(--tipus-cos-l)', color: 'var(--color-text-secundari)', marginBottom: 'var(--espai-8)' }}>
        Crea un projecte per començar.
      </p>

      <div className="formulari--mode">
        <label className="etiqueta">Mode de creació</label>
        <div className="modes__gruix">
          <label className="mode__opcio">
            <input
              type="radio"
              name="mode"
              value="parla"
              checked={mode === 'parla'}
              onChange={() => setMode('parla')}
            />
            <span className="mode__etiqueta--parla">Parla</span>
          </label>
          <label className="mode__opcio">
            <input
              type="radio"
              name="mode"
              value="signa"
              checked={mode === 'signa'}
              onChange={() => setMode('signa')}
            />
            <span className="mode__etiqueta--signa">Signa</span>
          </label>
          <label className="mode__opcio">
            <input
              type="radio"
              name="mode"
              value="escriu"
              checked={mode === 'escriu'}
              onChange={() => setMode('escriu')}
            />
            <span className="mode__etiqueta--escriu">Escriu</span>
          </label>
        </div>

        <label className="etiqueta" htmlFor="titol-input">Títol del projecte</label>
        <input
          id="titol-input"
          className="campo"
          placeholder="P. ex.: Pa de pagès"
          value={titol}
          onChange={e => setTitol(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter') gestionaCrear(); }}
          disabled={creant}
        />

        <button className="boto boto--primari" onClick={gestionaCrear} disabled={creant || !titol.trim()}>
          {creant ? 'Creant...' : 'Començar'}
        </button>
      </div>
    </div>
  );
}