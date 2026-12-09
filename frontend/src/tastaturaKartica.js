// Koja kartica dobija fokus na tipku (obrazac WAI-ARIA za tabs): strelice u krug, Home prva, End posljednja.
// Vraća indeks nove kartice ili null ako tipka ne mijenja karticu.
export function indeksPoTipki(sada, tipka, broj) {
  if (!broj) return null
  const potezi = { ArrowRight: sada + 1, ArrowLeft: sada - 1, Home: 0, End: broj - 1 }
  if (!(tipka in potezi)) return null
  return (potezi[tipka] + broj) % broj
}
