/* Projecte obert, compartit entre pantalles (crear → editar → publicar).
   Les pantalles el desen quan l'API respon i el tornen a llegir a la pantalla
   següent; així no es perd l'id del projecte pel camí. */

import { useCallback, useState } from 'react'

export function useProjecte() {
  const [projecte, setProjecte] = useState(null)

  /* Desa el projecte que torna l'API i conserva el que ja sabíem (títol, mode...). */
  const desaProjecte = useCallback((nouProjecte) => {
    if (!nouProjecte) return
    setProjecte((anterior) => ({ ...anterior, ...nouProjecte }))
  }, [])

  /* Força la recàrrega de les dades del projecte (per exemple, després de publicar). */
  const actualitzaProjecte = useCallback((canvis) => {
    setProjecte((anterior) => (anterior ? { ...anterior, ...canvis } : canvis))
  }, [])

  const buidaProjecte = useCallback(() => setProjecte(null), [])

  return { projecte, desaProjecte, actualitzaProjecte, buidaProjecte }
}

export default useProjecte
