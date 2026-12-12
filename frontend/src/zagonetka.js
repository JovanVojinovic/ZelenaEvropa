// Zagonetka „Pogodi državu": pomoćne funkcije bez Reacta (testovi u testovi/zagonetka.test.js).
// Tragove, broj država koje odgovaraju i rješenje računa backend (/api/zagonetka); ovdje je samo
// zapis igre u pregledaču, statistika, tekst za dijeljenje, pretraga država i adrese „Traži na sajtu →".
import { formatirajBroj } from './formati.js'

export const NAJVISE_LISTICA = 6
export const DNEVNA = 'dnevna'
export const VJEZBA = 'vjezba'
// Prva dnevna zagonetka (broj 1) i vremenska zona dana; isto kao POCETAK i ZONA_ZAGONETKE u backendu.
// Na frontendu služi samo da se prepozna da li je sačuvana igra današnja (broj uvijek potvrđuje server).
const POCETAK = Date.UTC(2026, 11, 11)
const ZONA = 'Europe/Podgorica'

const jeIso3 = (v) => typeof v === 'string' && /^[A-Z]{3}$/.test(v)
const jeKljuc = (v) => typeof v === 'string' && v.length > 0 && v.length <= 80
const jeToken = (v) => typeof v === 'string' && /^[0-9a-f]{16}$/.test(v)

// Broj današnje zagonetke po kalendaru u Podgorici
export function brojDanasnje(sada = new Date()) {
  const [g, m, d] = new Intl.DateTimeFormat('en-CA', { timeZone: ZONA, year: 'numeric', month: '2-digit', day: '2-digit' })
    .format(sada).split('-').map(Number)
  return Math.round((Date.UTC(g, m - 1, d) - POCETAK) / 86400000) + 1
}

// ---------- Zapis igre (čuva se u ze_v1 preko lib/lokalno.js) ----------
// { broj | vjezba, ref, otkriveni: [ključ traga], pokusaji: [{ iso3, naziv, tacno, km, smjer, smjer_stepeni }],
//   pomoci, stanje: posljednji odgovor servera (za traku na mapi i prikaz bez čekanja) }

export function novaIgra({ broj = null, vjezba = null, ref = null }) {
  return { broj, vjezba, ref: jeIso3(ref) ? ref : null, otkriveni: [], pokusaji: [], pomoci: 0, stanje: null }
}

// Provjera zapisa iz localStorage: neispravan (ručno izmijenjen, stara verzija) se odbacuje
export function ispravnaIgra(z) {
  if (!z || typeof z !== 'object') return false
  if (z.vjezba !== null && z.vjezba !== undefined && !jeToken(z.vjezba)) return false
  if (z.vjezba == null && !(Number.isInteger(z.broj) && z.broj > 0)) return false
  if (z.ref != null && !jeIso3(z.ref)) return false
  if (!Array.isArray(z.otkriveni) || z.otkriveni.length > NAJVISE_LISTICA || !z.otkriveni.every(jeKljuc)) return false
  if (!Array.isArray(z.pokusaji) || z.pokusaji.length > NAJVISE_LISTICA) return false
  if (!z.pokusaji.every((p) => p && jeIso3(p.iso3) && typeof p.tacno === 'boolean')) return false
  if (!Number.isInteger(z.pomoci) || z.pomoci < 0 || z.pomoci >= NAJVISE_LISTICA) return false
  return true
}

// Tijelo zahtjeva za /api/zagonetka/stanje i /pokusaj
export function zahtjevIgre(z) {
  const pogodjena = z.pokusaji.find((p) => p.tacno)?.iso3 ?? null
  return {
    broj: z.vjezba ? null : z.broj,
    vjezba: z.vjezba ?? null,
    ref: z.ref ?? null,
    otkriveni: z.otkriveni,
    pogresni: z.pokusaji.filter((p) => !p.tacno).map((p) => p.iso3),
    pomoci: z.pomoci,
    pogodjena,
  }
}

// Novi zapis posle odgovora servera (tragovi ostaju isti i pri ponovnom učitavanju)
export function posleStanja(z, stanje) {
  return { ...z, broj: stanje.broj ?? z.broj, otkriveni: stanje.tragovi.map((t) => t.kljuc), stanje }
}

export function poslePokusaja(z, odgovor) {
  const { pokusaj, naziv, tacno, km, smjer, smjer_stepeni: smjerStepeni } = odgovor
  const pokusaji = [...z.pokusaji, { iso3: pokusaj, naziv, tacno, km, smjer, smjer_stepeni: smjerStepeni }]
  return posleStanja({ ...z, pokusaji }, odgovor.stanje)
}

export const uToku = (z) => Boolean(z?.stanje) && !z.stanje.kraj

// ---------- Istorija i statistika (samo dnevne igre; Vježbaj se ne računa) ----------
// istorija: { [broj]: { listici, pogodjeno, iso3 } }

export function ispravnaIstorija(ist) {
  if (!ist || typeof ist !== 'object' || Array.isArray(ist)) return {}
  const rez = {}
  for (const [k, v] of Object.entries(ist)) {
    const broj = Number(k)
    if (!Number.isInteger(broj) || broj < 1 || !v || typeof v !== 'object') continue
    if (!Number.isInteger(v.listici) || v.listici < 0 || v.listici > NAJVISE_LISTICA) continue
    if (typeof v.pogodjeno !== 'boolean' || !jeIso3(v.iso3)) continue
    rez[broj] = { listici: v.listici, pogodjeno: v.pogodjeno, iso3: v.iso3 }
  }
  return rez
}

export function upisiUIstoriju(istorija, stanje) {
  if (!stanje?.kraj || !stanje.broj || !stanje.rjesenje) return istorija
  if (istorija[stanje.broj]) return istorija // prvi završetak se računa
  return { ...istorija, [stanje.broj]: { listici: stanje.listici, pogodjeno: stanje.pogodjeno, iso3: stanje.rjesenje.iso3 } }
}

// danas: broj današnje zagonetke. Niz se ne prekida dok današnja još nije odigrana.
export function statistika(istorija, danas) {
  const brojevi = Object.keys(istorija).map(Number).sort((a, b) => a - b)
  const odigrano = brojevi.length
  const pobjede = brojevi.filter((b) => istorija[b].pogodjeno).length
  const raspodjela = Array.from({ length: NAJVISE_LISTICA }, (_, i) => ({
    listici: NAJVISE_LISTICA - i,
    broj: brojevi.filter((b) => istorija[b].pogodjeno && istorija[b].listici === NAJVISE_LISTICA - i).length,
  }))
  let najduzi = 0
  let tekuci = 0
  let prethodni = null
  for (const b of brojevi) {
    if (istorija[b].pogodjeno) {
      tekuci = prethodni !== null && b === prethodni + 1 && tekuci > 0 ? tekuci + 1 : 1
      najduzi = Math.max(najduzi, tekuci)
    } else {
      tekuci = 0
    }
    prethodni = b
  }
  let niz = 0
  for (let b = istorija[danas] ? danas : danas - 1; istorija[b]?.pogodjeno; b -= 1) niz += 1
  const pogodjene = [...new Set(brojevi.filter((b) => istorija[b].pogodjeno).map((b) => istorija[b].iso3))]
  return {
    odigrano,
    procenat: odigrano ? Math.round((pobjede / odigrano) * 100) : 0,
    niz,
    najduziNiz: najduzi,
    raspodjela,
    nepogodjeno: odigrano - pobjede,
    kolekcija: pogodjene,
  }
}

// ---------- Smjer, udaljenost, dijeljenje ----------

const STRELICE = ['⬆️', '↗️', '➡️', '↘️', '⬇️', '↙️', '⬅️', '↖️']

export function strelicaZa(stepeni) {
  const i = Math.round((((stepeni % 360) + 360) % 360) / 45) % 8
  return STRELICE[i]
}

export const formatirajKm = (km) => formatirajBroj(Math.round(km), 'km', 0)

// Tekst za „Podijeli": bez imena države i bez obojenih kvadrata
export function tekstZaDijeljenje(z, adresa = '') {
  const s = z.stanje
  const naslov = z.vjezba ? 'Zelena Evropa · Pogodi državu (vježba)' : `Zelena Evropa · Pogodi državu #${s.broj}`
  const redovi = [naslov, `🍃 ${s.listici}/${NAJVISE_LISTICA}${s.pogodjeno ? '' : ' · nije pogođeno'}`]
  for (const p of z.pokusaji) {
    redovi.push(p.tacno ? '🎯' : `${strelicaZa(p.smjer_stepeni ?? 0)} ${formatirajKm(p.km ?? 0)}`)
  }
  if (z.pomoci) redovi.push(`Pomoć: ${z.pomoci}×`)
  if (adresa) redovi.push(adresa)
  return redovi.join('\n')
}

// ---------- Pretraga država ----------

export function normalizuj(tekst) {
  return tekst.toLocaleLowerCase('sr-Latn').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'dj').trim()
}

// drzave: [{ iso3, naziv }]; iskljuci: ISO3 koje su već pogađane. Prvo nazivi koji počinju upitom (ili riječ u nazivu).
export function predlozi(drzave, upit, iskljuci = [], najvise = 8) {
  const u = normalizuj(upit)
  const slobodne = drzave.filter((d) => !iskljuci.includes(d.iso3))
  if (!u) return []
  const pocinje = []
  const sadrzi = []
  for (const d of slobodne) {
    const n = normalizuj(d.naziv)
    if (n.startsWith(u) || n.split(/[\s-]+/).some((r) => r.startsWith(u))) pocinje.push(d)
    else if (n.includes(u)) sadrzi.push(d)
  }
  const poNazivu = (a, b) => a.naziv.localeCompare(b.naziv, 'sr-Latn')
  return [...pocinje.sort(poNazivu), ...sadrzi.sort(poNazivu)].slice(0, najvise)
}

// Tačan naziv (bez obzira na velika slova i kvačice) → država
export function tacanNaziv(drzave, upit, iskljuci = []) {
  const u = normalizuj(upit)
  return drzave.find((d) => !iskljuci.includes(d.iso3) && normalizuj(d.naziv) === u) ?? null
}

// ---------- „Traži na sajtu →" ----------

// link: { rezim, pokazatelj, drzava, kartica, tabela } iz odgovora backenda → adresa stranice sa mapom
// igra (DNEVNA / VJEZBA): link iz igre u toku („Traži na sajtu →") nosi ?zagonetka=<vrsta>, pa mapa prikazuje
// karticu zagonetke; mapa otvorena iz menija, sa početne ili direktnim linkom je nema
export function adresaTraga(link, igra = null) {
  const p = new URLSearchParams()
  if (link?.rezim === 'sada') p.set('rezim', 'sada')
  if (link?.pokazatelj) p.set('pokazatelj', link.pokazatelj)
  if (link?.drzava) p.set('drzava', link.drzava)
  if (link?.kartica && link.kartica !== 'pregled') p.set('kartica', link.kartica)
  if (link?.tabela) p.set('tabela', '1')
  // trag uživo „čistija nego Njemačka / EU": linija te države ili EU na grafiku 7 dana u panelu „Sada"
  if (link?.poredi) p.set('poredi', link.poredi)
  if (igra === DNEVNA || igra === VJEZBA) p.set('zagonetka', igra)
  const upit = p.toString()
  return upit ? `/mapa?${upit}` : '/mapa'
}

// ---------- Odbrojavanje ----------

export function formatirajOdbrojavanje(ms) {
  const s = Math.max(0, Math.floor(ms / 1000))
  const dva = (n) => String(n).padStart(2, '0')
  return `${dva(Math.floor(s / 3600))}:${dva(Math.floor((s % 3600) / 60))}:${dva(s % 60)}`
}

// ---------- Sačuvana igra i kraj dana (bez ponovnog učitavanja stranice) ----------

// Sačuvani zapis koji stranica /zagonetka smije odmah prikazati: Vježbaj uvijek, dnevnu samo današnju.
// Dnevna iz prošlog dana se ne prikazuje (ni njeno odbrojavanje, čije je vrijeme već prošlo): to je prošla
// igra, statistika (istorija) ostaje; stranica čeka današnje stanje od servera.
export function zapisZaPrikaz(zapis, vrsta, danas) {
  if (!zapis) return null
  if (vrsta === VJEZBA) return zapis
  return zapis.broj === danas ? zapis : null
}

// Odbrojavanje se prikazuje samo za dnevnu igru čije je stanje server potvrdio u ovoj posjeti stranici
// (sačuvano stanje iz pregledača može imati prošlo vrijeme sljedeće zagonetke)
export function prikaziOdbrojavanje(vrsta, zapis, potvrdjeno) {
  return vrsta === DNEVNA && potvrdjeno && Boolean(zapis?.stanje?.sljedeca)
}

// Kad odbrojavanje istekne, današnje stanje se traži od servera najviše jednom za isto vrijeme
// sljedeće zagonetke (zaštita od petlje kad sat pregledača ne odgovara satu servera)
export function smijeTrazitiNoviDan(cilj, vecTrazeno) {
  return Boolean(cilj) && cilj !== vecTrazeno
}

// Server (zahtjev sa broj: null) i dalje šalje istu zagonetku: sat pregledača žuri, igra se nastavlja
export function istiDanNaServeru(zapis, odgovor) {
  return odgovor?.broj != null && odgovor.broj === zapis?.broj
}

// ---------- Kartica na mapi ----------

// Grupa ikonice za vrstu traga (kartica i donji list na mapi): gdje se trag stvarno provjerava.
// „Poredi" (npr. „Prljavija nego Italija") se provjerava na mapi (vrijednosti u oblačiću) ili u tabeli, ne u panelu;
// Vremeplov imenovane države, Trend i uzor su u panelu države
const GRUPE_VRSTA = {
  eu: 'mapa', put: 'mapa', rang: 'tabela', poredi: 'mapa', vremeplov: 'panel', trend: 'panel', uzor: 'panel',
  status: 'opste', slovo: 'opste', uzivo_mapa: 'uzivo', uzivo_izvori: 'uzivo', susjed: 'susjed',
}
export const OPIS_GRUPE = {
  mapa: 'mapa', tabela: 'tabela', panel: 'panel', opste: 'opšte', uzivo: 'uživo', susjed: 'susjed',
}
export const grupaTraga = (vrsta) => GRUPE_VRSTA[vrsta] ?? 'opste'

// „1 listić", „3 listića", „0 listića" (2–6 i 0: genitiv množine/dvojine je isti oblik)
export const brojListica = (n) => `${n} ${n === 1 ? 'listić' : 'listića'}`

// Kratka verzija traga (backend `kratko`); stari zapis u pregledaču je nema, pa tada puna rečenica (skraćena „…")
export const kratkiTrag = (t) => t.kratko || t.tekst
