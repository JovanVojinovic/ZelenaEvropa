// Animirana mapa Evrope na početnoj (D5): SVG bez Leaflet-a i bez interakcije, obojena po CO₂ po stanovniku.
// Ne čeka backend: siva mapa se crta čim stigne GeoJSON (statički fajl), bojenje krene kad stignu podaci,
// a ako ne stignu, mapa ostaje siva bez poruke o grešci. Animacija je samo CSS (App.css, .mapa-pocetne),
// uz prefers-reduced-motion mapa je odmah obojena.
import { useEffect, useState } from 'react'
import { preuzmi } from '../api'
import { bojenjePokazatelja } from '../bojenjeMape'
import { formatirajBroj } from '../formati'
import { POSLJEDNJA, pripremiMapu } from '../mapaPocetne'

const POKAZATELJ = 'co2_po_stanovniku'
const RAZMAK_MS = 55 // razmak između država
const POCETAK_MS = 150

export default function MapaPocetne() {
  const [mapa, setMapa] = useState(null)
  const [podaci, setPodaci] = useState(null)

  useEffect(() => {
    let aktivno = true
    fetch('/granice_evrope.geojson')
      .then((o) => o.json())
      .then((g) => aktivno && setMapa(pripremiMapu(g)))
      .catch(() => {}) // bez granica ostaje prazan okvir (bez poruke)
    preuzmi(`/api/mapa/${POKAZATELJ}`)
      .then((p) => aktivno && setPodaci(p))
      .catch(() => {}) // backend spava ili ne radi: mapa ostaje siva, bez greške na ekranu
    return () => { aktivno = false }
  }, [])

  const boje = podaci ? bojenjePokazatelja(podaci).drzave : null
  const godina = podaci?.prosjek_eu?.godina ?? podaci?.vrijednosti?.[0]?.godina
  const mne = mapa?.drzave.find((d) => d.iso3 === POSLJEDNJA)
  const bojaMne = boje?.[POSLJEDNJA]?.boja
  // Crna Gora: posljednja; odsjaj kreće kad se ona oboji, sjaj ostaje posle odsjaja
  const kasnjenjeMne = mapa ? POCETAK_MS + (mapa.drzave.length - 1) * RAZMAK_MS + 120 : 0

  return (
    <figure className="mapa-pocetne-okvir">
      <svg
        className={`mapa-pocetne ${boje ? 'boji' : ''}`}
        viewBox={mapa ? `0 0 ${mapa.sirina} ${mapa.visina}` : '0 0 600 558'}
        role="img"
        aria-label={boje
          ? `Mapa 40 evropskih država obojena po CO₂ po stanovniku u odnosu na prosjek EU${godina ? ` (${godina}.)` : ''}`
          : 'Mapa 40 evropskih država'}
        style={{ '--kasnjenje-mne': `${kasnjenjeMne}ms` }}
      >
        {mne && (
          <defs>
            <clipPath id="oblik-mne"><path d={mne.d} /></clipPath>
            <linearGradient id="odsjaj-mne" x1="0" x2="1" y1="0" y2="0">
              <stop offset="0" stopColor="#fff" stopOpacity="0" />
              <stop offset="0.5" stopColor="#fff" stopOpacity="0.75" />
              <stop offset="1" stopColor="#fff" stopOpacity="0" />
            </linearGradient>
          </defs>
        )}
        {mapa?.drzave.map((d, i) => {
          const boja = boje?.[d.iso3]?.boja
          return (
            <path
              key={d.iso3}
              d={d.d}
              className={`${boja ? 'obojena' : ''} ${d.iso3 === POSLJEDNJA ? 'posljednja' : ''}`}
              style={{
                '--boja': boja ? `var(${boja})` : undefined,
                '--kasnjenje': `${d.iso3 === POSLJEDNJA ? kasnjenjeMne : POCETAK_MS + i * RAZMAK_MS}ms`,
              }}
            />
          )
        })}
        {mne && bojaMne && (
          <>
            {/* Blag sjaj u boji Crne Gore (ostaje), ispod njenog oblika */}
            <path className="sjaj-mne" d={mne.d} style={{ '--boja': `var(${bojaMne})` }} />
            <path className="obojena posljednja preko-sjaja" d={mne.d} style={{ '--boja': `var(${bojaMne})`, '--kasnjenje': `${kasnjenjeMne}ms` }} />
            {/* Jedan odsjaj s lijeva na desno, ograničen na oblik Crne Gore */}
            <g clipPath="url(#oblik-mne)">
              <rect
                className="odsjaj-mne"
                x={mne.okvir.x - mne.okvir.w * 0.8}
                y={mne.okvir.y - 2}
                width={mne.okvir.w * 0.8}
                height={mne.okvir.h + 4}
                fill="url(#odsjaj-mne)"
                style={{ '--pomak': `${mne.okvir.w * 1.8}px` }}
              />
            </g>
          </>
        )}
      </svg>
      <figcaption className="sporedno mali-tekst">
        {boje
          ? <>CO₂ po stanovniku{godina ? `, ${godina}.` : ''} · plavo bolje, crveno lošije od prosjeka EU
            {podaci.prosjek_eu && <> ({formatirajBroj(podaci.prosjek_eu.vrijednost, podaci.pokazatelj.jedinica)})</>}
            . Izvor: {podaci.pokazatelj.izvor}.</>
          : '40 evropskih država'}
      </figcaption>
    </figure>
  )
}
