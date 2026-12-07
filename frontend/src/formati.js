// Formatiranje brojeva i boje za mapu

const LOKAL = 'sr-Latn-ME'

// Broj decimala prema veličini broja (veliki brojevi bez decimala, mali sa dvije)
export function decimaleZa(vrijednost) {
  const aps = Math.abs(vrijednost)
  return aps >= 100 ? 0 : aps >= 10 ? 1 : 2
}

// `decimale` se zadaje kad broj treba prikazati sa fiksnim brojem decimala (npr. tokom odbrojavanja)
export function formatirajBroj(vrijednost, jedinica = '', decimale = null) {
  if (vrijednost === null || vrijednost === undefined) return 'nema podatka'
  const opcije = decimale === null
    ? { maximumFractionDigits: decimaleZa(vrijednost) }
    : { minimumFractionDigits: decimale, maximumFractionDigits: decimale }
  const tekst = vrijednost.toLocaleString(LOKAL, opcije)
  return jedinica ? `${tekst} ${jedinica}` : tekst
}

// Procentni poeni, npr. "10,2 p.p."; saZnakom dodaje + ispred pozitivnih
export function formatirajPp(v, saZnakom = false) {
  if (v === null || v === undefined) return 'nema podatka'
  const znak = saZnakom && v > 0 ? '+' : ''
  return `${znak}${v.toLocaleString(LOKAL, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} p.p.`
}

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

// Koliko je država bolja od prosjeka EU, u % (pozitivno = bolje, bez obzira na smjer pokazatelja)
export function prednostNadEu(vrijednost, prosjekEu, veceJeBolje) {
  if (!prosjekEu) return null
  const razlika = ((vrijednost - prosjekEu) / Math.abs(prosjekEu)) * 100
  return veceJeBolje ? razlika : -razlika
}

export function klasaZa(vrijednost, prosjekEu, veceJeBolje) {
  const p = prednostNadEu(vrijednost, prosjekEu, veceJeBolje)
  if (p === null) return null
  if (p > 30) return KLASE[0]
  if (p > 10) return KLASE[1]
  if (p >= -10) return KLASE[2]
  if (p >= -30) return KLASE[3]
  return KLASE[4]
}
