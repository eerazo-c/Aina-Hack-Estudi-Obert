// Hook per gestionar un projecte: carregar segments, auto-save amb debounce.
// Utilitzat per Editor, Publicar i Resultat.

import { useState, useEffect, useRef, useCallback } from 'react';
import { obtenirSegments, editarSegment } from '../api.js';

/**
 * utilitzar amb: const { projecte, segments, actualitzarSegment, desat } = useProjecte(idProjecte);
 */
export function useProjecte(idProjecte) {
  const [projecte, setProjecte] = useState(null);
  const [segments, setSegments] = useState([]);
  const [desat, setDesat] = useState(true);
  const [carregant, setCarregant] = useState(true);
  const [error, setError] = useState(null);

  const debounceTimerRef = useRef(null);
  const segmentsActaulsRef = useRef([]);

  // Carregar segments en muntar
  useEffect(() => {
    if (!idProjecte) {
      setCarregant(false);
      return;
    }

    async function carregar() {
      setCarregant(true);
      try {
        const result = await obtenirSegments(idProjecte);
        setSegments(result);
        segmentsActaulsRef.current = result;
        setProjecte({ id: idProjecte });
      } catch (err) {
        setError(err.message);
      } finally {
        setCarregant(false);
      }
    }

    carregar();
  }, [idProjecte]);

  // Auto-save amb debounce (1s després de l'últim canvi)
  useEffect(() => {
    if (segmentsActaulsRef.current.length === 0) return;

    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current);
    }

    setDesat(false);

    debounceTimerRef.current = setTimeout(async () => {
      const segmentsPendi = segmentsActaulsRef.current.filter(s => s.editat);
      if (segmentsPendi.length === 0) {
        setDesat(true);
        return;
      }

      // Guardar els segments pendents
      for (const seg of segmentsPendi) {
        try {
          await editarSegment(idProjecte, seg.id, {
            text: seg.text,
            inici: seg.inici,
            fi: seg.fi,
          });
        } catch {
          // Error en guardar - no cal mostrar-lo, el següent intent ho intentará de nou
        }
      }

      // Marcar tots com desats
      segmentsActaulsRef.current = segmentsActaulsRef.current.map(s => ({ ...s, editat: 0 }));
      setSegments(segmentsActaulsRef.current);
      setDesat(true);
    }, 1000);

    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current);
      }
    };
  }, [segments, idProjecte]);

  // Actualitzar un segment i disparar auto-save
  const actualitzarSegment = useCallback((idSegment, camps) => {
    setSegments(prev => prev.map(seg => {
      if (seg.id === idSegment) {
        return { ...seg, ...camps, editat: 1 };
      }
      return seg;
    }));
    segmentsActaulsRef.current = segmentsActaulsRef.current.map(seg => {
      if (seg.id === idSegment) {
        return { ...seg, ...camps, editat: 1 };
      }
      return seg;
    });
  }, []);

  return {
    projecte,
    segments,
    actualitzarSegment,
    desat,
    carregant,
    error,
    segmentsActauls: segmentsActaulsRef,
  };
}