// Formatiranje brojeva i boje za mapu

const LOKAL = 'sr-Latn-ME'

export function formatirajBroj(vrijednost, jedinica = '') {
  if (vrijednost === null || vrijednost === undefined) return 'nema podatka'
  const aps = Math.abs(vrijednost)
  const decimale = aps >= 1000 ? 0 : aps >= 100 ? 0 : aps >= 10 ? 1 : 2
  const tekst = vrijednost.toLocaleString(LOKAL, { maximumFractionDigits: decimale })
  return jedinica ? `${tekst} ${jedinica}` : tekst
}

export function formatirajProcenat(p) {
  const znak = p > 0 ? '+' : ''
  return `${znak}${p.toLocaleString(LOKAL, { maximumFractionDigits: 1 })} %`
}

// Divergentna skala u odnosu na prosjek EU: plava = bolje, crvena = lošije, siva = blizu prosjeka.
// Svaki krak ide od tamnog (daleko od prosjeka) ka svijetlom (blizu prosjeka).
export const KLASE = [
  { kljuc: 'mnogo_bolje', naziv: 'mnogo bolje od prosjeka EU (više od 30 %)', boja: '#1c5cab' },
  { kljuc: 'bolje', naziv: 'bolje od prosjeka EU (10–30 %)', boja: '#86b6ef' },
  { kljuc: 'blizu', naziv: 'blizu prosjeka EU (±10 %)', boja: '#c5c4be' },
  { kljuc: 'losije', naziv: 'lošije od prosjeka EU (10–30 %)', boja: '#f0a09d' },
  { kljuc: 'mnogo_losije', naziv: 'mnogo lošije od prosjeka EU (više od 30 %)', boja: '#c42f2f' },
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
