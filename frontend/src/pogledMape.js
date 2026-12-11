// Dugmad za pogled na mapi: šta se dešava sa izabranom državom.
// „Cijela Evropa" uvijek poništava izbor; „Zapadni Balkan" zadržava državu iz regiona, a ostale poništava.
export const ZAPADNI_BALKAN_DRZAVE = ['ALB', 'BIH', 'MNE', 'MKD', 'SRB', 'XKX']

// pogled: 'evropa' | 'balkan'; izabrana: ISO3 ili null. Vraća državu koja ostaje izabrana (ili null).
export function izborPoslePogleda(pogled, izabrana) {
  if (!izabrana) return null
  if (pogled === 'balkan' && ZAPADNI_BALKAN_DRZAVE.includes(izabrana)) return izabrana
  return null
}

// Kartica zagonetke gore lijevo preko mape (računar): 14 px od ivice + 290 px širine + 16 px razmaka.
// Dok je otvorena, mapa ovoliko piksela s lijeva ne računa kao slobodan prostor (paddingTopLeft).
export const RAZMAK_KARTICE_ZAGONETKE = 14 + 290 + 16

// Otvaranje kartice: za koliko piksela mapu pomjeriti udesno (isti zum) da ništa od Evrope što je bilo vidljivo
// ne završi ispod kartice. lijeviRub: x (px) zapadne ivice Evrope u kontejneru mape; negativan kad je Evropa
// odsječena s lijeva (korisnik je zumirao), pa je tada vidljivo sve od ivice mape i pomak je cio razmak.
// Telefon: koliko px mape s dna pokriva donji list zagonetke (position: fixed), da „Cijela Evropa", početni
// pogled i zum na državu ne stave jug ispod lista. mapa i list: { top, bottom, height } (getBoundingClientRect).
// Najviše 60 % visine mape (izvučen list bi inače ostavio premalo mjesta za samu Evropu).
export function pokrivenoListom(mapa, list) {
  if (!mapa || !list) return 0
  return Math.round(Math.max(0, Math.min(mapa.height * 0.6, mapa.bottom - list.top)))
}

export function pomakZaKarticu(lijeviRub, razmak = RAZMAK_KARTICE_ZAGONETKE) {
  return Math.round(Math.max(0, razmak - Math.max(0, lijeviRub)))
}
