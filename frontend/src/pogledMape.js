// Dugmad za pogled na mapi: šta se dešava sa izabranom državom.
// „Cijela Evropa" uvijek poništava izbor; „Zapadni Balkan" zadržava državu iz regiona, a ostale poništava.
export const ZAPADNI_BALKAN_DRZAVE = ['ALB', 'BIH', 'MNE', 'MKD', 'SRB', 'XKX']

// pogled: 'evropa' | 'balkan'; izabrana: ISO3 ili null. Vraća državu koja ostaje izabrana (ili null).
export function izborPoslePogleda(pogled, izabrana) {
  if (!izabrana) return null
  if (pogled === 'balkan' && ZAPADNI_BALKAN_DRZAVE.includes(izabrana)) return izabrana
  return null
}
