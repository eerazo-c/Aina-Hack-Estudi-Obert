// Editor de segments: visualitza i edita els segments amb marques de dubte,
// navegació amb tecla N, desfer amb Ctrl+Z, indicador "Desat".

import { useState, useCallback, useRef, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useProjecte } from '../hooks/useProjecte.js';
import Marca from '../components/Marca/Marca.jsx';
import '../estils/tokens.css';
import './Editor.css';

export default function Editor() {
  const { id } = useParams();
  const navegar = useNavigate();
  const { segments, actualitzarSegment, desat, carregant, error, errorDesat } = useProjecte(id);

  const [indexActiu, setIndexActiu] = useState(0);
  const historialRef = useRef([]);
  const segmentActiu = segments[indexActiu] || null;

  // Desa una còpia abans de cada canvi perquè Ctrl+Z també funcioni dins del camp.
  const gestionaCanviText = useCallback((nouText) => {
    if (segmentActiu) {
      historialRef.current = [...historialRef.current.slice(-49), { ...segmentActiu }];
      actualitzarSegment(segmentActiu.id, { text: nouText });
    }
  }, [segmentActiu, actualitzarSegment]);

  const desfer = useCallback(() => {
    const anterior = historialRef.current.pop();
    if (!anterior) return;
    actualitzarSegment(anterior.id, {
      text: anterior.text,
      inici: anterior.inici,
      fi: anterior.fi,
    });
  }, [actualitzarSegment]);

  useEffect(() => {
    function gestionaTecla(esdeveniment) {
      const esCampText = ['TEXTAREA', 'INPUT'].includes(esdeveniment.target.tagName);
      if ((esdeveniment.ctrlKey || esdeveniment.metaKey) && esdeveniment.key.toLowerCase() === 'z') {
        esdeveniment.preventDefault();
        desfer();
        return;
      }
      if (esCampText || esdeveniment.altKey || esdeveniment.ctrlKey || esdeveniment.metaKey) return;
      if (esdeveniment.key.toLowerCase() === 'n') {
        setIndexActiu(index => Math.min(index + 1, segments.length - 1));
      } else if (esdeveniment.key.toLowerCase() === 'p') {
        setIndexActiu(index => Math.max(index - 1, 0));
      } else if (esdeveniment.key === 'Home') {
        setIndexActiu(0);
      } else if (esdeveniment.key === 'End') {
        setIndexActiu(segments.length - 1);
      }
    }
    window.addEventListener('keydown', gestionaTecla);
    return () => window.removeEventListener('keydown', gestionaTecla);
  }, [desfer, segments.length]);

  return (
    <div className="pantalla--editor">
      <EditorCap desat={desat} enPublicar={() => navegar(`/publicar/${id}`)} />
      {errorDesat && <p role="alert">No s’han pogut desar els canvis: {errorDesat}</p>}
      <div className="editor__timeline">
        {segments.map((seg, idx) => (
          <Marca
            key={seg.id}
            dubte={seg.dubte}
            activa={idx === indexActiu}
            onClic={() => setIndexActiu(idx)}
            ordre={idx + 1}
          />
        ))}
      </div>
      <ul className="editor__llegenda" aria-label="Significat dels marcadors">
        <li><span className="editor__punt editor__punt--baix" /> Confiança baixa: revisa el text, especialment noms i termes tècnics.</li>
        <li><span className="editor__punt editor__punt--audio" /> Àudio baix</li>
        <li><span className="editor__punt editor__punt--soroll" /> Soroll</li>
      </ul>
      {segmentActiu ? (
        <div className="editor__content">
          <div className="editor__info">
            <span className="editor__num">Segment {indexActiu + 1}/{segments.length}</span>
            <span className="editor__temps">
              {segmentActiu.inici.toFixed(2)}s - {segmentActiu.fi.toFixed(2)}s
            </span>
            {segmentActiu.dubte && (
              <span className={`editor__dubte editor__dubte--${segmentActiu.dubte}`}>
                {segmentActiu.dubte.replace('_', ' ')}
              </span>
            )}
          </div>
          <label className="etiqueta" htmlFor="editor-text">Text del subtítol</label>
          <textarea
            id="editor-text"
            className="campo campo--text-area"
            value={segmentActiu.text}
            onChange={e => gestionaCanviText(e.target.value)}
            aria-label="Text del subtítol"
            autoFocus
          />
          <div className="editor__controls">
            <button
              className="boto boto--petit"
              onClick={() => setIndexActiu(Math.max(indexActiu - 1, 0))}
              disabled={indexActiu === 0}
              aria-label="Segment anterior"
            >
              Anterior
            </button>
            <button
              className="boto boto--petit"
              onClick={() => setIndexActiu(Math.min(indexActiu + 1, segments.length - 1))}
              disabled={indexActiu === segments.length - 1}
              aria-label="Segment següent"
            >
              Següent
            </button>
          </div>
          <div className="editor__ajuda">
            <p>
              <strong>Teclat:</strong> N = següent, P = anterior, Ctrl+Z = desfer, End = darrer, Home = primer.
            </p>
          </div>
        </div>
      ) : (
        <p>No hi ha segments per editar.</p>
      )}
      {carregant && <p role="status">Carregant segments…</p>}
      {error && <p role="alert">No s’han pogut carregar els segments: {error}</p>}
    </div>
  );
}

// Capçalera: títol + indicador "Desat" + boto publicar.
function EditorCap({ desat, enPublicar }) {
  return (
    <div className="editor__cap">
      <h1>Editor de segments</h1>
      <div className="editor__cap_dreta">
        <span className={`status--desat ${desat ? 'status--desat-ok' : ''}`} role="status" aria-live="polite">
          {desat ? 'Desat' : 'Guardant...'}
        </span>
        <button className="boto boto--secundari" onClick={enPublicar} disabled={!desat}>Publicar</button>
      </div>
    </div>
  );
}
