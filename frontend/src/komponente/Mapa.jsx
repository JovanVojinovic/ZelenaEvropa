import { useMemo } from 'react'
import { GeoJSON, MapContainer } from 'react-leaflet'
import { formatirajBroj, klasaZa } from '../formati'
import { cssBoja, useTema } from '../tema'

// Na ekranu na dodir mapa se ne pomjera jednim prstom, da ne "hvata" skrolovanje stranice
// (zumiranje dugmadima ili sa dva prsta)
const NA_DODIR = typeof window !== 'undefined' && window.matchMedia?.('(pointer: coarse)').matches
// Na uskom ekranu mapa počinje manje uvećana, da se vidi cijela Evropa
const USKI_EKRAN = typeof window !== 'undefined' && window.innerWidth < 640

export default function Mapa({ granice, podaci, izabranaDrzava, naKlik }) {
  // Boje se čitaju iz CSS promjenljivih, pa se mapa ponovo boji pri promjeni teme
  const tema = useTema()
  const boje = {
    susjed: cssBoja('--mapa-susjed'),
    ivica: cssBoja('--mapa-ivica'),
    izabrana: cssBoja('--mapa-izabrana'),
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
      return {
        fillColor: boje.bezPodatka, fillOpacity: 1, color: izabrana ? boje.izabrana : boje.bezPodatkaIvica,
        weight: izabrana ? 3 : 1.5, dashArray: '4 3',
      }
    }
    const klasa = klasaZa(v.vrijednost, eu, pokazatelj.vece_je_bolje)
    return {
      fillColor: klasa ? cssBoja(klasa.boja) : boje.blizu,
      fillOpacity: 1,
      color: izabrana ? boje.izabrana : boje.ivica,
      weight: izabrana ? 3 : 1,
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
    sloj.on({
      click: () => naKlik(iso3),
      // Pri prelasku mišem država dobije deblju ivicu
      mouseover: () => {
        if (iso3 === izabranaDrzava) return
        sloj.setStyle({ weight: 2.5, color: boje.izabrana })
        sloj.bringToFront()
      },
      mouseout: () => sloj.setStyle(stil(obiljezje)),
    })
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
            // ključ mijenja sloj kad se promijene podaci, izbor ili tema, da se boje ponovo izračunaju
            key={`${pokazatelj?.kod ?? 'ucitavanje'}-${izabranaDrzava ?? ''}-${podaci ? 'p' : 'n'}-${tema}`}
            data={granice}
            style={stil}
            onEachFeature={naSvakoObiljezje}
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
