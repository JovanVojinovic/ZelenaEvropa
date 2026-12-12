// Formatiranje brojeva i boje za mapu

const LOKAL = 'sr-Latn-ME'

// Broj decimala prema veličini broja (veliki brojevi bez decimala, mali sa dvije)
export function decimaleZa(vrijednost) {
  const aps = Math.abs(vrijednost)
  return aps >= 100 ? 0 : aps >= 10 ? 1 : 2
}

// Isti broj decimala za cijelu kolonu tabele (3,10 i 3,18, ne 3,1 i 3,18): prema medijani kolone, po istom
// pravilu kao decimaleZa (medijana ≥ 100: bez decimala, ≥ 10: jedna, inače dvije)
export function decimaleZaKolonu(vrijednosti) {
  const brojevi = vrijednosti.filter((v) => v !== null && v !== undefined).map(Math.abs).sort((a, b) => a - b)
  if (!brojevi.length) return 0
  const m = brojevi.length % 2 ? brojevi[(brojevi.length - 1) / 2]
    : (brojevi[brojevi.length / 2 - 1] + brojevi[brojevi.length / 2]) / 2
  return decimaleZa(m)
}

// Godina uvijek sa tačkom (redni broj): „2025."
export const godinaTxt = (g) => `${g}.`

// `decimale` se zadaje kad broj treba prikazati sa fiksnim brojem decimala (npr. tokom odbrojavanja)
// „od 41 države", „od 21 države", ali „od 11 država", „od 40 država" (broj na 1, osim 11, traži jedninu)
// „1 članica", „24 članice", „25 članica" (2–4 osim 12–14: članice; ostalo: članica)
export function brojClanica(n) {
  const d = n % 10
  const s = n % 100
  return `${n} ${d >= 2 && d <= 4 && !(s >= 12 && s <= 14) ? 'članice' : 'članica'}`
}

export function odDrzava(n) {
  return `od ${n} ${n % 10 === 1 && n % 100 !== 11 ? 'države' : 'država'}`
}

export function formatirajBroj(vrijednost, jedinica = '', decimale = null) {
  if (vrijednost === null || vrijednost === undefined) return 'nema podatka'
  const opcije = decimale === null
    ? { maximumFractionDigits: decimaleZa(vrijednost) }
    : { minimumFractionDigits: decimale, maximumFractionDigits: decimale }
  const tekst = vrijednost.toLocaleString(LOKAL, opcije)
  return jedinica ? `${tekst} ${jedinica}` : tekst
}

// Promjena ili razlika udjela (procentni poeni), prikazana kao „1,5 %" (bez skraćenice „p.p."); uz tekst se
// objašnjava da je to promjena samog udjela (npr. sa 20 % na 21,5 %). saZnakom dodaje + ispred pozitivnih
export function formatirajPp(v, saZnakom = false) {
  if (v === null || v === undefined) return 'nema podatka'
  const znak = saZnakom && v > 0 ? '+' : ''
  return `${znak}${v.toLocaleString(LOKAL, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`
}

// Udio (jedinica %): poređenje sa EU kao dvije vrijednosti, ne „51,9 % iznad EU" (procenat od procenta zbunjuje)
export const jeUdio = (jedinica) => jedinica === '%'

export function formatirajProcenat(p) {
  const znak = p > 0 ? '+' : ''
  return `${znak}${p.toLocaleString(LOKAL, { maximumFractionDigits: 1 })} %`
}

// Divergentna skala u odnosu na prosjek EU: plava = bolje, crvena = lošije, siva = blizu prosjeka.
// Svaki krak ide od tamnog (daleko od prosjeka) ka svijetlom (blizu prosjeka).
// `boja` je ime CSS promjenljive (index.css), da obje teme koriste isti izvor boja.
export const KLASE = [
  { kljuc: 'mnogo_bolje', naziv: 'mnogo bolje od prosjeka EU (više od 30 %)', boja: '--mapa-k1' },
  { kljuc: 'bolje', naziv: 'bolje od prosjeka EU (10–30 %)', boja: '--mapa-k2' },
  { kljuc: 'blizu', naziv: 'blizu prosjeka EU (±10 %)', boja: '--mapa-k3' },
  { kljuc: 'losije', naziv: 'lošije od prosjeka EU (10–30 %)', boja: '--mapa-k4' },
  { kljuc: 'mnogo_losije', naziv: 'mnogo lošije od prosjeka EU (više od 30 %)', boja: '--mapa-k5' },
]

// Opis klase za kompaktnu legendu na desktopu (title i aria-label kvadratića, E3): „bolje" znači ispod prosjeka EU
// kad je manje bolje (CO₂), a iznad kad je veće bolje (OIE)
export function opisKlase(kljuc, veceJeBolje) {
  const bolje = veceJeBolje ? 'iznad' : 'ispod'
  const losije = veceJeBolje ? 'ispod' : 'iznad'
  const opisi = {
    mnogo_bolje: `mnogo bolje: više od ${PRAG_MNOGO_EU} % ${bolje} prosjeka EU`,
    bolje: `bolje: ${PRAG_BLIZU_EU}–${PRAG_MNOGO_EU} % ${bolje} prosjeka EU`,
    blizu: `blizu prosjeka EU: ± ${PRAG_BLIZU_EU} %`,
    losije: `lošije: ${PRAG_BLIZU_EU}–${PRAG_MNOGO_EU} % ${losije} prosjeka EU`,
    mnogo_losije: `mnogo lošije: više od ${PRAG_MNOGO_EU} % ${losije} prosjeka EU`,
  }
  return opisi[kljuc]
}

// Za udio: stvarni raspon vrijednosti klase (npr. EU 25 %, veće je bolje: „bolje" = 27,5–32,5 %), umjesto
// „10–30 % iznad prosjeka", da se ne računa procenat od procenta. Granice su iste kao za boje (±10 %, ±30 %).
export function rasponKlase(kljuc, eu, veceJeBolje) {
  const b = (f) => formatirajBroj(eu * f, '', 1)
  const [g1, g2] = [1 + PRAG_BLIZU_EU / 100, 1 + PRAG_MNOGO_EU / 100]
  const [d1, d2] = [1 - PRAG_BLIZU_EU / 100, 1 - PRAG_MNOGO_EU / 100]
  const gore = { daleko: `više od ${b(g2)} %`, blizu: `${b(g1)}–${b(g2)} %` }
  const dolje = { daleko: `manje od ${b(d2)} %`, blizu: `${b(d2)}–${b(d1)} %` }
  const [bolje, losije] = veceJeBolje ? [gore, dolje] : [dolje, gore]
  return {
    mnogo_bolje: bolje.daleko, bolje: bolje.blizu, blizu: `${b(d1)}–${b(g1)} %`,
    losije: losije.blizu, mnogo_losije: losije.daleko,
  }[kljuc]
}

// Koliko je država bolja od prosjeka EU, u % (pozitivno = bolje, bez obzira na smjer pokazatelja)
export function prednostNadEu(vrijednost, prosjekEu, veceJeBolje) {
  if (!prosjekEu) return null
  const razlika = ((vrijednost - prosjekEu) / Math.abs(prosjekEu)) * 100
  return veceJeBolje ? razlika : -razlika
}

// Do ovoliko % razlike je „blizu prosjeka EU" (siva na mapi; u panelu i „Moj dan" ni bolje ni lošije).
// Isti prag je u backendu: backend/app/servisi/poredjenje.py, PRAG_BLIZU_EU_POSTO.
export const PRAG_BLIZU_EU = 10
// Preko ovoliko % razlike je „mnogo bolje" / „mnogo lošije" (tamnije boje na mapi)
export const PRAG_MNOGO_EU = 30

// Tekst čipa prema EU, npr. „66 % iznad EU · lošije" (čip u panelu i kartica-sažetak „Struja sada" u Moj dan).
// razlikaPosto: odstupanje od prosjeka EU u %; ocjena: 'bolje' | 'blizu' | 'losije' | null
const RIJECI_OCJENE = { bolje: 'bolje', blizu: 'blizu prosjeka', losije: 'lošije' }
// Za udjele: „EU 26,2 % · bolje" (vrijednost države stoji uz to, npr. velika brojka ili kartica)
export function tekstPremaEuUdio(prosjekEu, ocjena) {
  if (prosjekEu === null || prosjekEu === undefined) return 'nema prosjeka EU'
  const tekst = `EU ${formatirajBroj(prosjekEu, '%')}`
  return RIJECI_OCJENE[ocjena] ? `${tekst} · ${RIJECI_OCJENE[ocjena]}` : tekst
}

// satEu: sat prosjeka EU („23–24 h") kad poređenje nije iz istog sata (npr. „sada" je procjena) – tada piše
// „91,1 % iznad EU (EU 23–24 h) · lošije"
export function tekstPremaEu(razlikaPosto, ocjena, satEu = null) {
  if (razlikaPosto === null || razlikaPosto === undefined) return 'nema prosjeka EU'
  const iznos = formatirajProcenat(Math.abs(razlikaPosto)).replace('+', '')
  const osnova = razlikaPosto === 0 ? 'jednako prosjeku EU' : `${iznos} ${razlikaPosto > 0 ? 'iznad' : 'ispod'} EU`
  const tekst = satEu ? `${osnova} (EU ${satEu})` : osnova
  return RIJECI_OCJENE[ocjena] ? `${tekst} · ${RIJECI_OCJENE[ocjena]}` : tekst
}

// 'bolje' | 'blizu' | 'losije' prema prosjeku EU (null ako nema prosjeka)
export function ocjenaPremaEu(vrijednost, prosjekEu, veceJeBolje) {
  const p = prednostNadEu(vrijednost, prosjekEu, veceJeBolje)
  if (p === null) return null
  if (Math.abs(p) <= PRAG_BLIZU_EU) return 'blizu'
  return p > 0 ? 'bolje' : 'losije'
}

export function klasaZa(vrijednost, prosjekEu, veceJeBolje) {
  const p = prednostNadEu(vrijednost, prosjekEu, veceJeBolje)
  if (p === null) return null
  if (p > PRAG_MNOGO_EU) return KLASE[0]
  if (p > PRAG_BLIZU_EU) return KLASE[1]
  if (p >= -PRAG_BLIZU_EU) return KLASE[2]
  if (p >= -PRAG_MNOGO_EU) return KLASE[3]
  return KLASE[4]
}

// ---------- Vrijeme: u bazi i API-ju sve je u UTC; prikazuje se po lokalnom vremenu države ----------

// Srednjoevropsko vrijeme: za ono što nije vezano za jednu državu (prosjek EU, vrijeme ažuriranja na mapi)
export const ZONA_EU = 'Europe/Brussels'
// Mapa „Sada" (panel, oblačić, tabela, grafik, legenda): sva vremena po jednoj zoni, da se države mogu porediti
// (UK i Portugal su sat iza, Grčka i Finska sat ispred). „Moj dan" ostaje po vremenu izabrane države.
export const ZONA_MAPE = ZONA_EU
export const OZNAKA_ZONE_MAPE = 'srednjoevropsko vrijeme'
const SAT_MS = 3600 * 1000

function dijeloviVremena(datum, zona) {
  const dijelovi = new Intl.DateTimeFormat('en-CA', {
    timeZone: zona, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  }).formatToParts(datum)
  return Object.fromEntries(dijelovi.map((d) => [d.type, d.value]))
}

function kljucDana(datum, zona) {
  const d = dijeloviVremena(datum, zona)
  return `${d.year}-${d.month}-${d.day}`
}

// "13:00" po lokalnom vremenu zone
export function satMinut(iso, zona) {
  const d = dijeloviVremena(new Date(iso), zona)
  return `${d.hour}:${d.minute}`
}

// Lokalni sat u danu (0–23)
export function satUDanu(iso, zona) {
  return Number(dijeloviVremena(new Date(iso), zona).hour)
}

// "13:00–14:00" za sat koji počinje u `iso`
export function intervalSata(iso, zona) {
  return `${satMinut(iso, zona)}–${satMinut(new Date(new Date(iso).getTime() + SAT_MS), zona)}`
}

// Izmjereni sat sa stvarnim datumom, bez „danas/juče": "10. 12. · 23–24 h" (tačno i posle ponoći).
// Datum i sat se ne prelamaju iznutra (tvrdi razmak, spajač iza crtice): u uskoj pločici red se lomi samo iza „·".
const TVRDI = '\u00a0'
const SPOJ = '\u2060'
export function datumISat(iso, zona) {
  const d = dijeloviVremena(new Date(iso), zona)
  const kraj = new Date(new Date(iso).getTime() + SAT_MS).toISOString()
  const sati = intervalSati(iso, kraj, zona).replace('–', `–${SPOJ}`).replace(' h', `${TVRDI}h`)
  return `${Number(d.day)}.${TVRDI}${Number(d.month)}.${TVRDI}· ${sati}`
}

// "danas", "juče", "sjutra" ili "7. 12."
export function nazivDana(iso, zona) {
  const t = new Date(iso)
  const dan = kljucDana(t, zona)
  const sada = Date.now()
  if (dan === kljucDana(new Date(sada), zona)) return 'danas'
  if (dan === kljucDana(new Date(sada - 24 * SAT_MS), zona)) return 'juče'
  if (dan === kljucDana(new Date(sada + 24 * SAT_MS), zona)) return 'sjutra'
  const d = dijeloviVremena(t, zona)
  return `${Number(d.day)}. ${Number(d.month)}.`
}

// "danas u 13:00", "juče u 23:00", "7. 12. u 23:00"
export function kadaJe(iso, zona) {
  return `${nazivDana(iso, zona)} u ${satMinut(iso, zona)}`
}

// Skraćeni nazivi dana (ijekavica; Intl za sr-Latn daje ekavsko „sre")
const DANI = { Mon: 'pon', Tue: 'uto', Wed: 'sri', Thu: 'čet', Fri: 'pet', Sat: 'sub', Sun: 'ned' }

function danUSedmici(iso, zona) {
  return DANI[new Intl.DateTimeFormat('en-US', { timeZone: zona, weekday: 'short' }).format(new Date(iso))]
}

// Oznaka dana za tooltip grafika: "pon 8. 12."
export function oznakaDana(iso, zona) {
  const d = dijeloviVremena(new Date(iso), zona)
  return `${danUSedmici(iso, zona)} ${Number(d.day)}. ${Number(d.month)}.`
}

// Kratka oznaka dana za osu grafika: "pon 8."
export function kratkaOznakaDana(iso, zona) {
  return `${danUSedmici(iso, zona)} ${Number(dijeloviVremena(new Date(iso), zona).day)}.`
}

// Ključ lokalnog dana ("2026-12-08"), za grupisanje sati po danu
export function danZa(iso, zona) {
  return kljucDana(new Date(iso), zona)
}

const dvaMjesta = (h) => String(h).padStart(2, '0')

// "17 h"
export function satOznaka(iso, zona) {
  return `${dvaMjesta(satUDanu(iso, zona))} h`
}

// "15–21 h" (kraj u ponoć je "24 h")
// „Najbolji vazduh do kraja dana" se računa za ostatak dana (od tekućeg sata). Ako najbolji period pokriva sve te sate,
// nema smisla pisati „00–24 h" ili „15–24 h": vazduh je sličan. Vraća 'cijeli_dan' (od ponoći do ponoći),
// 'ostatak_dana' (od tekućeg sata do ponoći) ili null (pravi period u toku dana).
export function obuhvatNajboljeg(najbolji, sadaIso, zona) {
  if (!najbolji || Date.parse(najbolji.do) <= Date.parse(najbolji.od) || satUDanu(najbolji.do, zona) !== 0) return null
  if (satUDanu(najbolji.od, zona) === 0) return 'cijeli_dan'
  if (sadaIso && Date.parse(najbolji.od) === Date.parse(sadaIso)) return 'ostatak_dana'
  return null
}

export const TEKST_OBUHVATA = { cijeli_dan: 'sličan cijeli dan', ostatak_dana: 'sličan do kraja dana' }

export function intervalSati(od, doKraja, zona) {
  const kraj = satUDanu(doKraja, zona) || 24
  return `${dvaMjesta(satUDanu(od, zona))}–${dvaMjesta(kraj)} h`
}

// "u 17 h" za danas, inače "sjutra u 03 h"
export function kadaSat(iso, zona) {
  const dan = nazivDana(iso, zona)
  return dan === 'danas' ? `u ${satOznaka(iso, zona)}` : `${dan} u ${satOznaka(iso, zona)}`
}

// Koliko je najprljavije doba dana gore od najčistijeg (odnos prosječnih intenziteta), rečima
export function opisOdnosa(odnos) {
  if (!Number.isFinite(odnos) || odnos <= 1) return null
  if (odnos >= 2.2) return `oko ${formatirajBroj(Math.round(odnos * 10) / 10)} puta više`
  if (odnos >= 1.9) return 'oko duplo više'
  if (odnos >= 1.7) return 'skoro duplo više'
  return `${formatirajBroj(Math.round((odnos - 1) * 100))} % više`
}
