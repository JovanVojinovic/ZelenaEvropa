import { useMemo } from 'react'
import { GeoJSON, MapContainer } from 'react-leaflet'
import { formatirajBroj, klasaZa } from '../formati'

// Susjedi van naših 40 država: svijetla pozadina bez ivica, da se ne miješaju sa sivom "blizu prosjeka"
const BOJA_SUSJEDA = '#f3f2ee'
const BOJA_IVICE = '#ffffff'

export default function Mapa({ granice, podaci, izabranaDrzava, naKlik }) {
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
      return { fillColor: BOJA_SUSJEDA, fillOpacity: 1, color: BOJA_SUSJEDA, weight: 1, interactive: false }
    }
    const izabrana = iso3 === izabranaDrzava
    const v = poIso3[iso3]
    if (!v || !pokazatelj) {
      // Nema podatka: bijelo sa isprekidanom ivicom (ne miješa se sa sivom "blizu prosjeka")
      return {
        fillColor: '#ffffff', fillOpacity: 1, color: izabrana ? '#111' : '#6b6a66',
        weight: izabrana ? 3 : 1.5, dashArray: '4 3',
      }
    }
    const klasa = klasaZa(v.vrijednost, eu, pokazatelj.vece_je_bolje)
    return {
      fillColor: klasa ? klasa.boja : '#c5c4be',
      fillOpacity: 1,
      color: izabrana ? '#111' : BOJA_IVICE,
      weight: izabrana ? 3 : 1,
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
    sloj.bindTooltip(tekst, { sticky: true })
    sloj.on({ click: () => naKlik(iso3) })
  }

  return (
    <div className="mapa-okvir">
      <MapContainer
        center={[53, 14]}
        zoom={4}
        minZoom={3}
        maxZoom={7}
        scrollWheelZoom={false}
        className="mapa"
        attributionControl={true}
      >
        {granice && (
          <GeoJSON
            // ključ mijenja sloj kad se promijene podaci ili izbor, da se boje ponovo izračunaju
            key={`${pokazatelj?.kod ?? 'ucitavanje'}-${izabranaDrzava ?? ''}-${podaci ? 'p' : 'n'}`}
            data={granice}
            style={stil}
            onEachFeature={naSvakoObiljezje}
            attribution="Granice: Natural Earth"
          />
        )}
      </MapContainer>
      {!podaci && <div className="mapa-ucitavanje">Učitavam podatke...</div>}
    </div>
  )
}
