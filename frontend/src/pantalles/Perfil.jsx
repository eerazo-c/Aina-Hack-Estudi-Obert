/* Pantalla de Perfil (04.2.5) i Ajustos de lectura (04.2.6).
   Pestanyes: El meu perfil · Els meus projectes · Ajustos de lectura.
   Preferències de creació, privadesa i controls d'accessibilitat. */

import { useState } from 'react'
import { Button } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import SelectorGrup from '../components/SelectorGrup/SelectorGrup'
import ProjecteCard from '../components/ProjecteCard/ProjecteCard'
import './Perfil.css'

const VARIANTS = [
  { id: 'central', nom: 'Central' },
  { id: 'valencia', nom: 'Valencià' },
  { id: 'balear', nom: 'Balear' },
  { id: 'nord-occidental', nom: 'Nord-occidental' },
]
const VEUS = [
  { id: 'veu-1', nom: 'Veu 1' },
  { id: 'veu-2', nom: 'Veu 2' },
]
const SO = [
  { id: 'amb-so', nom: 'Amb so' },
  { id: 'sense-so', nom: 'Sense so' },
]
const ENTRADA = [
  { id: 'parla', nom: 'Parla' },
  { id: 'signa', nom: 'Signa' },
  { id: 'escriu', nom: 'Escriu' },
]
const MIDA = [
  { id: 'normal', nom: 'Normal' },
  { id: 'gran', nom: 'Gran' },
  { id: 'molt-gran', nom: 'Molt gran' },
]
const CONTRAST = [
  { id: 'normal', nom: 'Normal' },
  { id: 'alt', nom: 'Alt' },
  { id: 'fosc', nom: 'Mode fosc' },
]
const COLOR = [
  { id: 'per-defecte', nom: 'Per defecte' },
  { id: 'protanopia', nom: 'Protanopia' },
  { id: 'deuteranopia', nom: 'Deuteranopia' },
  { id: 'tritanopia', nom: 'Tritanopia' },
  { id: 'grisos', nom: 'Escala de grisos' },
]
const MOVIMENT = [
  { id: 'animacio', nom: 'Amb animació' },
  { id: 'reduit', nom: 'Reduït' },
]
const LLETRA = [
  { id: 'atkinson', nom: 'Atkinson (per defecte)' },
  { id: 'espaiada', nom: 'Més espaiada' },
]
const PROJECTES = [
  { id: 1, titol: 'Pa de pagès amb la Carla', mode: 'parla', estat: 'correcte', data: '12/12/2026' },
  { id: 3, titol: 'Entrevista al mercat de Sant Antoni', mode: 'escriu', estat: 'correcte', data: '10/12/2026' },
  { id: 2, titol: 'Com arribar al mercat', mode: 'signa', estat: 'revisar', data: '11/12/2026' },
]

/**
 * Pantalla de perfil i ajustos.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 * @param {Function} [props.enSeleccionarProjecte] — Obrir un projecte
 */
function Perfil({ onCanviaPantalla, enSeleccionarProjecte }) {
  const [pestanya, setPestanya] = useState('perfil')
  const [variant, setVariant] = useState('central')
  const [veu, setVeu] = useState('veu-1')
  const [so, setSo] = useState('amb-so')
  const [entrada, setEntrada] = useState('parla')
  const [mida, setMida] = useState('normal')
  const [contrast, setContrast] = useState('normal')
  const [color, setColor] = useState('per-defecte')
  const [moviment, setMoviment] = useState('animacio')
  const [lletra, setLletra] = useState('atkinson')

  const pestanyes = [
    { id: 'perfil', nom: 'El meu perfil' },
    { id: 'projectes', nom: 'Els meus projectes' },
    { id: 'ajustos', nom: 'Ajustos de lectura' },
  ]

  return (
    <div className="perfil" data-tema="clar">
      <BarraSuperior enCanviarPantalla={onCanviaPantalla} />

      <main className="perfil__main">
        {/* Capçalera */}
        <header className="perfil__cap">
          <span className="perfil__foto" aria-hidden="true" />
          <div className="perfil__nom">
            <h1 className="perfil__nom-text">Juliana</h1>
            <p className="perfil__subtitol">Creadora de contingut · Parla i Escriu</p>
          </div>
        </header>

        {/* Pestanyes */}
        <div className="perfil__pestanyes" role="tablist" aria-label="Seccions del perfil">
          {pestanyes.map((p) => (
            <Button
              key={p.id}
              className={`perfil__pestanya ${pestanya === p.id ? 'perfil__pestanya--activa' : ''}`}
              onPress={() => setPestanya(p.id)}
              aria-selected={pestanya === p.id}
            >
              {p.nom}
            </Button>
          ))}
        </div>

        {/* Contingut */}
        {pestanya === 'perfil' && (
          <div className="perfil__contingut">
            <section className="perfil__bloc">
              <h2 className="perfil__bloc-titol">La meva veu i la meva variant</h2>
              <p className="perfil__bloc-desc">
                S'aplica per defecte a tots els projectes nous. Ho pots canviar a
                cada projecte.
              </p>
              <SelectorGrup etiqueta="Variant" opcions={VARIANTS} valor={variant} enCanviar={setVariant} />
              <SelectorGrup etiqueta="Veu" opcions={VEUS} valor={veu} enCanviar={setVeu} nota="Escolta abans de triar" />
            </section>

            <section className="perfil__bloc">
              <h2 className="perfil__bloc-titol">Com treballo</h2>
              <p className="perfil__bloc-desc">
                Ho vas triar en entrar. Canvia l'editor i els avisos.
              </p>
              <SelectorGrup etiqueta="So" opcions={SO} valor={so} enCanviar={setSo} />
              <SelectorGrup etiqueta="Entrada habitual" opcions={ENTRADA} valor={entrada} enCanviar={setEntrada} />
              <p className="perfil__nota">
                Sense so: tot el que sona també es veu. Si no pots o no vols parlar,
                Escriu posa la veu per tu.
              </p>
            </section>

            <section className="perfil__bloc perfil__bloc--privacitat">
              <p className="perfil__nota">
                El teu perfil es desa només en aquest navegador. Sense compte ni
                contrasenya. Per portar-lo a un altre ordinador, descarrega'l o fes
                servir l'enllaç d'edició.
              </p>
              <Button className="perfil__descarrega">Descarrega el perfil</Button>
            </section>
          </div>
        )}

        {pestanya === 'projectes' && (
          <div className="perfil__contingut">
            <section className="perfil__bloc">
              <div className="perfil__projectes">
                {PROJECTES.map((p) => (
                  <ProjecteCard
                    key={p.id}
                    projecte={p}
                    enSeleccionar={enSeleccionarProjecte}
                  />
                ))}
              </div>
            </section>
          </div>
        )}

        {pestanya === 'ajustos' && (
          <div className="perfil__contingut">
            <section className="perfil__bloc">
              <SelectorGrup etiqueta="Mida del text" opcions={MIDA} valor={mida} enCanviar={setMida} />
              <SelectorGrup etiqueta="Contrast" opcions={CONTRAST} valor={contrast} enCanviar={setContrast} />
              <SelectorGrup
                etiqueta="Color"
                opcions={COLOR}
                valor={color}
                enCanviar={setColor}
                nota="La interfície no depèn només del color, però pots reforçar les diferències."
              />
              <SelectorGrup
                etiqueta="Moviment"
                opcions={MOVIMENT}
                valor={moviment}
                enCanviar={setMoviment}
                nota="Reduït: el símbol no gira i les transicions són fosos."
              />
              <SelectorGrup etiqueta="Lletra" opcions={LLETRA} valor={lletra} enCanviar={setLletra} />
            </section>

            <section className="perfil__bloc perfil__preview">
              <p className="perfil__preview-etiqueta">Vista prèvia</p>
              <p className="perfil__preview-subtitol">Avui us ensenyo com fem el pa de pagès.</p>
              <div className="perfil__preview-files">
                <span className="perfil__preview-fitxer">Subtítols</span>
                <span className="perfil__preview-fitxer">Veu</span>
                <span className="perfil__preview-fitxer">Lectura fàcil</span>
              </div>
              <p className="perfil__nota">
                Els canvis s'apliquen a l'instant i es desen al teu perfil.
              </p>
            </section>
          </div>
        )}
      </main>
    </div>
  )
}

export default Perfil