// Hook del projecte, amb dues feines:
//  1. useProjecte()      -> estat del projecte obert, compartit entre pantalles.
//  2. useProjecte(id)    -> carrega els segments d'aquell projecte i els desa sols
//                          (autoguardat amb 1 s de marge) mentre s'editen.

import { useCallback, useEffect, useRef, useState } from 'react'
import { editarSegment, obtenirSegments } from '../api.js'

export function useProjecte(idProjecte) {
  const [projecte, setProjecte] = useState(null)
  const [segments, setSegments] = useState([])
  const [desat, setDesat] = useState(true)
  const [carregant, setCarregant] = useState(Boolean(idProjecte))
  const [error, setError] = useState(null)
  const [errorDesat, setErrorDesat] = useState(null)

  const temporitzadorRef = useRef(null)
  const segmentsRef = useRef([])

  const desaProjecte = useCallback((nouProjecte) => {
    if (!nouProjecte) return
    setProjecte((anterior) => ({ ...anterior, ...nouProjecte }))
  }, [])

  const actualitzaProjecte = useCallback((canvis) => {
    setProjecte((anterior) => (anterior ? { ...anterior, ...canvis } : canvis))
  }, [])

  const buidaProjecte = useCallback(() => setProjecte(null), [])

  useEffect(() => {
    if (!idProjecte) return undefined
    let vigent = true

    async function carrega() {
      setCarregant(true)
      try {
        const carregats = await obtenirSegments(idProjecte)
        if (!vigent) return
        setSegments(carregats)
        segmentsRef.current = carregats
        setDesat(true)
      } catch (err) {
        if (vigent) setError(err.message)
      } finally {
        if (vigent) setCarregant(false)
      }
    }

    carrega()
    return () => {
      vigent = false
    }
  }, [idProjecte])

  // Autoguardat: 1 s despres de l'ultim canvi es desen els segments editats.
  useEffect(() => {
    if (!idProjecte || segmentsRef.current.length === 0) return undefined

    if (temporitzadorRef.current) clearTimeout(temporitzadorRef.current)

    const pendents = segmentsRef.current.filter((segment) => segment.editat)
    if (pendents.length === 0) {
      setDesat(true)
      return undefined
    }

    setDesat(false)
    temporitzadorRef.current = setTimeout(async () => {
      let totsDesats = true
      for (const segment of pendents) {
        try {
          await editarSegment(idProjecte, segment.id, {
            text: segment.text,
            inici: segment.inici,
            fi: segment.fi,
          })
        } catch (err) {
          totsDesats = false
          setErrorDesat(err.message)
        }
      }
      if (totsDesats) {
        segmentsRef.current = segmentsRef.current.map((segment) => ({ ...segment, editat: 0 }))
        setSegments(segmentsRef.current)
        setErrorDesat(null)
        setDesat(true)
      } else {
        setDesat(false)
      }
    }, 1000)

    return () => {
      if (temporitzadorRef.current) clearTimeout(temporitzadorRef.current)
    }
  }, [segments, idProjecte])

  const actualitzarSegment = useCallback((idSegment, camps) => {
    const canvia = (segment) => (segment.id === idSegment ? { ...segment, ...camps, editat: 1 } : segment)
    setErrorDesat(null)
    setSegments((anterior) => anterior.map(canvia))
    segmentsRef.current = segmentsRef.current.map(canvia)
  }, [])

  return {
    projecte,
    desaProjecte,
    actualitzaProjecte,
    buidaProjecte,
    segments,
    actualitzarSegment,
    desat,
    carregant,
    error,
    errorDesat,
  }
}

export default useProjecte
