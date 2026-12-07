import { useEffect, useMemo, useRef } from 'react'
import { GeoJSON, MapContainer, Pane } from 'react-leaflet'
import { formatirajBroj, klasaZa } from '../formati'
import { cssBoja, useTema } from '../tema'

// Na ekranu na dodir mapa se ne pomjera jednim prstom, da ne "hvata" skrolovanje stranice
// (zumiranje dugmadima ili sa dva prsta)
const NA_DODIR = typeof window !== 'undefined' && window.matchMedia?.('(pointer: coarse)').matches
// Na uskom ekranu mapa počinje manje uvećana, da se vidi cijela Evropa
const USKI_EKRAN = typeof window !== 'undefined' && window.innerWidth < 640

// Ivice: izabrana država deblja od države preko koje je miš, da se razlikuju
const DEBLJINA_IZABRANE = 2.25
const DEBLJINA_HOVER = 1.5
// Zaobljeni spojevi i krajevi linija, da ćoškovi ivice (ostrva, razuđene obale) budu glatki
const GLATKO = { lineJoin: 'round', lineCap: 'round' }

// Poseban sloj (pane) za ivicu izabrane države: iznad država (overlayPane = 400), ispod tooltipova (650).
// Ne prima miš (pointer-events: none), pa klik i hover idu državi ispod.
const PANE_IZABRANE = 'izabranaDrzava'
const STIL_PANE_IZABRANE = { zIndex: 450, pointerEvents: 'none' }

export default function Mapa({ granice, podaci, izabranaDrzava, naKlik }) {
  // Boje se čitaju iz CSS promjenljivih, pa se mapa ponovo boji pri promjeni teme
  const tema = useTema()
  const boje = {
    susjed: cssBoja('--mapa-susjed'),
    ivica: cssBoja('--mapa-ivica'),
    // Ivica izabrane države i hover su boje teksta (u tamnoj temi svijetla)
    istaknuto: cssBoja('--text'),
    bezPodatka: cssBoja('--mapa-bez-podatka'),
    bezPodatkaIvica: cssBoja('--mapa-bez-podatka-ivica'),
    blizu: cssBoja('--mapa-k3'),
  }

  // Sloj država se ne pravi iznova pri izboru države, pa klik uvijek zove posljednju verziju naKlik
  const naKlikRef = useRef(naKlik)
  useEffect(() => {
    naKlikRef.current = naKlik
  }, [naKlik])

  const poIso3 = useMemo(() => {
    const mapa = {}
    podaci?.vrijednosti.forEach((v) => { mapa[v.iso3] = v })
    return mapa
  }, [podaci])

  // Samo granica izabrane države, za poseban sloj sa ivicom
  const izabranaGranica = useMemo(
    () => granice?.features.find((f) => f.properties.iso3 === izabranaDrzava) ?? null,
    [granice, izabranaDrzava],
  )

  const pokazatelj = podaci?.pokazatelj
  const eu = podaci?.prosjek_eu?.vrijednost

  // Stil država ne zavisi od izabrane države (njena ivica je u posebnom sloju)
  function stil(obiljezje) {
    const iso3 = obiljezje.properties.iso3
    if (!iso3) {
      // Susjedi van naših 40 država: neutralna pozadina bez ivica, bez klika
      return { fillColor: boje.susjed, fillOpacity: 1, color: boje.susjed, weight: 1, interactive: false }
    }
    const v = poIso3[iso3]
    if (!v || !pokazatelj) {
      // Nema podatka: površina kao kartica, isprekidana ivica (ne miješa se sa sivom "blizu prosjeka")
      return {
        ...GLATKO,
        fillColor: boje.bezPodatka, fillOpacity: 1, color: boje.bezPodatkaIvica, weight: 1.5, dashArray: '4 3',
      }
    }
    const klasa = klasaZa(v.vrijednost, eu, pokazatelj.vece_je_bolje)
    return {
      ...GLATKO,
      fillColor: klasa ? cssBoja(klasa.boja) : boje.blizu,
      fillOpacity: 1,
      color: boje.ivica,
      weight: 1,
      dashArray: null,
    }
  }

  function naSvakoObiljezje(obiljezje, sloj) {
    const iso3 = obiljezje.properties.iso3
    if (!iso3) return
    const v = poIso3[iso3]
    const naziv = v?.naziv ?? obiljezje.properties.naziv_en
    const tekst = v
      ? `<strong>${naziv}</strong><br>${formatirajBroj(v.vrijednost, pokazatelj.jedinica)} (${v.godina})<br>rang ${v.rang} od ${podaci.vrijednosti.length}`
      : `<strong>${naziv}</strong><br>nema podatka`
    // Običan tooltip (nije permanent): Leaflet ga otvara na mouseover i zatvara na mouseout
    sloj.bindTooltip(tekst, { sticky: true, className: 'mapa-tooltip' })
    sloj.on({
      click: () => naKlikRef.current(iso3),
      // Hover samo mijenja stil, bez premještanja putanje u DOM-u (premještanje je kvarilo klik i mouseout)
      mouseover: () => sloj.setStyle({ weight: DEBLJINA_HOVER, color: boje.istaknuto, dashArray: null }),
      mouseout: () => sloj.setStyle(stil(obiljezje)),
    })
  }

  const stilIzabrane = {
    ...GLATKO,
    color: boje.istaknuto,
    weight: DEBLJINA_IZABRANE,
    fill: false,
    dashArray: null,
  }

  return (
    <div className="mapa-okvir">
      <MapContainer
        center={USKI_EKRAN ? [54, 15] : [53, 14]}
        zoom={USKI_EKRAN ? 3 : 4}
        zoomSnap={0.5}
        minZoom={2.5}
        maxZoom={7}
        scrollWheelZoom={false}
        dragging={!NA_DODIR}
        touchZoom
        className="mapa"
        attributionControl
      >
        {granice && (
          <GeoJSON
            // ključ mijenja sloj samo kad se promijene podaci ili tema (ne pri izboru države)
            key={`${pokazatelj?.kod ?? 'ucitavanje'}-${podaci ? 'p' : 'n'}-${tema}`}
            data={granice}
            style={stil}
            onEachFeature={naSvakoObiljezje}
            attribution="Granice: Natural Earth"
          />
        )}
        <Pane name={PANE_IZABRANE} style={STIL_PANE_IZABRANE}>
          {izabranaGranica && (
            <GeoJSON
              // novi sloj pri promjeni države ili teme
              key={`${izabranaDrzava}-${tema}`}
              data={izabranaGranica}
              style={stilIzabrane}
              interactive={false}
            />
          )}
        </Pane>
      </MapContainer>
      {!podaci && (
        <div className="mapa-ucitavanje" role="status">
          <span className="skeleton skeleton-mapa" aria-hidden="true" />
          <span>Učitavam podatke…</span>
        </div>
      )}
    </div>
  )
}
