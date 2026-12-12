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
  const [carregant, setCarregant] = useState(Boolean(idProjecte));
  const [error, setError] = useState(null);
  const [errorDesat, setErrorDesat] = useState(null);

  const debounceTimerRef = useRef(null);
  const segmentsActaulsRef = useRef([]);

  // Carregar segments en muntar
  useEffect(() => {
    if (!idProjecte) {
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
      let totsDesats = true;
      for (const seg of segmentsPendi) {
        try {
          await editarSegment(idProjecte, seg.id, {
            text: seg.text,
            inici: seg.inici,
            fi: seg.fi,
          });
        } catch (err) {
          totsDesats = false;
          setErrorDesat(err.message);
        }
      }

      if (totsDesats) {
        segmentsActaulsRef.current = segmentsActaulsRef.current.map(s => ({ ...s, editat: 0 }));
        setSegments(segmentsActaulsRef.current);
        setErrorDesat(null);
        setDesat(true);
      } else {
        setDesat(false);
      }
    }, 1000);

    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current);
      }
    };
  }, [segments, idProjecte]);

  // Actualitzar un segment i disparar auto-save
  const actualitzarSegment = useCallback((idSegment, camps) => {
    setErrorDesat(null);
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
    errorDesat,
    segmentsActauls: segmentsActaulsRef,
  };
}
