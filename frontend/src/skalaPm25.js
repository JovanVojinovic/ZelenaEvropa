// Skala sitnih čestica (PM2.5) u zaglavlju panela (F1): kraj skale, položaji u px i koji se brojevi ispod skale vide.
// Čiste funkcije (bez Reacta), da se mogu testirati.

// Orijentiri (izvori su u „Izvori i napomene" uz skalu):
export const ZDRAV_VAZDUH_SZO = 5 // SZO, smjernice o kvalitetu vazduha 2021: godišnji prosjek najviše 5 µg/m³
export const GRANICA_EU_2030 = 10 // Direktiva (EU) 2024/2881: od 2030. godišnji prosjek najviše 10 µg/m³ (do tada 25)

export const KRAJ_SKALE = 25
// Tačka države ne smije biti na samom kraju: ako je bliže kraju od ovoliko µg/m³, skala se produži za korak
const ZALIHA_DO_KRAJA = 2
const KORAK_PRODUZENJA = 5
// Poluprečnik tačke države + pola obruba: tačka se ne crta van SVG-a
const RUB_TACKE = 9
// Najmanji razmak (px) između dva broja ispod skale
const RAZMAK_BROJEVA = 4

// Kraj skale: 25, a ako je najveća vrijednost (država ili prosjek EU) preblizu kraju, 30, 35, …
export function krajSkale(...vrijednosti) {
  const najveca = Math.max(0, ...vrijednosti.filter(Number.isFinite))
  let kraj = KRAJ_SKALE
  while (najveca > kraj - ZALIHA_DO_KRAJA) kraj += KORAK_PRODUZENJA
  return kraj
}

// Približna širina broja u px (Inter 12 px, podebljano): cifra ~7,2 px, zarez ~3,5 px.
// Dovoljno tačno za odluku da li se dva broja preklapaju.
export function sirinaBroja(tekst) {
  return [...tekst].reduce((s, z) => s + (/\d/.test(z) ? 7.2 : 3.5), 0)
}

const ogranici = (x, od, doX) => Math.min(Math.max(x, od), doX)

// sirina: širina SVG-a u px; vrijednost: država; prosjekEu: može biti null; tekstVrijednosti: npr. „18,5"
export function geometrijaSkale({ sirina, vrijednost, prosjekEu = null, tekstVrijednosti }) {
  const kraj = krajSkale(vrijednost, prosjekEu)
  const x = (v) => (v / kraj) * sirina

  const sirinaTeksta = sirinaBroja(tekstVrijednosti)
  const xTeksta = ogranici(x(vrijednost), sirinaTeksta / 2, sirina - sirinaTeksta / 2)
  const zauzetoVrijednoscu = [xTeksta - sirinaTeksta / 2, xTeksta + sirinaTeksta / 2]

  // Brojevi orijentira ispod skale; sakriva se onaj koji bi se preklopio sa brojem države
  const oznake = [
    { tekst: '0', x: 0, sidro: 'start', sitno: true },
    { tekst: String(ZDRAV_VAZDUH_SZO), x: x(ZDRAV_VAZDUH_SZO), sidro: 'middle' },
    { tekst: String(GRANICA_EU_2030), x: x(GRANICA_EU_2030), sidro: 'middle' },
  ].map((o) => {
    const w = sirinaBroja(o.tekst)
    const lijevo = o.sidro === 'start' ? o.x : o.x - w / 2
    const preklapa = lijevo < zauzetoVrijednoscu[1] + RAZMAK_BROJEVA && lijevo + w > zauzetoVrijednoscu[0] - RAZMAK_BROJEVA
    return { ...o, vidljiva: !preklapa }
  })

  return {
    kraj,
    ispuna: ogranici(x(vrijednost), 0, sirina),
    tacka: ogranici(x(vrijednost), RUB_TACKE, sirina - RUB_TACKE),
    xSzo: x(ZDRAV_VAZDUH_SZO),
    xEu2030: x(GRANICA_EU_2030),
    xProsjekaEu: Number.isFinite(prosjekEu) ? x(prosjekEu) : null,
    oznake,
    tekstVrijednosti: { x: xTeksta, tekst: tekstVrijednosti },
  }
}
