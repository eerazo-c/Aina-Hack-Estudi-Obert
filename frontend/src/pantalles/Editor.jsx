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
  const { segments, actualitzarSegment, desat, carregant, error } = useProjecte(id);

  const [indexActiu, setIndexActiu] = useState(0);
  const [historial, setHistorial] = useState([]);
  const textRef = useRef(null);

  const segmentActiu = segments[indexActiu] || null;

  // Guardar estat per a Ctrl+Z
  const guardarEstat = useCallback(() => {
    setHistorial(prev => [...prev.slice(-20), { ...segmentActiu }]);
  }, [segmentActiu]);

  // Actualitzar el text del segment (amb history tracking)
  const gestionaCanviText = useCallback((nouText) => {
    if (segmentActiu) {
      guardarEstat();
      actualitzarSegment(segmentActiu.id, { text: nouText });
    }
  }, [segmentActiu, guardarEstat, actualitzarSegment]);

  // Actualitzar els temps
  const gestionaCanviInici = useCallback((nouInici) => {
    if (segmentActiu) {
      guardarEstat();
      actualitzarSegment(segmentActiu.id, { inici: nouInici });
    }
  }, [segmentActiu, guardarEstat, actualitzarSegment]);

  const gestionaCanviFi = useCallback((nouFi) => {
    if (segmentActiu) {
      guardarEstat();
      actualitzarSegment(segmentActiu.id, { fi: nouFi });
    }
  }, [segmentActiu, guardarEstat, actualitzarSegment]);

  return (
    <div className="pantalla--editor">
      <EditorCap
        navegar={navegar}
        idProjecte={id}
        desat={desat}
        indexActiu={indexActiu}
        segments={segments}
        onPublicar={() => navegar(`/publicar/${id}`)}
        onIndexCanviar={setIndexActiu}
      />
      <div className="editor__timeline">
        {segments.map((seg, idx) => (
          <Marca
            key={seg.id}
            dubte={seg.dubte}
            activa={idx === indexActiu}
            onClic={(ordre) => setIndexActiu(idx)}
            ordre={idx + 1}
          />
        ))}
      </div>
      {segmentActiu ? (
        <div className="editor__content" ref={textRef}>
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
          <label className="etiqueta" htmlFor="editor-text">Text</label>
          <textarea
            id="editor-text"
            className="campo campo--text-area"
            value={segmentActiu.text}
            onChange={e => gestionaCanviText(e.target.value)}
            aria-label="Text del segment"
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
              <strong>Teclat:</strong> N = següent segment, P = anterior, Ctrl+Z = desfer, End = darrer, Home = primer
            </p>
          </div>
        </div>
      ) : (
        <p>No hi ha segments per editar.</p>
      )}
      {!carregant && !error && (
        <KeyboardListener
          segments={segments}
          indexActiu={indexActiu}
          setIndexActiu={setIndexActiu}
          historial={historial}
          setHistorial={setHistorial}
          actualitzarSegment={actualitzarSegment}
          segmentActiu={segmentActiu}
        />
      )}
    </div>
  );
}

// Capçalera de l'editor: títol, indicador de desat, boto publicar.
function EditorCap({ navegar, idProjecte, desat, indexActiu, segments, onPublicar, onIndexCanviar }) {
  return (
    <div className="editor__cap">
      <h1>Editor de segments</h1>
      <div className="editor__cap_dreta">
        <span className={`status--desat ${desat ? 'status--desat-ok' : ''}`}>
          {desat ? 'Desat' : 'Guardant...'}
        </span>
        <button className="boto boto--secundari" onClick={onPublicar}>Publicar</button>
      </div>
    </div>
  );
}

// Listener global de teclat per a Ctrl+Z, N, P, End, Home.
function KeyboardListener({ segments, indexActiu, setIndexActiu, historial, setHistorial, actualitzarSegment, segmentActiu }) {
  const guardarEstat = useCallback(() => {
    setHistorial(prev => [...prev.slice(-20), { ...segmentActiu }]);
  }, [segmentActiu, setHistorial]);

  const desfer = useCallback(() => {
    if (historial.length === 0) return;
    const anterior = historial[historial.length - 1];
    setHistorial(prev => prev.slice(0, -1));
    if (anterior && anterior.id) {
      actualitzarSegment(anterior.id, { text: anterior.text, inici: anterior.inici, fi: anterior.fi });
    }
  }, [historial, actualitzarSegment]);

  useEffect(() => {
    function gestionaTecla(e) {
      // Ctrl+Z / Cmd+Z per desfer
      if ((e.ctrlKey || e.metaKey) && e.key === 'z' && e.target.tagName !== 'TEXTAREA' && e.target.tagName !== 'INPUT') {
        e.preventDefault();
        desfer();
        return;
      }

      // Tecla N per anar al segment següent
      if (e.key === 'n' && !e.ctrlKey && !e.metaKey && e.target.tagName !== 'TEXTAREA' && e.target.tagName !== 'INPUT') {
        e.preventDefault();
        setIndexActiu(prev => Math.min(prev + 1, segments.length - 1));
        return;
      }

      // Tecla P per anar al segment anterior
      if (e.key === 'p' && !e.ctrlKey && !e.metaKey && e.target.tagName !== 'TEXTAREA' && e.target.tagName !== 'INPUT') {
        e.preventDefault();
        setIndexActiu(prev => Math.max(prev - 1, 0));
        return;
      }

      // Tecla End per anar al darrer segment
      if (e.key === 'End' && !e.ctrlKey && !e.metaKey && e.target.tagName !== 'TEXTAREA' && e.target.tagName !== 'INPUT') {
        e.preventDefault();
        setIndexActiu(segments.length - 1);
        return;
      }

      // Tecla Home per anar al primer segment
      if (e.key === 'Home' && !e.ctrlKey && !e.metaKey && e.target.tagName !== 'TEXTAREA' && e.target.tagName !== 'INPUT') {
        e.preventDefault();
        setIndexActiu(0);
        return;
      }
    }

    window.addEventListener('keydown', gestionaTecla);
    return () => window.removeEventListener('keydown', gestionaTecla);
  }, [desfer, historial, segments.length, setIndexActiu, actualitzarSegment, segmentActiu]);

  return null;
}

export { EditorCap, KeyboardListener };
