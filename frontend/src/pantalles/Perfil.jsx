/* Pantalla de Perfil (04.2.5) i Ajustos de lectura (04.2.6).
   Pestanyes: El meu perfil · Els meus projectes · Ajustos de lectura.
   Preferències de creació, privadesa i controls d'accessibilitat. */

import { useEffect, useState } from 'react'
import { Button, Tab, TabList, TabPanel, Tabs } from 'react-aria-components'
import BarraSuperior from '../components/BarraSuperior/BarraSuperior'
import ProjecteFila from '../components/ProjecteFila/ProjecteFila'
import SelectorGrup from '../components/SelectorGrup/SelectorGrup'
import SelectorVeu from '../components/SelectorVeu/SelectorVeu'
import { llistarProjectes, obtenirVeus } from '../api'
import { usePreferencies } from '../hooks/usePreferencies'
import './Perfil.css'

const SO = [
  { id: 'amb-so', nom: 'Amb so' },
  { id: 'sense-so', nom: 'Sense so', color: 'signa' },
]
const ENTRADA = [
  { id: 'parla', nom: 'Parla', color: 'parla' },
  { id: 'signa', nom: 'Signa', color: 'signa' },
  { id: 'escriu', nom: 'Escriu', color: 'escriu' },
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
/**
 * Pantalla de perfil i ajustos.
 * @param {Object} props
 * @param {Function} [props.onCanviaPantalla] — Navegació
 * @param {Function} [props.enSeleccionarProjecte] — Obrir un projecte
 * @param {string} [props.pestanyaInicial] — Pestanya oberta en entrar
 */
function Perfil({ onCanviaPantalla, enSeleccionarProjecte, pestanyaInicial = 'perfil' }) {
  const [pestanya, setPestanya] = useState(pestanyaInicial)
  const { preferencies, canviaPreferencia } = usePreferencies()
  const [veus, setVeus] = useState([])
  const [projectes, setProjectes] = useState([])
  const [errorProjectes, setErrorProjectes] = useState(null)

  useEffect(() => {
    let vigent = true
    obtenirVeus()
      .then((llista) => {
        if (vigent) setVeus(Array.isArray(llista) ? llista : [])
      })
      .catch(() => {})
    return () => {
      vigent = false
    }
  }, [])

  useEffect(() => {
    let vigent = true
    llistarProjectes()
      .then((llista) => {
        if (vigent) setProjectes(Array.isArray(llista) ? llista : [])
      })
      .catch((err) => {
        if (vigent) setErrorProjectes(err.message)
      })
    return () => {
      vigent = false
    }
  }, [])

  // Només s'ofereixen les veus de la variant triada; si la desada no hi és,
  // se selecciona la primera sense canviar la preferència.
  const opcionsVeu = veus
    .filter((v) => !v.variant || v.variant === preferencies.variant)
    .map((v) => ({ id: v.id, nom: v.nom }))
  const veuTriada = opcionsVeu.some((v) => v.id === preferencies.veu)
    ? preferencies.veu
    : (opcionsVeu[0]?.id ?? preferencies.veu)

  // En canviar de variant es tria la primera veu d'aquella variant, si n'hi ha.
  const canviaVariant = (novaVariant) => {
    canviaPreferencia('variant')(novaVariant)
    const primera = veus.find((v) => v.variant === novaVariant)
    if (primera) canviaPreferencia('veu')(primera.id)
  }

  const gestionaDescarrega = () => {
    const blob = new Blob([JSON.stringify(preferencies, null, 2)], {
      type: 'application/json',
    })
    const url = URL.createObjectURL(blob)
    const enllac = document.createElement('a')
    enllac.href = url
    enllac.download = 'perfil-estudi-obert.json'
    enllac.click()
    URL.revokeObjectURL(url)
  }

  const pestanyes = [
    { id: 'perfil', nom: 'El meu perfil' },
    { id: 'projectes', nom: 'Els meus projectes' },
    { id: 'ajustos', nom: 'Ajustos de lectura' },
  ]

  return (
    <div className="perfil" data-tema="clar">
      <BarraSuperior
        enCanviarPantalla={onCanviaPantalla}
        enAjustos={() => setPestanya('ajustos')}
      />

      <main className="perfil__main">
        {/* Capçalera */}
        <header className="perfil__cap">
          <img className="perfil__foto" src="/avatar.svg" alt="" width="120" height="120" />
          <div className="perfil__nom">
            <h1 className="perfil__nom-text">
              {pestanya === 'ajustos' ? 'Ajustos de lectura' : 'Juliana'}
            </h1>
            {pestanya !== 'ajustos' && (
              <p className="perfil__subtitol">Creadora de contingut · Parla i Escriu</p>
            )}
          </div>
        </header>

        <Tabs
          className="perfil__pestanyes"
          selectedKey={pestanya}
          onSelectionChange={setPestanya}
        >
          <TabList aria-label="Seccions del perfil" className="perfil__pestanyes-llista">
            {pestanyes.map((p) => (
              <Tab key={p.id} id={p.id} className="perfil__pestanya">
                {p.nom}
              </Tab>
            ))}
          </TabList>

          <TabPanel id="perfil" className="perfil__contingut perfil__contingut--perfil">
            <section className="perfil__bloc">
              <h2 className="perfil__bloc-titol">La meva veu i la meva variant</h2>
              <p className="perfil__bloc-desc">
                S'aplica per defecte a tots els projectes nous. Ho pots canviar a
                cada projecte.
              </p>
              <SelectorVeu
                variant={preferencies.variant}
                veu={veuTriada}
                veus={veus}
                enCanviarVariant={canviaVariant}
                enCanviarVeu={canviaPreferencia('veu')}
                mostraNota={false}
              />
            </section>

            <section className="perfil__bloc">
              <h2 className="perfil__bloc-titol">Com treballo</h2>
              <p className="perfil__bloc-desc">
                Ho vas triar en entrar. Canvia l'editor i els avisos.
              </p>
              <SelectorGrup
                etiqueta="So"
                opcions={SO}
                valor={preferencies.so}
                enCanviar={canviaPreferencia('so')}
              />
              <SelectorGrup
                etiqueta="Entrada habitual"
                opcions={ENTRADA}
                valor={preferencies.entrada}
                enCanviar={canviaPreferencia('entrada')}
              />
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
              <Button className="perfil__descarrega" onPress={gestionaDescarrega}>
                Descarrega el perfil
              </Button>
            </section>
          </TabPanel>

          <TabPanel id="projectes" className="perfil__contingut">
            <section className="perfil__bloc">
              {errorProjectes ? (
                <p className="perfil__nota" role="alert">
                  No hem pogut carregar els projectes. {errorProjectes}
                </p>
              ) : projectes.length === 0 ? (
                <>
                  <p className="perfil__nota">Encara no tens cap projecte.</p>
                  <Button
                    className="perfil__descarrega"
                    onPress={() => onCanviaPantalla?.('inici')}
                  >
                    Comença el primer
                  </Button>
                </>
              ) : (
                <div className="perfil__projectes">
                  {projectes.map((projecte) => (
                    <ProjecteFila
                      key={projecte.id}
                      projecte={projecte}
                      enSeleccionar={enSeleccionarProjecte}
                    />
                  ))}
                </div>
              )}
            </section>
          </TabPanel>

          <TabPanel id="ajustos" className="perfil__contingut perfil__contingut--ajustos">
            <section className="perfil__bloc">
              <SelectorGrup
                etiqueta="Mida del text"
                opcions={MIDA}
                valor={preferencies.mida}
                enCanviar={canviaPreferencia('mida')}
              />
              <SelectorGrup
                etiqueta="Contrast"
                opcions={CONTRAST}
                valor={preferencies.contrast}
                enCanviar={canviaPreferencia('contrast')}
              />
              <SelectorGrup
                etiqueta="Color"
                opcions={COLOR}
                valor={preferencies.color}
                enCanviar={canviaPreferencia('color')}
                nota="La interfície no depèn només del color, però pots reforçar les diferències."
              />
              <SelectorGrup
                etiqueta="Moviment"
                opcions={MOVIMENT}
                valor={preferencies.moviment}
                enCanviar={canviaPreferencia('moviment')}
                nota="Reduït: el símbol no gira i les transicions són fosos."
              />
              <SelectorGrup
                etiqueta="Lletra"
                opcions={LLETRA}
                valor={preferencies.lletra}
                enCanviar={canviaPreferencia('lletra')}
              />
            </section>

            <section
              className="perfil__bloc perfil__preview"
              data-mida={preferencies.mida}
              data-contrast={preferencies.contrast}
              data-color={preferencies.color}
              data-lletra={preferencies.lletra}
              data-tema={preferencies.contrast === 'fosc' ? 'fosc' : undefined}
            >
              <p className="perfil__preview-etiqueta">Vista prèvia</p>
              <p className="perfil__preview-subtitol">
                Avui us ensenyo com fem el pa de pagès.
              </p>
              <div className="perfil__preview-mostra" aria-hidden="true">
                <div className="perfil__preview-fila">
                  <span>Subtítols</span>
                  <span className="perfil__preview-barra perfil__preview-barra--subtitols" />
                </div>
                <div className="perfil__preview-fila">
                  <span>Veu · ratlles</span>
                  <span className="perfil__preview-barra perfil__preview-barra--veu" />
                </div>
                <div className="perfil__preview-fila">
                  <span>Lectura fàcil · punts</span>
                  <span className="perfil__preview-barra perfil__preview-barra--facil" />
                </div>
              </div>
              <p className="perfil__nota">
                Els canvis s'apliquen a l'instant i es desen al teu perfil.
              </p>
            </section>
          </TabPanel>
        </Tabs>
      </main>
    </div>
  )
}

export default Perfil