/* App principal: carrega la Pantalla Portada (Landing).
   Aquí es pot afegir navegació amb react-router quan calgui. */

import Portada from './pantalles/Portada'
import './App.css'

function App() {
  const gestionaEndavant = () => {
    // Més endavant: navegar a /projectes
    console.log('Endavant → anar a projectes')
  }

  const gestionaReprodueix = () => {
    // Més endavant: obrir un vídeo demo
    console.log('Reprodueix → obrir vídeo demo')
  }

  return (
    <Portada
      enPremerEndavant={gestionaEndavant}
      enPremerReprodueix={gestionaReprodueix}
    />
  )
}

export default App
