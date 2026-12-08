import { useEffect, useMemo, useRef, useState } from 'react'
import L from 'leaflet'
import { CircleMarker, GeoJSON, MapContainer, Pane, Tooltip } from 'react-leaflet'
import { Maximize2 } from 'lucide-react'
import { bezPokreta } from '../pokret'
import { cssBoja, useTema } from '../tema'

// Na ekranu na dodir mapa se ne pomjera jednim prstom, da ne "hvata" skrolovanje stranice
// (zumiranje dugmadima ili sa dva prsta)
const NA_DODIR = typeof window !== 'undefined' && window.matchMedia?.('(pointer: coarse)').matches

// Početni pogled: cijela Evropa sa Islandom i Kiprom (mapa se sama prilagodi veličini okvira)
const EVROPA = L.latLngBounds([[34, -25], [71.5, 42]])
// Okvir za zum na državu: dijelovi van Evrope (npr. Svalbard, prekomorski dijelovi) se ne računaju
const OKVIR_ZUMA = { juz: 33, zapad: -26, sjever: 72, istok: 46 }
// Zum na državu: najviše ovoliko, da se vide i susjedi (male države ne popune mapu)
const NAJVECI_ZUM_DRZAVE = 5
const RAZMAK_ZUMA = [56, 56]
const TRAJANJE_LETA = 0.6

// Ivice: hover tanji od izabrane; izabrana u boji akcenta, da se razlikuju
const HOVER = { weight: 2.75, boja: '--text' }
const IZABRANA = { weight: 3.25, boja: '--accent' }
// Zaobljeni spojevi i krajevi linija, da ćoškovi ivice (ostrva, razuđene obale) budu glatki
const GLATKO = { lineJoin: 'round', lineCap: 'round' }

// Posebni slojevi (pane) iznad država (overlayPane = 400), ispod tooltipova (650); ne primaju miš,
// pa klik i hover idu državi ispod. Ivice se crtaju tu, bez premještanja putanja država (bringToFront).
const PANE_HOVER = 'hoverDrzava'
const PANE_IZABRANE = 'izabranaDrzava'
const STIL_PANE_HOVER = { zIndex: 440, pointerEvents: 'none' }
const STIL_PANE_IZABRANE = { zIndex: 450, pointerEvents: 'none' }
// Kružići (vazduh u glavnim gradovima): iznad država i ivica, primaju klik
const PANE_TACAKA = 'tackeVazduha'
const STIL_PANE_TACAKA = { zIndex: 460 }
const POLUPRECNIK_TACKE = NA_DODIR ? 9 : 7

function uOkviru(b) {
  return L.latLngBounds(
    [Math.max(b.getSouth(), OKVIR_ZUMA.juz), Math.max(b.getWest(), OKVIR_ZUMA.zapad)],
    [Math.min(b.getNorth(), OKVIR_ZUMA.sjever), Math.min(b.getEast(), OKVIR_ZUMA.istok)],
  )
}

// bojenje: { kljuc, drzave: { iso3: { boja: ime CSS promjenljive ili null, tooltip: HTML } },
//            tacke (nije obavezno): [{ iso3, lat, lon, boja, tooltip }] }
// (pravi ga bojenjeMape.js); null dok se podaci učitavaju. children: legenda iznad mape.
export default function Mapa({ granice, bojenje, izabranaDrzava, naKlik, children }) {
  // Boje se čitaju iz CSS promjenljivih, pa se mapa ponovo boji pri promjeni teme
  const tema = useTema()
  const boje = {
    susjed: cssBoja('--mapa-susjed'),
    ivica: cssBoja('--mapa-ivica'),
    hover: cssBoja(HOVER.boja),
    izabrana: cssBoja(IZABRANA.boja),
    bezPodatka: cssBoja('--mapa-bez-podatka'),
    bezPodatkaIvica: cssBoja('--mapa-bez-podatka-ivica'),
    tackaIvica: cssBoja('--mapa-tacka-ivica'),
  }
  const [mapa, setMapa] = useState(null)
  const hoverSloj = useRef(null)

  // Sloj država se ne pravi iznova pri izboru države, pa klik uvijek zove posljednju verziju naKlik
  const naKlikRef = useRef(naKlik)
  useEffect(() => {
    naKlikRef.current = naKlik
  }, [naKlik])

  const izabranaGranica = useMemo(
    () => granice?.features.find((f) => f.properties.iso3 === izabranaDrzava) ?? null,
    [granice, izabranaDrzava],
  )

  // Klik na kružić: izaberi državu i preleti do nje (isto kao klik na državu)
  function izaberiPoTacki(iso3) {
    naKlikRef.current(iso3)
    const obiljezje = granice?.features.find((f) => f.properties.iso3 === iso3)
    if (!mapa || !obiljezje) return
    const okvir = uOkviru(L.geoJSON(obiljezje).getBounds())
    const opcije = { padding: RAZMAK_ZUMA, maxZoom: NAJVECI_ZUM_DRZAVE }
    if (bezPokreta()) mapa.fitBounds(okvir, { ...opcije, animate: false })
    else mapa.flyToBounds(okvir, { ...opcije, duration: TRAJANJE_LETA })
  }

  function cijelaEvropa() {
    if (!mapa) return
    if (bezPokreta()) mapa.fitBounds(EVROPA, { animate: false })
    else mapa.flyToBounds(EVROPA, { duration: TRAJANJE_LETA })
  }

  // Zatvaranje panela (država više nije izabrana) vraća početni pogled
  const prethodna = useRef(izabranaDrzava)
  useEffect(() => {
    if (prethodna.current && !izabranaDrzava && mapa) {
      if (bezPokreta()) mapa.fitBounds(EVROPA, { animate: false })
      else mapa.flyToBounds(EVROPA, { duration: TRAJANJE_LETA })
    }
    prethodna.current = izabranaDrzava
  }, [izabranaDrzava, mapa])

  function skloniHover() {
    if (hoverSloj.current) {
      hoverSloj.current.remove()
      hoverSloj.current = null
    }
  }
  // Novi sloj država (druga tema ili podaci): ukloni stari hover
  useEffect(() => skloniHover, [bojenje, tema])

  function stil(obiljezje) {
    const iso3 = obiljezje.properties.iso3
    if (!iso3) {
      // Susjedi van naših 40 država: neutralna pozadina bez ivica, bez klika
      return { fillColor: boje.susjed, fillOpacity: 1, color: boje.susjed, weight: 1, interactive: false }
    }
    const boja = bojenje?.drzave[iso3]?.boja
    if (!boja) {
      // Nema podatka: površina kao kartica, isprekidana ivica (ne miješa se sa sivom bojom skale)
      return {
        ...GLATKO,
        fillColor: boje.bezPodatka, fillOpacity: 1, color: boje.bezPodatkaIvica, weight: 1.5, dashArray: '4 3',
      }
    }
    return { ...GLATKO, fillColor: cssBoja(boja), fillOpacity: 1, color: boje.ivica, weight: 1, dashArray: null }
  }

  function naSvakoObiljezje(obiljezje, sloj) {
    const iso3 = obiljezje.properties.iso3
    if (!iso3) return
    const tekst = bojenje?.drzave[iso3]?.tooltip
      ?? `<strong>${obiljezje.properties.naziv ?? obiljezje.properties.naziv_en}</strong><br>nema podatka`
    // Običan tooltip (nije permanent): Leaflet ga otvara na mouseover i zatvara na mouseout
    sloj.bindTooltip(tekst, { sticky: true, className: 'mapa-tooltip' })
    sloj.on({
      click: () => {
        naKlikRef.current(iso3)
        // Mapa klizi do države (samo na klik; učitavanje sa ?drzava= ne zumira)
        const okvir = uOkviru(sloj.getBounds())
        const opcije = { padding: RAZMAK_ZUMA, maxZoom: NAJVECI_ZUM_DRZAVE }
        if (bezPokreta()) sloj._map?.fitBounds(okvir, { ...opcije, animate: false })
        else sloj._map?.flyToBounds(okvir, { ...opcije, duration: TRAJANJE_LETA })
      },
      // Hover: ivica u posebnom neinteraktivnom sloju; putanje država se ne diraju
      mouseover: () => {
        skloniHover()
        if (!sloj._map) return
        hoverSloj.current = L.geoJSON(obiljezje, {
          pane: PANE_HOVER, interactive: false,
          style: { ...GLATKO, color: boje.hover, weight: HOVER.weight, fill: false },
        }).addTo(sloj._map)
      },
      mouseout: () => skloniHover(),
    })
  }

  const stilIzabrane = { ...GLATKO, color: boje.izabrana, weight: IZABRANA.weight, fill: false, dashArray: null }

  return (
    <div className="mapa-okvir">
      <MapContainer
        ref={setMapa}
        bounds={EVROPA}
        boundsOptions={{ padding: [8, 8] }}
        zoomSnap={0.25}
        minZoom={2.5}
        maxZoom={7}
        scrollWheelZoom={false}
        dragging={!NA_DODIR}
        touchZoom
        className="mapa"
        attributionControl
      >
        <Pane name={PANE_HOVER} style={STIL_PANE_HOVER} />
        {granice && (
          <GeoJSON
            // ključ mijenja sloj samo kad se promijeni bojenje ili tema (ne pri izboru države)
            key={`${bojenje?.kljuc ?? 'ucitavanje'}-${tema}`}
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
        {bojenje?.tacke && (
          <Pane name={PANE_TACAKA} style={STIL_PANE_TACAKA}>
            {bojenje.tacke.map((t) => (
              <CircleMarker
                key={`${t.iso3}-${tema}-${t.boja}`}
                center={[t.lat, t.lon]}
                radius={POLUPRECNIK_TACKE}
                pathOptions={{
                  fillColor: t.boja ? cssBoja(t.boja) : boje.bezPodatka,
                  fillOpacity: 1,
                  color: t.boja ? boje.tackaIvica : boje.bezPodatkaIvica,
                  weight: 1.5,
                  dashArray: t.boja ? null : '3 2',
                }}
                eventHandlers={{ click: () => izaberiPoTacki(t.iso3) }}
              >
                <Tooltip sticky className="mapa-tooltip">
                  <span dangerouslySetInnerHTML={{ __html: t.tooltip }} />
                </Tooltip>
              </CircleMarker>
            ))}
          </Pane>
        )}
      </MapContainer>

      <button type="button" className="dugme-mapa cijela-evropa" onClick={cijelaEvropa}>
        <Maximize2 size={15} strokeWidth={2} aria-hidden="true" /> Cijela Evropa
      </button>
      {children}

      {!bojenje && (
        <div className="mapa-ucitavanje" role="status">
          <span className="skeleton skeleton-mapa" aria-hidden="true" />
          <span>Učitavam podatke…</span>
        </div>
      )}
    </div>
  )
}
