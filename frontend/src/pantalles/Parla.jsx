// Pantalla de "Parla": mostra l'estat del procesament.
// Per a la demo, salta directament a l'editor amb els segments de "Pa de pagès".

import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { pujaFitxer, obtenirEstat } from '../api.js';

export default function Parla() {
  const { id } = useParams();
  const navegar = useNavigate();
  const [estat, setEstat] = useState('processant');
  const [missatge, setMissatge] = useState('Processant...');

  useEffect(() => {
    async function procesar() {
      try {
        // Simular el procesament amb el stub de parla
        await pujaFitxer(id, { estat: 'llest' });

        // Polling d'estat
        const interval = setInterval(async () => {
          const resultat = await obtenirEstat(id);
          setEstat(resultat.estat);
          if (resultat.estat === 'llest') {
            clearInterval(interval);
            navegar(`/editor/${id}`);
          }
        }, 1000);

        return () => clearInterval(interval);
      } catch (err) {
        setEstat('error');
        setMissatge(err.message);
      }
    }

    procesar();
  }, [id, navegar]);

  return (
    <div className="pantalla--parla">
      <h2>Processant el teu missatge...</h2>
      {estat === 'llest' && <p>Processament completat!</p>}
      {estat === 'error' && <p className="error">{missatge}</p>}
    </div>
  );
}