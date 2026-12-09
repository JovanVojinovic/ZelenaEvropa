// Položaj prozorčića „Izvori ⓘ" (popover) u odnosu na dugme, u pikselima prozora (position: fixed).
// Čista funkcija, da se može testirati bez pregledača.

export const UZAK_EKRAN = 600 // do ove širine prozorčić je pune širine ekrana (uz margine)
export const SIRINA = 340 // najveća širina na širem ekranu
const MARGINA = 8 // najmanji razmak od ivice ekrana
const RAZMAK = 6 // razmak između dugmeta i prozorčića

// dugme: { top, bottom, left } (getBoundingClientRect), visina: izmjerena visina sadržaja,
// ekran: { sirina, visina } (innerWidth, innerHeight)
// Vraća { top, left, sirina, maxVisina, gore }: ispod dugmeta, a iznad samo ako ispod nema mjesta a iznad ima više.
export function polozajProzorcica(dugme, visina, ekran) {
  const uzak = ekran.sirina <= UZAK_EKRAN
  const sirina = uzak ? ekran.sirina - 2 * MARGINA : Math.min(SIRINA, ekran.sirina - 2 * MARGINA)
  const left = uzak
    ? MARGINA
    : Math.min(Math.max(dugme.left, MARGINA), ekran.sirina - MARGINA - sirina)

  const ispod = ekran.visina - dugme.bottom - RAZMAK - MARGINA
  const iznad = dugme.top - RAZMAK - MARGINA
  const gore = visina > ispod && iznad > ispod
  const maxVisina = Math.max(gore ? iznad : ispod, 120)
  const top = gore
    ? Math.max(dugme.top - RAZMAK - Math.min(visina, maxVisina), MARGINA)
    : dugme.bottom + RAZMAK
  return { top, left, sirina, maxVisina, gore }
}
