// Male SVG mape zagonetke (bez imena država): kraj igre sa „letom" do rješenja i kolekcija pogođenih država.
// Isti GeoJSON i projekcija kao mapa na početnoj (mapaPocetne.js), bez Leaflet-a (lagano, bez oblačića sa imenima).
import { useEffect, useState } from 'react'
import { bezPokreta } from '../pokret'
import { pripremiMapu } from '../mapaPocetne'

let obecanje = null
function ucitajMapu() {
  obecanje ??= fetch('/granice_evrope.geojson')
    .then((o) => o.json())
    .then(pripremiMapu)
    .catch((e) => { obecanje = null; throw e })
  return obecanje
}

function useMapaEvrope() {
  const [mapa, setMapa] = useState(null)
  useEffect(() => {
    let aktivno = true
    ucitajMapu().then((m) => aktivno && setMapa(m)).catch(() => {})
    return () => { aktivno = false }
  }, [])
  return mapa
}

// Okvir oko države sa razmakom, najmanje 150 × 110 jedinica (da se vide i susjedi, kao ograničen zum na velikoj mapi)
function okvirDrzave(o, sirina, visina) {
  const w = Math.max(o.w * 2.2, 150)
  const h = Math.max(o.h * 2.2, 110, w * (visina / sirina) * 0.8)
  const sw = Math.max(w, h * (sirina / visina))
  const sh = sw * (visina / sirina)
  return [o.x + o.w / 2 - sw / 2, o.y + o.h / 2 - sh / 2, sw, sh]
}

const TRAJANJE_LETA = 900
const glatko = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2)

export function MapaRjesenja({ iso3, naziv }) {
  const mapa = useMapaEvrope()
  // 0 = cijela Evropa, 1 = država; uz prefers-reduced-motion odmah 1
  const [napredak, setNapredak] = useState(() => (bezPokreta() ? 1 : 0))

  useEffect(() => {
    if (!mapa || bezPokreta()) return
    let okvir
    let start = null
    const korak = (sad) => {
      start ??= sad + 350 // kratka pauza da se prvo vidi cijela Evropa
      const t = Math.min(1, Math.max(0, (sad - start) / TRAJANJE_LETA))
      setNapredak(glatko(t))
      if (t < 1) okvir = requestAnimationFrame(korak)
    }
    okvir = requestAnimationFrame(korak)
    return () => cancelAnimationFrame(okvir)
  }, [mapa, iso3])

  const d = mapa?.drzave.find((x) => x.iso3 === iso3)
  const pocetak = mapa ? [0, 0, mapa.sirina, mapa.visina] : [0, 0, 600, 558]
  const cilj = d ? okvirDrzave(d.okvir, mapa.sirina, mapa.visina) : pocetak
  const pogled = pocetak.map((v, i) => v + (cilj[i] - v) * napredak)

  return (
    <svg className="mapa-zagonetke mapa-rjesenja" viewBox={pogled.join(' ')} role="img"
      aria-label={`Mapa Evrope: rješenje je ${naziv}`}>
      {mapa?.drzave.map((x) => (
        <path key={x.iso3} d={x.d} className={x.iso3 === iso3 ? 'rjesenje' : ''} vectorEffect="non-scaling-stroke" />
      ))}
    </svg>
  )
}

export function MapaKolekcije({ pogodjene }) {
  const mapa = useMapaEvrope()
  const skup = new Set(pogodjene)
  return (
    <svg className="mapa-zagonetke mapa-kolekcije" viewBox={mapa ? `0 0 ${mapa.sirina} ${mapa.visina}` : '0 0 600 558'}
      role="img" aria-label={`Kolekcija: pogođeno ${skup.size} od 41 države`}>
      {mapa?.drzave.map((d) => (
        <path key={d.iso3} d={d.d} className={skup.has(d.iso3) ? 'pogodjena' : ''} vectorEffect="non-scaling-stroke" />
      ))}
    </svg>
  )
}
