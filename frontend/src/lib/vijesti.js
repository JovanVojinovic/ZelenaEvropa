// Pomoćne funkcije za prikaz vijesti (datum, množina)

export const LOKAL = 'sr-Latn-ME'

export const NAPOMENA_VIJESTI =
  'Prikazujemo samo naslov, kratak opis i sliku za pregled linka koju objavljuje izvor (učitava se sa sajta izvora); cijela vijest je na sajtu izvora.'

// „1 nova vijest", „3 nove vijesti", „5 novih vijesti" (11–14 uvijek „novih")
export function brojNovihVijesti(n) {
  const desetica = n % 100
  const jedinica = n % 10
  if (jedinica === 1 && desetica !== 11) return `${n} nova vijest`
  if (jedinica >= 2 && jedinica <= 4 && (desetica < 12 || desetica > 14)) return `${n} nove vijesti`
  return `${n} novih vijesti`
}

// Novije od 24 h: „prije 3 h"; inače datum („5. 12. 2026.")
export function datumVijesti(iso, sada = new Date()) {
  const d = new Date(iso)
  const sati = (sada - d) / 3600000
  if (sati < 1) return 'prije manje od 1 h'
  if (sati < 24) return `prije ${Math.floor(sati)} h`
  return d.toLocaleDateString(LOKAL, { day: 'numeric', month: 'numeric', year: 'numeric' })
}
