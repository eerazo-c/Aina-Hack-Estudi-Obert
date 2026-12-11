/* Secció Missatge (columna esquerra de la Landing · 40:18 del Figma).
   Etiqueta superior + titular amb peces de color + text + targeta "Sense parlar"
   + botons + peu. */

import BotoPrincipal from '../BotoPrincipal/BotoPrincipal'
import './Missatge.css'

function Missatge({ enPremerComenca, enPremerMira }) {
  return (
    <section className="missatge" aria-labelledby="missatge-titular">
      {/* Etiqueta superior */}
      <p className="missatge__etiqueta">
        Estudi de creació accessible, en català
      </p>

      {/* Titular: cada línia amb la seva peça de color */}
      <h1 className="missatge__titular" id="missatge-titular">
        <span className="missatge__linia">
          <span className="missatge__peca missatge__peca--parla" aria-hidden="true" />
          <span className="missatge__paraula missatge__paraula--parla">Parla,</span>
        </span>
        <span className="missatge__linia">
          <span className="missatge__peca missatge__peca--signa" aria-hidden="true" />
          <span className="missatge__paraula missatge__paraula--signa">signa</span>
        </span>
        <span className="missatge__linia">
          <span className="missatge__peca missatge__peca--escriu" aria-hidden="true" />
          <span className="missatge__paraula missatge__paraula--escriu">o escriu.</span>
        </span>
        <span className="missatge__linia missatge__linia--arriba">
          <span className="missatge__arriba">Arriba a tothom.</span>
        </span>
      </h1>

      {/* Text explicatiu */}
      <p className="missatge__subtitular">
        Puja un vídeo, signa en llengua de signes o escriu un text. En surten
        subtítols per a persones sordes, veu en la teva variant i lectura
        fàcil. I cada persona tria com ho vol.
      </p>

      {/* Targeta "Sense parlar" */}
      <div className="missatge__sense-parlar">
        <span className="missatge__sense-parlar__peca" aria-hidden="true" />
        <div className="missatge__sense-parlar__text">
          <p className="missatge__sense-parlar__titol">No pots o no vols parlar?</p>
          <p className="missatge__sense-parlar__desc">
            Escriu i nosaltres hi posem la veu, o signa i tria la veu que et
            representa.
          </p>
        </div>
      </div>

      {/* Botons */}
      <div className="missatge__accions">
        <BotoPrincipal
          variant="principal"
          etiqueta="Comença ara"
          mida="gran"
          enPremer={enPremerComenca}
        />
        <BotoPrincipal
          variant="secundari"
          etiqueta="Mira com funciona · 1 min"
          icona="play"
          mida="gran"
          enPremer={enPremerMira}
        />
      </div>

      {/* Peu */}
      <p className="missatge__peu">
        Sense comptes <span aria-hidden="true">·</span> Gratuït{' '}
        <span aria-hidden="true">·</span> Fet amb els models d'Aina
      </p>
    </section>
  )
}

export default Missatge