import { useEffect, useRef, useState } from 'react'
import L from 'leaflet'
import { MapContainer } from 'react-leaflet'
import { Leaf, Maximize2, Minus, Plus, Scan } from 'lucide-react'
import { bezPokreta } from '../pokret'
import { useKasnjenje } from '../kasnjenje'
import { izborPoslePogleda, pokrivenoListom, pomakZaKarticu } from '../pogledMape'
import { cssBoja, useTema } from '../tema'

// Na ekranu na dodir mapa se ne pomjera jednim prstom, da ne "hvata" skrolovanje stranice
// (zumiranje dugmadima ili sa dva prsta)
const NA_DODIR = typeof window !== 'undefined' && window.matchMedia?.('(pointer: coarse)').matches

// Pogledi (jug-zapad, sjever-istok). „Cijela Evropa": sa Islandom i Kiprom.
const EVROPA = L.latLngBounds([[34, -25], [71.5, 42]])
// Početni pogled na desktopu: malo bliže i južnije (manje Atlantika, Afrike i dalekog sjevera)
const POCETNI_DESKTOP = L.latLngBounds([[35, -11], [68, 38]])
// Početni pogled na telefonu: srednja i jugoistočna Evropa, Crna Gora u vidu
const POCETNI_TELEFON = L.latLngBounds([[36, 5], [55, 33]])
const ZAPADNI_BALKAN = L.latLngBounds([[39.5, 13], [47, 24]])
const SIRINA_TELEFONA = 640
// Oblast koju renderer uvijek crta (sve što se razumno vidi oko Evrope; dalji susjedi se ne crtaju unaprijed)
const OBLAST_CRTANJA = L.latLngBounds([[26, -35], [75, 65]])
// SVG najviše ovoliko piksela po strani (na najvećem zumu se ne crta cijela oblast, da SVG ne bude ogroman)
const NAJVECI_SVG_PX = 8000

// Okvir za zum na državu: dijelovi van Evrope (npr. Svalbard, prekomorski dijelovi) se ne računaju
const OKVIR_ZUMA = { juz: 33, zapad: -26, sjever: 72, istok: 46 }
// Zum na državu: najviše ovoliko, da se vide i susjedi (male države ne popune mapu)
const NAJVECI_ZUM_DRZAVE = 5
const RAZMAK_ZUMA = [56, 56]
const TRAJANJE_LETA = 0.6

// Ivice: hover tanji od izabrane; izabrana u boji akcenta (sa sjajem, vidi App.css), da se razlikuju
const HOVER = { weight: 2.75, boja: '--text' }
const IZABRANA = { weight: 3, boja: '--accent' }
// Kad je država izabrana, ostale vrlo blago izblijede (0,9; ranije 0,8, pa bez blijeđenja). Jedini izuzetak od pravila
// „boje podataka se nikad ne blijede" (docs/dizajn.md); koraci legende ostaju razlučivi (provjeri_boje.py čita ovu vrijednost)
const IZBLIJEDJELO = 0.9
// Zaobljeni spojevi i krajevi linija, da ćoškovi ivice (ostrva, razuđene obale) budu glatki
const GLATKO = { lineJoin: 'round', lineCap: 'round' }
// Država bez podatka: šrafura (SVG pattern ispod, boje iz CSS promjenljivih) i isprekidana ivica
const SRAFURA = 'url(#srafura-mape)'
const IVICA_BEZ_PODATKA = { weight: 1.6, dashArray: '5 4' }

// Posebni slojevi (pane): države su u overlayPane (z-index 400), tooltipovi u 650.
// Šrafura, hover i izabrana ivica ne primaju miš, pa klik i hover idu državi ispod.
// Ivice se crtaju u svojim slojevima, bez premještanja putanja država (bringToFront kvari klik).
const PANE = {
  srafura: { ime: 'srafuraBezPodatka', zIndex: 420, mis: false },
  hover: { ime: 'hoverDrzava', zIndex: 440, mis: false },
  izabrana: { ime: 'izabranaDrzava', zIndex: 450, mis: false },
  tacke: { ime: 'tackeVazduha', zIndex: 460, mis: true },
}
const POLUPRECNIK_TACKE = NA_DODIR ? 9 : 7

// SVG renderer koji uvijek crta cijelu oblast oko Evrope, a ne samo vidljivi dio + 10 % (Leaflet podrazumijevano).
// Inače su pri povlačenju i zumiranju prazni kvadrati dok se miš ne pusti. Razmak (padding) se računa prije
// svakog crtanja: koliko širina/visina mape treba dodati sa svake strane da oblast stane, uz gornju granicu.
export function potrebanRazmak(mapa, oblast = OBLAST_CRTANJA) {
  const vel = mapa.getSize()
  if (!vel.x || !vel.y) return 0.1
  const zum = mapa.getZoom()
  const vidljivo = mapa.getPixelBounds()
  const sz = mapa.project(oblast.getNorthWest(), zum)
  const ji = mapa.project(oblast.getSouthEast(), zum)
  const razmak = Math.max(
    (vidljivo.min.x - sz.x) / vel.x, (ji.x - vidljivo.max.x) / vel.x,
    (vidljivo.min.y - sz.y) / vel.y, (ji.y - vidljivo.max.y) / vel.y, 0,
  ) + 0.05
  const najvise = Math.max(0.5, (NAJVECI_SVG_PX / Math.max(vel.x, vel.y) - 1) / 2)
  return Math.min(Math.max(razmak, 0.1), najvise)
}

const RendererEvrope = L.SVG.extend({
  _update() {
    // usred animacije zuma Leaflet ne crta ponovo, pa se ni razmak tada ne mijenja
    if (this._map && !(this._map._animatingZoom && this._bounds)) this.options.padding = potrebanRazmak(this._map)
    L.SVG.prototype._update.call(this)
  },
})

function uOkviru(b) {
  return L.latLngBounds(
    [Math.max(b.getSouth(), OKVIR_ZUMA.juz), Math.max(b.getWest(), OKVIR_ZUMA.zapad)],
    [Math.min(b.getNorth(), OKVIR_ZUMA.sjever), Math.min(b.getEast(), OKVIR_ZUMA.istok)],
  )
}

// Okvir najvećeg dijela države (kopno), bez udaljenih ostrva (Azori, Kanari, Madeira): za let i listiće pri pogotku
function glavniOkvir(sloj) {
  const ll = sloj.getLatLngs()
  const poligoni = Array.isArray(ll[0]?.[0]) ? ll : [ll] // MultiPolygon: [[prsten, rupe…], …]
  let najveci = null
  let povrsina = -1
  for (const pol of poligoni) {
    const b = L.latLngBounds(pol[0])
    const p = (b.getNorth() - b.getSouth()) * (b.getEast() - b.getWest())
    if (p > povrsina) {
      povrsina = p
      najveci = b
    }
  }
  return najveci ?? sloj.getBounds()
}

function pocetniPogled() {
  return typeof window !== 'undefined' && window.innerWidth < SIRINA_TELEFONA ? POCETNI_TELEFON : POCETNI_DESKTOP
}

// lijevo: širina s lijeva koju pokriva kartica zagonetke (0 kad je nema ili je skupljena), pa ono što je
// važno (država, Evropa, Zapadni Balkan) ne završi ispod nje
// Na telefonu se dole dodaje dio mape koji pokriva donji list zagonetke (ako je otvoren)
// Koliko pomjeriti mapu (px) da okvir države bude u vidljivom dijelu iznad lista; null ako je već vidljiv.
// Kad je vidljiv, ne dira se; inače se centar države stavlja u sredinu vidljivog dijela.
function pomakDoVidljivog(mapa, okvir, dolje) {
  const vel = mapa.getSize()
  const gl = mapa.latLngToContainerPoint(okvir.getNorthWest())
  const dd = mapa.latLngToContainerPoint(okvir.getSouthEast())
  const vidljivo = gl.x >= 0 && gl.y >= 0 && dd.x <= vel.x && dd.y <= vel.y - dolje
  if (vidljivo) return null
  const centar = mapa.latLngToContainerPoint(okvir.getCenter())
  return L.point(centar.x - vel.x / 2, centar.y - (vel.y - dolje) / 2)
}

// legenda: koliko px odozdo pokriva legenda (na desktopu je preko mape, dolje lijevo); za pogled na cijelu
// Evropu se ostavlja taj prostor, da legenda ne prekrije jug (npr. Pirinejsko poluostrvo kod „Put do 2030")
function idiNa(mapa, okvir, { padding = [0, 0], odmah = false, ...opcije } = {}, lijevo = 0, legenda = 0) {
  if (!mapa) return
  const list = document.querySelector('.lz-list')
  const dolje = Math.max(pokrivenoListom(mapa.getContainer().getBoundingClientRect(), list?.getBoundingClientRect()), legenda)
  const razmak = { paddingTopLeft: [padding[0] + lijevo, padding[1]], paddingBottomRight: [padding[0], padding[1] + dolje] }
  if (odmah || bezPokreta()) mapa.fitBounds(okvir, { ...opcije, ...razmak, animate: false })
  else mapa.flyToBounds(okvir, { ...opcije, ...razmak, duration: TRAJANJE_LETA })
}

// Pogodak u zagonetki (iz trake na mapi): čim let stigne do države, obris pulsira ~1 s i istovremeno se iz nje
// rasprši 20 listova: brzo izlete (~0,3 s), pa polako padaju i nestaju (ukupno ~1,4 s).
// Boje država se ne mijenjaju i ne blijede: isticanje je samo obrisom i listovima.
const TRAJANJE_SLAVLJA_MS = 1500
const BROJ_LISTOVA_SLAVLJA = 20
const LISTICI_SLAVLJA = Array.from({ length: BROJ_LISTOVA_SLAVLJA }, (_, i) => {
  const ugao = ((360 / BROJ_LISTOVA_SLAVLJA) * i + (i % 2 ? 9 : -6)) * (Math.PI / 180)
  const daljina = 90 + ((i * 7) % 5) * 28 // 90–202 px, preko granica države
  return {
    dx: Math.round(Math.cos(ugao) * daljina),
    dy: Math.round(Math.sin(ugao) * daljina),
    pad: 50 + ((i * 3) % 4) * 15, // koliko još padne posle izletanja
    okret: (i % 2 ? 1 : -1) * (140 + ((i * 37) % 160)),
    velicina: 28 + ((i * 5) % 3) * 4, // 28–36 px (ranije 18–20)
  }
})

// Boja reda sa razlikom prema EU u kratkoj kartici („blizu prosjeka" ostaje siv)
const KLASA_OPISA = { bolje: 'tekst-bolje', losije: 'tekst-losije' }

const nazivIzGranica = (f) => f.properties.naziv ?? f.properties.naziv_en

// bojenje: { kljuc, drzave: { iso3: { boja: ime CSS promjenljive ili null, tooltip: HTML, kartica } },
//            tacke (nije obavezno): [{ iso3, lat, lon, boja, tooltip }] }
// (pravi ga bojenjeMape.js); null dok se podaci učitavaju. children: legenda iznad mape.
// naDetalje: na telefonu dugme „Detalji" u kratkoj kartici (skrol do panela). greska: zahtjev za podatke nije uspio.
// proslava: { iso3, id } kad je država pogođena u zagonetki (novi id = nova proslava), inače null
// lijeviRazmak: koliko px s lijeva pokriva otvorena kartica zagonetke (0 kad je nema); preko: ta kartica (u mapi)
// donjiList: na telefonu je otvoren donji list zagonetke (početni pogled se tada ponovo računa sa njegovom visinom)
export default function Mapa({
  granice, bojenje, izabranaDrzava, naKlik, naDetalje, greska = false, proslava = null, lijeviRazmak = 0, preko = null,
  donjiList = false, children,
}) {
  const tema = useTema()
  const [mapa, setMapa] = useState(null)
  // Posljednje bojenje ostaje na mapi dok se učitava novo, pa se boje pretapaju umjesto da mapa nestane
  const [prikazano, setPrikazano] = useState(null)
  if (bojenje && bojenje !== prikazano) setPrikazano(bojenje)
  // Natpis „Učitavam…" tek ako novi podaci kasne duže od 1 s (inače bi bljesnuo pri svakoj promjeni)
  // (ne i kad zahtjev nije uspio: tada stranica prikazuje grešku)
  const ucitavaNovo = useKasnjenje(!bojenje && Boolean(prikazano) && !greska, 1000)

  // Slojevi se prave jednom (po granicama); sve ostalo je promjena stila
  const sl = useRef(null)
  // Razmak kartice zagonetke i pomak mape pri njenom otvaranju (čitaju se u rukovaocima klika)
  const razmak = useRef(lijeviRazmak)
  const pomak = useRef(null)
  // Visina legende preko mape (desktop; 0 na telefonu, gdje je legenda ispod mape) i pogled koji je mapa sama
  // namjestila (početni, „Cijela Evropa", „Zapadni Balkan"). Dok korisnik ne pomjeri mapu, promjena legende
  // (npr. drugi pokazatelj) ponovo uklapa taj pogled; posle povlačenja, zuma ili klika na državu – ne.
  const [visinaLegende, setVisinaLegende] = useState(0)
  const legendaRef = useRef(0)
  const autoPogled = useRef(pocetniPogled())
  const uklopljenoSaLegendom = useRef(0)
  const leti = (okvir, opcije) => {
    pomak.current = null // novi pogled već računa karticu
    autoPogled.current = okvir
    uklopljenoSaLegendom.current = legendaRef.current
    idiNa(mapa, okvir, opcije, razmak.current, legendaRef.current)
  }
  const naKlikRef = useRef(naKlik)
  useEffect(() => {
    naKlikRef.current = naKlik
  })

  // --- Pane-ovi, rendereri i slojevi (jednom po mapi i granicama) ---
  useEffect(() => {
    if (!mapa || !granice) return
    const rendereri = {}
    for (const [kljuc, p] of Object.entries(PANE)) {
      const pane = mapa.getPane(p.ime) ?? mapa.createPane(p.ime)
      pane.style.zIndex = p.zIndex
      if (!p.mis) pane.style.pointerEvents = 'none'
      rendereri[kljuc] = new RendererEvrope({ pane: p.ime })
    }
    rendereri.drzave = new RendererEvrope()

    const drzave = {}
    const srafure = {}
    const hoveri = {}
    const obrisi = {}
    // Obrisi (hover i izabrana) se prave unaprijed za sve države, kao šrafura, i samo se pale i gase.
    // Putanja dodata usred leta mape bi se nacrtala u pogrešnoj razmjeri i odskočila do kraja leta.
    let hover = null
    const skloniHover = () => {
      hover?.setStyle({ opacity: 0 })
      hover = null
    }
    // Dok mapa leti ili se povlači nema hover obrisa (inače bi iskakali na državama koje prolaze ispod miša)
    let uPokretu = false
    // Tokom leta (flyTo) i animacije zuma (točkić, +/−) Leaflet ne crta ponovo nego uvećava cijelu SVG sliku,
    // pa bi i ivice bile deblje i na kraju se naglo stanjile. CSS promjenljiva --k-poteza poništava to
    // uvećanje (App.css). Postavlja se na mapPane: tokom animacije zuma on ima klasu leaflet-zoom-anim,
    // pa se i promjenljiva mijenja istim CSS prelazom kao i uvećanje slike.
    const okvir = mapa.getPanes().mapPane
    let zumCrtanja = mapa.getZoom()
    const naZum = () => okvir.style.setProperty('--k-poteza', mapa.getZoomScale(zumCrtanja, mapa.getZoom()))
    const naAnimacijuZuma = (e) => okvir.style.setProperty('--k-poteza', mapa.getZoomScale(zumCrtanja, e.zoom))
    const naPocetakPokreta = () => { uPokretu = true; skloniHover() }
    const naKrajPokreta = () => {
      uPokretu = false
      zumCrtanja = mapa.getZoom()
      okvir.style.setProperty('--k-poteza', 1)
    }
    const dogadjaji = {
      movestart: naPocetakPokreta, moveend: naKrajPokreta, viewreset: naKrajPokreta, zoom: naZum, zoomanim: naAnimacijuZuma,
      dragstart: () => { autoPogled.current = null },
    }
    mapa.on(dogadjaji)

    const slojDrzava = L.geoJSON(granice, {
      renderer: rendereri.drzave,
      style: (f) => (f.properties.iso3
        ? { ...GLATKO, fillOpacity: 1, weight: 1 }
        // Susjedi van naših država: neutralna pozadina bez ivica, bez klika
        : { fillOpacity: 1, weight: 1, interactive: false }),
      onEachFeature: (f, sloj) => {
        const iso3 = f.properties.iso3
        if (!iso3) return
        drzave[iso3] = sloj
        // Običan tooltip (nije permanent): Leaflet ga otvara na mouseover i zatvara na mouseout
        sloj.bindTooltip(`<strong>${nazivIzGranica(f)}</strong>`, { sticky: true, className: 'mapa-tooltip' })
        sloj.on({
          click: () => {
            naKlikRef.current(iso3)
            // Mapa klizi do države (samo na klik; učitavanje sa ?drzava= ne zumira)
            pomak.current = null
            autoPogled.current = null
            idiNa(mapa, uOkviru(sloj.getBounds()), { padding: RAZMAK_ZUMA, maxZoom: NAJVECI_ZUM_DRZAVE }, razmak.current)
          },
          // Hover: ivica u posebnom neinteraktivnom sloju; putanje država se ne diraju
          mouseover: () => {
            skloniHover()
            if (uPokretu || !hoveri[iso3]) return
            hover = hoveri[iso3]
            hover.setStyle({ color: cssBoja(HOVER.boja), opacity: 1 })
          },
          mouseout: skloniHover,
        })
      },
    }).addTo(mapa)

    // Šrafura: iste granice, iznad država; vidljiva samo za države bez podatka (providnost se pretapa)
    const nasih40 = { ...granice, features: granice.features.filter((f) => f.properties.iso3) }
    const slojSrafure = L.geoJSON(nasih40, {
      renderer: rendereri.srafura, pane: PANE.srafura.ime, interactive: false,
      style: { ...GLATKO, ...IVICA_BEZ_PODATKA, fillColor: SRAFURA, fillOpacity: 0, opacity: 0 },
      onEachFeature: (f, sloj) => { srafure[f.properties.iso3] = sloj },
    }).addTo(mapa)

    // Hover i izabrana ivica: nevidljive dok se ne upale (opacity)
    const slojHovera = L.geoJSON(nasih40, {
      renderer: rendereri.hover, pane: PANE.hover.ime, interactive: false,
      style: { ...GLATKO, weight: HOVER.weight, fill: false, opacity: 0 },
      onEachFeature: (f, sloj) => { hoveri[f.properties.iso3] = sloj },
    }).addTo(mapa)
    const slojIzabrane = L.geoJSON(nasih40, {
      renderer: rendereri.izabrana, pane: PANE.izabrana.ime, interactive: false,
      style: { ...GLATKO, weight: IZABRANA.weight, fill: false, opacity: 0 },
      onEachFeature: (f, sloj) => { obrisi[f.properties.iso3] = sloj },
    }).addTo(mapa)

    const slojTacaka = L.layerGroup().addTo(mapa)
    sl.current = { drzave, srafure, obrisi, slojDrzava, slojTacaka, rendereri, granice }
    return () => {
      mapa.off(dogadjaji)
      for (const s of [slojDrzava, slojSrafure, slojHovera, slojIzabrane, slojTacaka]) s.remove()
      for (const r of Object.values(rendereri)) r.remove()
      sl.current = null
    }
  }, [mapa, granice])

  // --- Boje i tooltipovi: samo setStyle (CSS prelaz .5 s u App.css), bez ponovnog crtanja ---
  useEffect(() => {
    const s = sl.current
    if (!s) return
    const ivica = cssBoja('--mapa-ivica')
    const susjed = cssBoja('--mapa-susjed')
    const ucitavanje = cssBoja('--mapa-neutralno')
    const ivicaBezPodatka = cssBoja('--mapa-bez-podatka-ivica')
    s.slojDrzava.eachLayer((sloj) => {
      if (!sloj.feature.properties.iso3) sloj.setStyle({ fillColor: susjed, color: susjed })
    })
    for (const [iso3, sloj] of Object.entries(s.drzave)) {
      const d = prikazano?.drzave[iso3]
      const bezPodatka = Boolean(prikazano) && !d?.boja
      const providnost = izabranaDrzava && iso3 !== izabranaDrzava ? IZBLIJEDJELO : 1
      sloj.setStyle({
        fillColor: d?.boja ? cssBoja(d.boja) : ucitavanje,
        fillOpacity: providnost,
        color: ivica,
      })
      sloj.setTooltipContent(d?.tooltip
        ?? `<strong>${nazivIzGranica(sloj.feature)}</strong>${prikazano ? '<br>nema podatka' : ''}`)
      s.srafure[iso3]?.setStyle({
        color: ivicaBezPodatka,
        opacity: bezPodatka ? providnost : 0,
        fillOpacity: bezPodatka ? providnost : 0,
      })
    }
  }, [prikazano, izabranaDrzava, tema, mapa, granice])

  // --- Izabrana država: tirkizni obris (sjaj u CSS-u, klasa .izabrana), u svom sloju ---
  useEffect(() => {
    const s = sl.current
    if (!s) return
    const boja = cssBoja(IZABRANA.boja)
    for (const [iso3, obris] of Object.entries(s.obrisi)) {
      const izabrana = iso3 === izabranaDrzava
      obris.setStyle({ color: boja, opacity: izabrana ? 1 : 0 })
      obris.getElement()?.classList.toggle('izabrana', izabrana)
    }
  }, [izabranaDrzava, tema, mapa, granice])

  // --- Kružići (vazduh u glavnim gradovima) ---
  useEffect(() => {
    const s = sl.current
    if (!s) return
    s.slojTacaka.clearLayers()
    for (const t of prikazano?.tacke ?? []) {
      L.circleMarker([t.lat, t.lon], {
        renderer: s.rendereri.tacke, pane: PANE.tacke.ime, radius: POLUPRECNIK_TACKE,
        fillColor: t.boja ? cssBoja(t.boja) : cssBoja('--mapa-bez-podatka'), fillOpacity: 1,
        color: t.boja ? cssBoja('--mapa-tacka-ivica') : cssBoja('--mapa-bez-podatka-ivica'),
        weight: 1.5, dashArray: t.boja ? null : '3 2',
      })
        .bindTooltip(t.tooltip, { sticky: true, className: 'mapa-tooltip' })
        .on('click', () => {
          naKlikRef.current(t.iso3)
          const sloj = s.drzave[t.iso3]
          if (!sloj) return
          pomak.current = null
          autoPogled.current = null
          idiNa(mapa, uOkviru(sloj.getBounds()), { padding: RAZMAK_ZUMA, maxZoom: NAJVECI_ZUM_DRZAVE }, razmak.current)
        })
        .addTo(s.slojTacaka)
    }
  }, [prikazano, tema, mapa, granice])

  // Zatvaranje panela (država više nije izabrana) vraća početni pogled; ne i kad izbor poništi dugme za pogled,
  // jer ono samo bira kuda mapa ide
  const prethodna = useRef(izabranaDrzava)
  const pogledIzDugmeta = useRef(false)
  useEffect(() => {
    if (prethodna.current && !izabranaDrzava && !pogledIzDugmeta.current) {
      pomak.current = null
      autoPogled.current = pocetniPogled()
      uklopljenoSaLegendom.current = legendaRef.current
      idiNa(mapa, pocetniPogled(), {}, razmak.current, legendaRef.current)
    }
    pogledIzDugmeta.current = false
    prethodna.current = izabranaDrzava
  }, [izabranaDrzava, mapa])

  // Pogodak u zagonetki: isti let kao klik na državu, zatim puls obrisa i listići (bez toga uz smanjen pokret)
  const izabranaRef = useRef(izabranaDrzava)
  useEffect(() => {
    izabranaRef.current = izabranaDrzava
  })
  const [rasprsivanje, setRasprsivanje] = useState(null)
  useEffect(() => {
    const s = sl.current
    const sloj = proslava && s?.drzave[proslava.iso3]
    if (!sloj || !mapa) return
    pomak.current = null
    autoPogled.current = null
    const okvir = glavniOkvir(sloj)
    idiNa(mapa, uOkviru(okvir), { padding: RAZMAK_ZUMA, maxZoom: NAJVECI_ZUM_DRZAVE }, razmak.current)
    if (bezPokreta()) return
    const obris = s.obrisi[proslava.iso3]
    let kraj
    const pocetak = setTimeout(() => {
      obris?.setStyle({ color: cssBoja(IZABRANA.boja), opacity: 1 })
      obris?.getElement()?.classList.add('puls')
      const t = mapa.latLngToContainerPoint(okvir.getCenter())
      setRasprsivanje({ x: t.x, y: t.y, id: proslava.id })
      kraj = setTimeout(() => {
        obris?.getElement()?.classList.remove('puls')
        if (proslava.iso3 !== izabranaRef.current) obris?.setStyle({ opacity: 0 })
        setRasprsivanje(null)
      }, TRAJANJE_SLAVLJA_MS)
    }, TRAJANJE_LETA * 1000) // čim let stigne: puls i listovi zajedno
    return () => {
      clearTimeout(pocetak)
      clearTimeout(kraj)
      obris?.getElement()?.classList.remove('puls')
    }
  }, [proslava, mapa])

  // Telefon: donji list zagonetke se pojavio (posle mape). Početni pogled se ponovo namjesti tako da jug Evrope
  // ne bude ispod lista (bez animacije, odmah posle iscrtavanja lista). Ako je država već izabrana (npr. došlo se
  // preko „Traži na sajtu" sa ?drzava=ITA), mapa se pomjeri (bez zuma) da ta država bude u vidljivom dijelu.
  useEffect(() => {
    if (!mapa || !donjiList || !granice) return
    const okvir = requestAnimationFrame(() => {
      pomak.current = null
      const list = document.querySelector('.lz-list')
      const dolje = pokrivenoListom(mapa.getContainer().getBoundingClientRect(), list?.getBoundingClientRect())
      mapa.fitBounds(pocetniPogled(), { paddingTopLeft: [8, 8], paddingBottomRight: [8, 8 + dolje], animate: false })
      const sloj = izabranaRef.current && sl.current?.drzave[izabranaRef.current]
      if (sloj) {
        const pomjeraj = pomakDoVidljivog(mapa, uOkviru(sloj.getBounds()), dolje)
        if (pomjeraj) mapa.panBy(pomjeraj, { animate: false })
      }
    })
    return () => cancelAnimationFrame(okvir)
  }, [donjiList, mapa, granice])

  // „Cijela Evropa" poništava izbor; „Zapadni Balkan" zadržava državu iz regiona (pogledMape.js)
  const naPogled = (pogled, okvir) => {
    const ostaje = izborPoslePogleda(pogled, izabranaDrzava)
    if (ostaje !== izabranaDrzava) {
      pogledIzDugmeta.current = true
      naKlikRef.current(ostaje)
    }
    leti(okvir)
  }

  // Kartica zagonetke se otvorila ili skupila: mapa se glatko pomjeri (~0,6 s), isti zum. Pri otvaranju samo
  // onoliko koliko treba da ništa od Evrope što se vidjelo lijevo ne završi ispod kartice (Cijela Evropa na
  // 1536×864: 120 px); pri skupljanju se vrati za isto. Uz smanjen pokret odmah, bez animacije.
  useEffect(() => {
    const prije = razmak.current
    razmak.current = lijeviRazmak
    if (!mapa || prije === lijeviRazmak) return
    const kako = bezPokreta() ? { animate: false } : { animate: true, duration: TRAJANJE_LETA }
    const x = (lon) => mapa.latLngToContainerPoint([EVROPA.getCenter().lat, lon]).x
    if (lijeviRazmak > prije) {
      const px = pomakZaKarticu(x(EVROPA.getWest()), lijeviRazmak)
      pomak.current = px
      if (px) mapa.panBy([-px, 0], kako)
      return
    }
    let px = pomak.current
    if (px === null) {
      // kartica je bila otvorena od učitavanja (ili posle novog pogleda): Evropa se vrati na sredinu ako staje
      const lijevo = x(EVROPA.getWest())
      const sirina = x(EVROPA.getEast()) - lijevo
      const mapaSirina = mapa.getSize().x
      px = sirina < mapaSirina ? Math.max(0, Math.round(lijevo - (mapaSirina - sirina) / 2)) : 0
    }
    pomak.current = null
    if (px) mapa.panBy([px, 0], kako)
  }, [lijeviRazmak, mapa])

  // Legenda se pojavila ili promijenila visinu (drugi pokazatelj, učitani podaci): pogled koji je mapa sama
  // namjestila se ponovo uklopi iznad legende. Prvi put (odmah posle učitavanja) bez animacije.
  useEffect(() => {
    legendaRef.current = visinaLegende
    if (!mapa || !autoPogled.current || Math.abs(visinaLegende - uklopljenoSaLegendom.current) < 6) return
    const prvi = uklopljenoSaLegendom.current === 0
    uklopljenoSaLegendom.current = visinaLegende
    pomak.current = null
    idiNa(mapa, autoPogled.current, { odmah: prvi }, razmak.current, visinaLegende)
  }, [visinaLegende, mapa])

  // Zum (+/−) desno, ispod dugmadi za pogled: gore lijevo je kartica zagonetke
  const [zum, setZum] = useState(null)
  useEffect(() => {
    if (!mapa) return
    const naZum = () => setZum(mapa.getZoom())
    naZum()
    mapa.on('zoomend', naZum)
    return () => mapa.off('zoomend', naZum)
  }, [mapa])

  // Kartica zagonetke ne smije preći legendu: --vrh-legende je gornja ivica legende (px od vrha mape).
  // Ista mjera daje visinu koju legenda pokriva odozdo (za uklapanje pogleda, vidi idiNa).
  const okvirRef = useRef(null)
  useEffect(() => {
    const okvir = okvirRef.current
    if (!okvir) return
    let legenda = null
    const izmjeri = () => {
      const vrh = legenda && getComputedStyle(legenda).position === 'absolute' ? legenda.offsetTop : okvir.clientHeight
      okvir.style.setProperty('--vrh-legende', `${vrh}px`)
      setVisinaLegende(Math.max(0, okvir.clientHeight - vrh))
    }
    const ro = new ResizeObserver(izmjeri)
    ro.observe(okvir)
    const pratiLegendu = () => {
      if (legenda) ro.unobserve(legenda)
      legenda = okvir.querySelector(':scope > .legenda-kartica')
      if (legenda) ro.observe(legenda)
      izmjeri()
    }
    const mo = new MutationObserver(pratiLegendu)
    mo.observe(okvir, { childList: true })
    pratiLegendu()
    return () => {
      ro.disconnect()
      mo.disconnect()
    }
  }, [])

  const kartica = izabranaDrzava ? prikazano?.drzave[izabranaDrzava]?.kartica : null

  return (
    <div className="mapa-okvir" ref={okvirRef}>
      {/* Uzorak šrafure za države bez podatka; boje iz CSS promjenljivih, pa prati temu */}
      <svg className="mapa-uzorci" aria-hidden="true" focusable="false">
        <defs>
          <pattern id="srafura-mape" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <rect width="7" height="7" className="srafura-pozadina" />
            <line x1="0" y1="0" x2="0" y2="7" className="srafura-linija" />
          </pattern>
        </defs>
      </svg>

      <div className="mapa-povrsina">
      <MapContainer
        ref={setMapa}
        bounds={pocetniPogled()}
        boundsOptions={{ paddingTopLeft: [8 + lijeviRazmak, 8], paddingBottomRight: [8, 8] }}
        zoomControl={false}
        zoomSnap={0.25}
        minZoom={2.5}
        maxZoom={7}
        scrollWheelZoom={false}
        dragging={!NA_DODIR}
        touchZoom
        className="mapa"
        attributionControl
      />
      <AtribucijaGranica mapa={mapa} />

      <div className="dugmad-mape">
        <div className="dugmad-pogleda" role="group" aria-label="Pogled na mapi">
          <button type="button" className="dugme-mapa" onClick={() => naPogled('evropa', EVROPA)}>
            <Maximize2 size={15} strokeWidth={2} aria-hidden="true" /> Cijela Evropa
          </button>
          <button type="button" className="dugme-mapa" onClick={() => naPogled('balkan', ZAPADNI_BALKAN)}>
            <Scan size={15} strokeWidth={2} aria-hidden="true" /> Zapadni Balkan
          </button>
        </div>
        <div className="zum-mape" role="group" aria-label="Zum">
          <button type="button" className="dugme-mapa dugme-zum" aria-label="Uvećaj" title="Uvećaj"
            disabled={!mapa || zum >= mapa.getMaxZoom()}
            onClick={() => { autoPogled.current = null; mapa?.zoomIn(1, { animate: !bezPokreta() }) }}>
            <Plus size={16} strokeWidth={2} aria-hidden="true" />
          </button>
          <button type="button" className="dugme-mapa dugme-zum" aria-label="Umanji" title="Umanji"
            disabled={!mapa || zum <= mapa.getMinZoom()}
            onClick={() => { autoPogled.current = null; mapa?.zoomOut(1, { animate: !bezPokreta() }) }}>
            <Minus size={16} strokeWidth={2} aria-hidden="true" />
          </button>
        </div>
      </div>

      {ucitavaNovo && <span className="mapa-ucitava" role="status">Učitavam…</span>}

      {rasprsivanje && (
        <div key={rasprsivanje.id} className="rasprsivanje" style={{ left: rasprsivanje.x, top: rasprsivanje.y }} aria-hidden="true">
          {LISTICI_SLAVLJA.map((l, i) => (
            <Leaf key={i} size={l.velicina} strokeWidth={1.5} className="listic-slavlja"
              style={{ '--dx': `${l.dx}px`, '--dy': `${l.dy}px`, '--pad': `${l.pad}px`, '--okret': `${l.okret}deg`,
                '--pola': `${-l.velicina / 2}px`, animationDelay: `${(i % 4) * 20}ms` }} />
          ))}
        </div>
      )}

      {kartica && (
        <div className="kratka-kartica" aria-live="polite">
          <div className="kratka-kartica-tekst">
            <strong>{kartica.naziv}{kartica.vrijednost && <> · <span className="kratka-vrijednost">{kartica.vrijednost}</span></>}</strong>
            {kartica.opis && <span className={`kratka-opis ${KLASA_OPISA[kartica.ocjena] ?? 'sporedno'}`}>{kartica.opis}</span>}
          </div>
          <button type="button" className="dugme dugme-glavno" onClick={naDetalje}>Detalji</button>
        </div>
      )}

      {!prikazano && (
        <div className="mapa-ucitavanje" role="status">
          <span className="skeleton skeleton-mapa" aria-hidden="true" />
          <span>Učitavam podatke…</span>
        </div>
      )}
      </div>
      {children}
      {/* Kartica zagonetke je van sloja mape (.mapa-povrsina), u istom sloju kao legenda i iznad nje: lista
          prijedloga pri upisu države ide preko legende, a sama kartica legendu ne prelazi (--vrh-legende) */}
      {preko}
    </div>
  )
}

// Atribucija granica (ranije je davao sloj GeoJSON iz react-leaflet-a)
function AtribucijaGranica({ mapa }) {
  useEffect(() => {
    if (!mapa) return
    mapa.attributionControl.addAttribution('Granice: Natural Earth')
    return () => mapa.attributionControl.removeAttribution('Granice: Natural Earth')
  }, [mapa])
  return null
}
