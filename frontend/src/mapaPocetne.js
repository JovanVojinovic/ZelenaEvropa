// Mapa na početnoj strani (D5): isti GeoJSON kao velika mapa, ali bez Leaflet-a – projekcija u SVG putanje,
// pojednostavljena (izbačene tačke bliže od 1,4 jedinice, oko 1 px na ekranu), samo naše države (41), bez udaljenih ostrva.
// Bez Reacta, da se može testirati.

const SIRINA = 600 // širina viewBox-a; visina slijedi iz okvira Evrope
const NAJMANJI_RAZMAK = 1.4 // tačke bliže od ovoga (u jedinicama viewBox-a) se izbacuju
// Okvir Evrope (centar poligona mora biti unutra): izbacuje Svalbard i Jan Majen (centar sjeverno od 70,5°),
// Kanarska ostrva, Azore, Madeiru, Francusku Gvajanu…; kopno Norveške (centar ~65°) ostaje
const OKVIR = { zapad: -25, istok: 50, jug: 34, sjever: 70.5 }
// Crna Gora se boji posljednja (D5)
export const POSLJEDNJA = 'MNE'

const rad = (s) => (s * Math.PI) / 180
const merkator = (lat) => Math.log(Math.tan(Math.PI / 4 + rad(lat) / 2))

function poligoni(geometrija) {
  if (geometrija.type === 'Polygon') return [geometrija.coordinates]
  if (geometrija.type === 'MultiPolygon') return geometrija.coordinates
  return []
}

function centarOkvira(prsten) {
  let [minX, minY, maxX, maxY] = [Infinity, Infinity, -Infinity, -Infinity]
  for (const [x, y] of prsten) {
    minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y)
  }
  return [(minX + maxX) / 2, (minY + maxY) / 2]
}

const uOkviru = ([lon, lat]) => lon >= OKVIR.zapad && lon <= OKVIR.istok && lat >= OKVIR.jug && lat <= OKVIR.sjever

// Površina prstena (shoelace), u projektovanim koordinatama
function povrsina(tacke) {
  let p = 0
  for (let i = 0, j = tacke.length - 1; i < tacke.length; j = i++) p += (tacke[j][0] + tacke[i][0]) * (tacke[j][1] - tacke[i][1])
  return Math.abs(p / 2)
}

// Izbaci tačke bliže od `razmak` prethodnoj zadržanoj (posljednja tačka prstena ostaje)
function pojednostavi(tacke, razmak) {
  const zadrzane = [tacke[0]]
  for (let i = 1; i < tacke.length; i += 1) {
    const [px, py] = zadrzane[zadrzane.length - 1]
    const [x, y] = tacke[i]
    if (Math.hypot(x - px, y - py) >= razmak || i === tacke.length - 1) zadrzane.push(tacke[i])
  }
  return zadrzane
}

const putanjaPrstena = (t) => `M${t.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L')}Z`

/**
 * geojson: FeatureCollection sa properties.iso3 (null za susjede, koji se ne crtaju).
 * Vraća { sirina, visina, drzave: [{ iso3, d, centar: [x, y], okvir: {x, y, w, h} }] },
 * poređane po redosljedu bojenja: od zapada ka istoku po centru najvećeg dijela države, Crna Gora posljednja.
 */
export function pripremiMapu(geojson) {
  // 1) Naše države, samo dijelovi čiji je centar u okviru Evrope
  const sirove = []
  for (const f of geojson.features) {
    const iso3 = f.properties?.iso3
    if (!iso3 || !f.geometry) continue
    const dijelovi = poligoni(f.geometry).filter((p) => uOkviru(centarOkvira(p[0])))
    if (dijelovi.length) sirove.push({ iso3, dijelovi })
  }

  // 2) Okvir svih zadržanih tačaka, u Merkatorovoj projekciji
  let [minLon, maxLon, minY, maxY] = [Infinity, -Infinity, Infinity, -Infinity]
  for (const { dijelovi } of sirove) {
    for (const [lon, lat] of dijelovi.flatMap((p) => p[0])) {
      const y = merkator(lat)
      minLon = Math.min(minLon, lon); maxLon = Math.max(maxLon, lon); minY = Math.min(minY, y); maxY = Math.max(maxY, y)
    }
  }
  const k = SIRINA / rad(maxLon - minLon)
  const visina = Math.ceil((maxY - minY) * k)
  const projektuj = ([lon, lat]) => [rad(lon - minLon) * k, (maxY - merkator(lat)) * k]

  // 3) Putanje (pojednostavljene), centar i okvir najvećeg dijela
  const drzave = sirove.map(({ iso3, dijelovi }) => {
    let najveci = null
    const putanje = []
    for (const poligon of dijelovi) {
      poligon.forEach((prsten, i) => {
        const tacke = pojednostavi(prsten.map(projektuj), NAJMANJI_RAZMAK)
        if (tacke.length < 4) return // premali dio (npr. sitno ostrvo) se ne crta
        putanje.push(putanjaPrstena(tacke))
        const p = i === 0 ? povrsina(tacke) : 0
        if (i === 0 && (!najveci || p > najveci.p)) najveci = { p, tacke }
      })
    }
    // Vrlo mala država (npr. Malta): bez pojednostavljivanja, da se vidi
    if (!najveci) {
      const tacke = dijelovi[0][0].map(projektuj)
      putanje.push(putanjaPrstena(tacke))
      najveci = { p: povrsina(tacke), tacke }
    }
    const xs = najveci.tacke.map((t) => t[0])
    const ys = najveci.tacke.map((t) => t[1])
    const okvir = { x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) }
    return { iso3, d: putanje.join(''), centar: [okvir.x + okvir.w / 2, okvir.y + okvir.h / 2], okvir }
  })

  return { sirina: SIRINA, visina, drzave: redosljedBojenja(drzave) }
}

// Od zapada ka istoku po centru; Crna Gora uvijek posljednja
export function redosljedBojenja(drzave) {
  const ostale = drzave.filter((d) => d.iso3 !== POSLJEDNJA).sort((a, b) => a.centar[0] - b.centar[0])
  const posljednja = drzave.filter((d) => d.iso3 === POSLJEDNJA)
  return [...ostale, ...posljednja]
}
