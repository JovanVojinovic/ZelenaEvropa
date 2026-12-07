// Priprema bojenja mape: za svaku državu boja (ime CSS promjenljive; null = nema podatka) i tekst tooltipa.
// Mapa ne zna da li boji pokazatelj ili „Put do 2030", samo crta ono što dobije.
import { formatirajBroj, klasaZa } from './formati'
import { STATUSI_PUTA, VRSTE_CILJA } from './tekstovi'

// Države bez podatka: boja null (isprekidano) i tooltip sa našim nazivom
function bezPodatka(nazivi) {
  const drzave = {}
  for (const [iso3, naziv] of Object.entries(nazivi)) {
    drzave[iso3] = { boja: null, tooltip: `<strong>${naziv}</strong><br>nema podatka` }
  }
  return drzave
}

// nazivi: { iso3: naziv } za svih 40 država (iz /api/drzave)
export function bojenjePokazatelja(podaci, nazivi = {}) {
  const { pokazatelj, prosjek_eu: eu, vrijednosti } = podaci
  const drzave = bezPodatka(nazivi)
  for (const v of vrijednosti) {
    const klasa = klasaZa(v.vrijednost, eu?.vrijednost, pokazatelj.vece_je_bolje)
    drzave[v.iso3] = {
      boja: klasa ? klasa.boja : '--mapa-k3',
      tooltip: `<strong>${v.naziv}</strong><br>${formatirajBroj(v.vrijednost, pokazatelj.jedinica)} (${v.godina})`
        + `<br>rang ${v.rang} od ${vrijednosti.length}`,
    }
  }
  return { kljuc: `pokazatelj-${pokazatelj.kod}`, drzave }
}

export function bojenjePuta(put, nazivi = {}) {
  const drzave = bezPodatka(nazivi)
  for (const d of put.drzave) {
    const s = STATUSI_PUTA[d.status] ?? STATUSI_PUTA.nema_podatka
    const vrijednost = d.posljednja_vrijednost !== null
      ? `<br>${formatirajBroj(d.posljednja_vrijednost, '%')} (${d.posljednja_godina})`
      : ''
    const vrsta = VRSTE_CILJA[d.vrsta_cilja]?.kratko
    const cilj = d.cilj !== null ? `<br>cilj ${formatirajBroj(d.cilj, '%')}${vrsta ? ` (${vrsta})` : ''}` : ''
    drzave[d.iso3] = { boja: s.boja, tooltip: `<strong>${d.naziv}</strong><br>${s.naziv}${vrijednost}${cilj}` }
  }
  return { kljuc: 'put-do-2030', drzave }
}
