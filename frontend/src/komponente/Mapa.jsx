import { useMemo, useRef } from 'react'
import { GeoJSON, MapContainer } from 'react-leaflet'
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

export default function Mapa({ granice, podaci, izabranaDrzava, naKlik }) {
  // Boje se čitaju iz CSS promjenljivih, pa se mapa ponovo boji pri promjeni teme
  const tema = useTema()
  const boje = {
    susjed: cssBoja('--mapa-susjed'),
    ivica: cssBoja('--mapa-ivica'),
    // Ivica izabrane države je boje teksta (u tamnoj temi svijetla)
    izabrana: cssBoja('--text'),
    bezPodatka: cssBoja('--mapa-bez-podatka'),
    bezPodatkaIvica: cssBoja('--mapa-bez-podatka-ivica'),
    blizu: cssBoja('--mapa-k3'),
  }

  const poIso3 = useMemo(() => {
    const mapa = {}
    podaci?.vrijednosti.forEach((v) => { mapa[v.iso3] = v })
    return mapa
  }, [podaci])

  const pokazatelj = podaci?.pokazatelj
  const eu = podaci?.prosjek_eu?.vrijednost
  // Sloj izabrane države: uvijek se crta iznad susjeda, da mu susjedi ne prekriju granicu
  const izabraniSloj = useRef(null)
  const izabranuNaVrh = () => {
    const sloj = izabraniSloj.current
    // Samo ako je to i dalje izabrana država i sloj je na mapi (stari sloj se ne smije vratiti)
    if (sloj?._map && sloj.feature.properties.iso3 === izabranaDrzava) sloj.bringToFront()
  }

  function stil(obiljezje) {
    const iso3 = obiljezje.properties.iso3
    if (!iso3) {
      // Susjedi van naših 40 država: neutralna pozadina bez ivica, bez klika
      return { fillColor: boje.susjed, fillOpacity: 1, color: boje.susjed, weight: 1, interactive: false }
    }
    const izabrana = iso3 === izabranaDrzava
    const v = poIso3[iso3]
    if (!v || !pokazatelj) {
      // Nema podatka: površina kao kartica, isprekidana ivica (ne miješa se sa sivom "blizu prosjeka")
      // (izabrana bez podatka dobija punu ivicu kao i ostale izabrane)
      return {
        ...GLATKO,
        fillColor: boje.bezPodatka, fillOpacity: 1, color: izabrana ? boje.izabrana : boje.bezPodatkaIvica,
        weight: izabrana ? DEBLJINA_IZABRANE : 1.5, dashArray: izabrana ? null : '4 3',
      }
    }
    const klasa = klasaZa(v.vrijednost, eu, pokazatelj.vece_je_bolje)
    return {
      ...GLATKO,
      fillColor: klasa ? cssBoja(klasa.boja) : boje.blizu,
      fillOpacity: 1,
      color: izabrana ? boje.izabrana : boje.ivica,
      weight: izabrana ? DEBLJINA_IZABRANE : 1,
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
    sloj.bindTooltip(tekst, { sticky: true, className: 'mapa-tooltip' })
    const izabrana = iso3 === izabranaDrzava
    if (izabrana) izabraniSloj.current = sloj
    sloj.on({
      click: () => naKlik(iso3),
      // Hover: tanja ivica od izabrane; izabrana se ne mijenja
      mouseover: () => {
        if (izabrana) return
        sloj.setStyle({ weight: DEBLJINA_HOVER, color: boje.izabrana })
        sloj.bringToFront()
        // izabrana ostaje iznad, da joj hover susjeda ne prekrije granicu
        izabranuNaVrh()
      },
      // Vraća se stil iz stil() (ne resetStyle), pa izabrana zadržava svoju ivicu
      mouseout: () => {
        if (izabrana) return
        sloj.setStyle(stil(obiljezje))
        izabranuNaVrh()
      },
    })
  }

  // Kad se sloj sa svim državama doda na mapu, izabranu prebaci na vrh
  // (u onEachFeature još nije na mapi, a države dodate posle nje bi je prekrile)
  const naDodavanjeSloja = () => izabranuNaVrh()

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
            // ključ mijenja sloj kad se promijene podaci, izbor ili tema, da se boje ponovo izračunaju
            key={`${pokazatelj?.kod ?? 'ucitavanje'}-${izabranaDrzava ?? ''}-${podaci ? 'p' : 'n'}-${tema}`}
            data={granice}
            style={stil}
            onEachFeature={naSvakoObiljezje}
            eventHandlers={{ add: naDodavanjeSloja }}
            attribution="Granice: Natural Earth"
          />
        )}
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
