// Aplicaci principal amb routes: Landing, Parla, Editor, Publicar, Resultat.

import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Landing from './pantalles/Landing';
import Parla from './pantalles/Parla';
import Editor from './pantalles/Editor';
import Publicar from './pantalles/Publicar';
import Resultat from './pantalles/Resultat';
import './estils/tokens.css';
import './index.css';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/parla/:id" element={<Parla />} />
        <Route path="/editor/:id" element={<Editor />} />
        <Route path="/publicar/:id" element={<Publicar />} />
        <Route path="/resultat/:id" element={<Resultat />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
