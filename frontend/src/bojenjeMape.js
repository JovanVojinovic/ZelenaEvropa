// Priprema bojenja mape: za svaku državu boja (ime CSS promjenljive; null = nema podatka) i tekst tooltipa.
// Mapa ne zna da li boji pokazatelj ili „Put do 2030", samo crta ono što dobije.
import { formatirajBroj, intervalSata, kadaJe, klasaZa, nazivDana } from './formati'
import { BOJE_AQI, NAPOMENA_KASNJENJA_KRATKO, STATUSI_PUTA, VRSTE_CILJA } from './tekstovi'

// Države bez podatka: boja null (isprekidano) i tooltip sa našim nazivom
function bezPodatka(nazivi) {
  const drzave = {}
  for (const [iso3, naziv] of Object.entries(nazivi)) {
    drzave[iso3] = { boja: null, tooltip: `<strong>${naziv}</strong><br>nema podatka` }
  }
  return drzave
}

// nazivi: { iso3: naziv } za svih 40 država (iz /api/drzave)
export function bojenjePokazatelja(podaci, nazivi = {}) {
  const { pokazatelj, prosjek_eu: eu, vrijednosti } = podaci
  const drzave = bezPodatka(nazivi)
  for (const v of vrijednosti) {
    const klasa = klasaZa(v.vrijednost, eu?.vrijednost, pokazatelj.vece_je_bolje)
    drzave[v.iso3] = {
      boja: klasa ? klasa.boja : '--mapa-k3',
      tooltip: `<strong>${v.naziv}</strong><br>${formatirajBroj(v.vrijednost, pokazatelj.jedinica)} (${v.godina})`
        + `<br>rang ${v.rang} od ${vrijednosti.length}`,
    }
  }
  return { kljuc: `pokazatelj-${pokazatelj.kod}`, drzave }
}

export function bojenjePuta(put, nazivi = {}) {
  const drzave = bezPodatka(nazivi)
  for (const d of put.drzave) {
    const s = STATUSI_PUTA[d.status] ?? STATUSI_PUTA.nema_podatka
    const vrijednost = d.posljednja_vrijednost !== null
      ? `<br>${formatirajBroj(d.posljednja_vrijednost, '%')} (${d.posljednja_godina})`
      : ''
    const vrsta = VRSTE_CILJA[d.vrsta_cilja]?.kratko
    const cilj = d.cilj !== null ? `<br>cilj ${formatirajBroj(d.cilj, '%')}${vrsta ? ` (${vrsta})` : ''}` : ''
    drzave[d.iso3] = { boja: s.boja, tooltip: `<strong>${d.naziv}</strong><br>${s.naziv}${vrijednost}${cilj}` }
  }
  return { kljuc: 'put-do-2030', drzave }
}

// ---------- Režim „Sada" ----------

// Struja (udio OIE ili intenzitet): ista divergentna skala prema prosjeku EU kao u godišnjem režimu.
// Država koja kasni boji se prema posljednjim potpunim podacima, uz napomenu u tooltipu.
export function bojenjeSada(podaci, nazivi = {}) {
  const { pokazatelj, prosjek_eu: eu, vrijednosti, razlozi_bez_podatka: razlozi = [] } = podaci
  const prosjek = eu ? (pokazatelj.kod === 'oie' ? eu.udio_oie : eu.intenzitet) : null
  const drzave = bezPodatka(nazivi)
  // Zašto država nema podatke (npr. „ENTSO-E ne objavljuje proizvodnju struje za Maltu.")
  for (const r of razlozi) {
    drzave[r.iso3] = {
      boja: null,
      tooltip: `<strong>${r.naziv}</strong><br>nema podatka<br><span class="tooltip-sporedno">${r.razlog}</span>`,
    }
  }
  for (const v of vrijednosti) {
    const klasa = klasaZa(v.vrijednost, prosjek, pokazatelj.vece_je_bolje)
    const kada = v.kasni
      ? `<br>posljednji potpuni podaci: ${kadaJe(v.vrijeme, v.vremenska_zona)}`
        + `<br><span class="tooltip-sporedno">${NAPOMENA_KASNJENJA_KRATKO}</span>`
      : `<br>${nazivDana(v.vrijeme, v.vremenska_zona)} ${intervalSata(v.vrijeme, v.vremenska_zona)} (lokalno)`
    drzave[v.iso3] = {
      boja: klasa ? klasa.boja : '--mapa-k3',
      tooltip: `<strong>${v.naziv}</strong><br>${formatirajBroj(v.vrijednost, pokazatelj.jedinica)}${kada}`
        + (v.napomena ? `<br><span class="tooltip-sporedno">${v.napomena}</span>` : ''),
    }
  }
  return { kljuc: `sada-${pokazatelj.kod}`, drzave }
}

// Vazduh: države neutralne (klik i dalje radi), kružić na glavnom gradu u boji kategorije
export function bojenjeVazduha(podaci, nazivi = {}) {
  const drzave = {}
  for (const [iso3, naziv] of Object.entries(nazivi)) {
    drzave[iso3] = { boja: '--mapa-neutralno', tooltip: `<strong>${naziv}</strong><br>nema podatka o vazduhu` }
  }
  const tacke = podaci.tacke.map((t) => {
    const v = t.vazduh
    const ima = v && v.european_aqi !== null
    const opis = ima
      ? `${v.naziv_kategorije} (indeks ${formatirajBroj(Math.round(v.european_aqi))})<br>PM2.5: ${formatirajBroj(v.pm2_5, 'µg/m³')}`
      : 'nema podatka'
    const tooltip = `<strong>${t.drzava}</strong> · ${t.grad}<br>${opis}`
    drzave[t.iso3] = { boja: '--mapa-neutralno', tooltip }
    return { iso3: t.iso3, lat: t.lat, lon: t.lon, boja: ima ? BOJE_AQI[v.kategorija] : null, tooltip }
  })
  return { kljuc: 'sada-vazduh', drzave, tacke }
}
