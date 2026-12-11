// Priprema bojenja mape: za svaku državu boja (ime CSS promjenljive; null = nema podatka) i tekst tooltipa.
// Mapa ne zna da li boji pokazatelj ili „Put do 2030", samo crta ono što dobije.
import {
  OZNAKA_ZONE_MAPE, ZONA_MAPE, formatirajBroj, formatirajProcenat, godinaTxt, jeUdio, tekstPremaEuUdio, intervalSata, kadaJe, klasaZa,
  nazivDana, ocjenaPremaEu, odDrzava,
} from './formati.js'
import { BOJE_AQI, STATUSI_PUTA, VRSTE_CILJA, tekstGlavnogZagadjivaca } from './tekstovi.js'

// Države bez podatka: boja null (šrafura i isprekidana ivica), tooltip sa našim nazivom i kartica za telefon
function bezPodatka(nazivi) {
  const drzave = {}
  for (const [iso3, naziv] of Object.entries(nazivi)) {
    drzave[iso3] = {
      boja: null, tooltip: `<strong>${naziv}</strong><br>nema podatka`, kartica: { naziv, vrijednost: 'nema podatka' },
    }
  }
  return drzave
}

// Država bez podatka sa razlogom (npr. „Eurostat ne objavljuje podatke za UK od 2020.")
function dodajRazloge(drzave, razlozi = []) {
  for (const r of razlozi) {
    drzave[r.iso3] = {
      boja: null,
      tooltip: `<strong>${r.naziv}</strong><br>nema podatka<br><span class="tooltip-sporedno">${r.razlog}</span>`,
      // kartica: „nema podatka" na mjestu vrijednosti, razlog ispod (nikad 0 % ili prazno)
      kartica: { naziv: r.naziv, vrijednost: 'nema podatka', opis: r.razlog },
    }
  }
}

// Kratka kartica na telefonu: ime, vrijednost i razlika prema EU (isti prag ±10 % kao boje i panel)
export function karticaPremaEu(naziv, vrijednost, jedinica, prosjekEu, veceJeBolje) {
  const kartica = { naziv, vrijednost: formatirajBroj(vrijednost, jedinica) }
  if (!prosjekEu) return { ...kartica, opis: 'nema prosjeka EU' }
  const razlika = ((vrijednost - prosjekEu) / Math.abs(prosjekEu)) * 100
  const ocjena = ocjenaPremaEu(vrijednost, prosjekEu, veceJeBolje)
  // udio: obje vrijednosti („EU 26,2 % · bolje"), bez procenta od procenta
  if (jeUdio(jedinica)) return { ...kartica, opis: tekstPremaEuUdio(prosjekEu, ocjena), ocjena }
  const iznos = formatirajProcenat(Math.abs(razlika)).replace('+', '')
  const smjer = razlika === 0 ? 'jednako prosjeku EU' : `${iznos} ${razlika > 0 ? 'iznad' : 'ispod'} prosjeka EU`
  const rijec = { bolje: 'bolje', blizu: 'blizu prosjeka', losije: 'lošije' }[ocjena]
  return { ...kartica, opis: `${smjer} · ${rijec}`, ocjena }
}

// nazivi: { iso3: naziv } za sve naše države, 41 (iz /api/drzave)
export function bojenjePokazatelja(podaci, nazivi = {}) {
  const { pokazatelj, prosjek_eu: eu, vrijednosti, razlozi_bez_podatka: razlozi } = podaci
  const drzave = bezPodatka(nazivi)
  dodajRazloge(drzave, razlozi)
  for (const v of vrijednosti) {
    const klasa = klasaZa(v.vrijednost, eu?.vrijednost, pokazatelj.vece_je_bolje)
    drzave[v.iso3] = {
      boja: klasa ? klasa.boja : '--mapa-k3',
      tooltip: `<strong>${v.naziv}</strong><br>${formatirajBroj(v.vrijednost, pokazatelj.jedinica)} (${godinaTxt(v.godina)})`
        + `<br>rang ${v.rang}. ${odDrzava(vrijednosti.length)}`,
      kartica: karticaPremaEu(v.naziv, v.vrijednost, pokazatelj.jedinica, eu?.vrijednost, pokazatelj.vece_je_bolje),
    }
  }
  return { kljuc: `pokazatelj-${pokazatelj.kod}`, drzave }
}

export function bojenjePuta(put, nazivi = {}) {
  const drzave = bezPodatka(nazivi)
  for (const d of put.drzave) {
    const s = STATUSI_PUTA[d.status] ?? STATUSI_PUTA.nema_podatka
    const vrijednost = d.posljednja_vrijednost !== null
      ? `<br>${formatirajBroj(d.posljednja_vrijednost, '%')} (${godinaTxt(d.posljednja_godina)})`
      : ''
    const vrsta = VRSTE_CILJA[d.vrsta_cilja]?.kratko
    const cilj = d.cilj !== null ? `<br>cilj ${formatirajBroj(d.cilj, '%')}${vrsta ? ` (${vrsta})` : ''}` : ''
    // kartica: status prema cilju za 2030 (ne razlika prema EU); bez podatka: status i objašnjenje
    const kartica = s.boja === null
      ? { naziv: d.naziv, vrijednost: s.naziv, opis: s.opis }
      : {
          naziv: d.naziv,
          vrijednost: d.posljednja_vrijednost !== null ? `${formatirajBroj(d.posljednja_vrijednost, '%')} OIE` : null,
          opis: d.cilj !== null ? `${s.naziv} · cilj ${formatirajBroj(d.cilj, '%')}` : s.naziv,
          ocjena: { bolje: 'bolje', losije: 'losije' }[s.ton] ?? null,
        }
    drzave[d.iso3] = {
      boja: s.boja,
      tooltip: `<strong>${d.naziv}</strong><br>${s.naziv}${vrijednost}${cilj}`,
      kartica,
    }
  }
  return { kljuc: 'put-do-2030', drzave }
}

// ---------- Režim „Sada" ----------

// Struja (udio OIE ili intenzitet): ista divergentna skala prema prosjeku EU kao u godišnjem režimu.
// Svaka država se poredi sa prosjekom EU iz sata kome pripada njen podatak (v.prosjek_eu); ako za taj sat
// prosjeka nema, backend daje najbliži raspoloživi (isti_sat = false), a tooltip kaže iz kog je sata.
// Država sa starijim podatkom (posljednji sat završen prije više od 3 h) boji se prema posljednjim potpunim
// podacima, uz napomenu u tooltipu.
export function bojenjeSada(podaci, nazivi = {}) {
  const { pokazatelj, vrijednosti, razlozi_bez_podatka: razlozi = [] } = podaci
  const drzave = bezPodatka(nazivi)
  // Zašto država nema podatke (npr. „ENTSO-E ne objavljuje proizvodnju struje za Maltu.")
  dodajRazloge(drzave, razlozi)
  for (const v of vrijednosti) {
    const eu = v.prosjek_eu
    const prosjek = eu ? (pokazatelj.kod === 'oie' ? eu.udio_oie : eu.intenzitet) : null
    const klasa = klasaZa(v.vrijednost, prosjek, pokazatelj.vece_je_bolje)
    const euDrugiSat = eu && !eu.isti_sat
      ? `<br><span class="tooltip-sporedno">prosjek EU za taj sat još ne postoji; poređeno sa prosjekom iz ${nazivDana(eu.vrijeme, ZONA_MAPE)} ${intervalSata(eu.vrijeme, ZONA_MAPE)}</span>`
      : ''
    const kada = v.stariji_podatak
      ? `<br>stariji podatak, posljednji potpuni sat: ${kadaJe(v.vrijeme, ZONA_MAPE)}`
        + (v.napomena_starijeg_podatka ? `<br><span class="tooltip-sporedno">${v.napomena_starijeg_podatka}</span>` : '')
      : `<br>${nazivDana(v.vrijeme, ZONA_MAPE)} ${intervalSata(v.vrijeme, ZONA_MAPE)} (${OZNAKA_ZONE_MAPE})`
    drzave[v.iso3] = {
      boja: klasa ? klasa.boja : '--mapa-k3',
      tooltip: `<strong>${v.naziv}</strong><br>${formatirajBroj(v.vrijednost, pokazatelj.jedinica)}${kada}`
        + euDrugiSat + (v.napomena ? `<br><span class="tooltip-sporedno">${v.napomena}</span>` : ''),
      kartica: karticaPremaEu(v.naziv, v.vrijednost, pokazatelj.jedinica, prosjek, pokazatelj.vece_je_bolje),
    }
  }
  return { kljuc: `sada-${pokazatelj.kod}`, drzave }
}

// Vazduh: države neutralne (klik i dalje radi), kružić na glavnom gradu u boji kategorije
export function bojenjeVazduha(podaci, nazivi = {}) {
  const drzave = {}
  for (const [iso3, naziv] of Object.entries(nazivi)) {
    drzave[iso3] = {
      boja: '--mapa-neutralno',
      tooltip: `<strong>${naziv}</strong><br>nema podatka o vazduhu`,
      kartica: { naziv, opis: 'nema podatka o vazduhu' },
    }
  }
  const tacke = podaci.tacke.map((t) => {
    const v = t.vazduh
    const ima = v && v.european_aqi !== null
    const glavni = ima ? tekstGlavnogZagadjivaca(v.glavni_zagadjivac) : null
    const opis = ima
      ? `${v.naziv_kategorije} (indeks ${formatirajBroj(Math.round(v.european_aqi))})<br>PM2.5: ${formatirajBroj(v.pm2_5, 'µg/m³')}`
        + (glavni ? `<br>${glavni}` : '')
      : 'nema podatka'
    const tooltip = `<strong>${t.drzava}</strong> · ${t.grad}<br>${opis}`
    drzave[t.iso3] = {
      boja: '--mapa-neutralno',
      tooltip,
      kartica: {
        naziv: t.drzava,
        vrijednost: ima ? v.naziv_kategorije : null,
        opis: ima ? `${t.grad} · PM2.5: ${formatirajBroj(v.pm2_5, 'µg/m³')} (procjena modela)` : `${t.grad} · nema podatka`,
      },
    }
    return { iso3: t.iso3, lat: t.lat, lon: t.lon, boja: ima ? BOJE_AQI[v.kategorija] : null, tooltip }
  })
  return { kljuc: 'sada-vazduh', drzave, tacke }
}
