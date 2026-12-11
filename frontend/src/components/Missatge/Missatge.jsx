/* Secció Missatge de la portada: etiqueta + titular colorit + text + botons d'acció.
   El titular "Parla, signa o escriu." té cada paraula amb el seu color. */

import BotoPrincipal from '../BotoPrincipal/BotoPrincipal'
import './Missatge.css'

function Missatge({ enPremerEndavant, enPremerReprodueix }) {
  return (
    <section className="missatge" aria-labelledby="missatge-titular">
      {/* Etiqueta superior */}
      <div className="missatge__etiqueta" role="doc-subtitle">
        Estudi de creació accessible, en català
      </div>

      {/* Titular amb colors */}
      <h1 className="missatge__titular" id="missatge-titular">
        <span className="missatge__parla">
          Parla,
          <span className="missatge__subratllat" aria-hidden="true" />
        </span>{' '}
        <span className="missatge__signa">
          signa
          <span className="missatge__subratllat" aria-hidden="true" />
        </span>{' '}
        <span className="missatge__escriu">
          o escriu.
          <span className="missatge__subratllat" aria-hidden="true" />
        </span>
        <br />
        <span className="missatge__arriba">Arriba a tothom.</span>
      </h1>

      {/* Text explicatiu */}
      <p className="missatge__subtitular">
        Puja un vídeo, signa en llengua de signes o escriu un text. En surten
        subtítols per a persones sordes, veu en la teva variant i lectura
        fàcil. I cada persona tria com ho vol.
      </p>

      {/* Botons */}
      <div className="missatge__accions">
        <BotoPrincipal
          variant="principal"
          etiqueta="Endavant"
          mida="gran"
          enPremer={enPremerEndavant}
        />
        <BotoPrincipal
          variant="secundari"
          etiqueta="Reprodueix"
          icona="play"
          mida="gran"
          enPremer={enPremerReprodueix}
        />
      </div>

      {/* Text de peu */}
      <p className="missatge__peu">
        Sense comptes · Gratuït · Fet amb els models d'Aina
      </p>
    </section>
  )
}

export default Missatge