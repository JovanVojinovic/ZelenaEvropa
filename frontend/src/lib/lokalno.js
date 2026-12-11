// Jedino mjesto u aplikaciji koje čita i piše localStorage (podešavanja ostaju u pregledaču korisnika).
// Bez naloga: na server se ništa ne čuva. Sve je u try/catch: u privatnom prozoru ili kad je
// localStorage blokiran aplikacija radi sa podrazumijevanim vrijednostima, samo ništa ne pamti.

import { DNEVNA, VJEZBA, ispravnaIgra, ispravnaIstorija } from '../zagonetka.js'

// Jedan ključ sa verzijom: ako se oblik podataka promijeni, nova verzija dobija novi ključ (ze_v2)
const KLJUC = 'ze_v1'
// Tema je pod posebnim ključem jer je čita i mala skripta u index.html prije učitavanja aplikacije
// (da nema bljeska svijetle teme), a ta skripta ne može da uveze ovaj modul.
const KLJUC_TEME = 'tema'

export const PODRAZUMIJEVANO_MJESTO = Object.freeze({ drzava: 'MNE', grad: 'Podgorica' })

function procitajSve() {
  try {
    const tekst = localStorage.getItem(KLJUC)
    if (!tekst) return {}
    const podaci = JSON.parse(tekst)
    return podaci && typeof podaci === 'object' && !Array.isArray(podaci) ? podaci : {}
  } catch {
    return {}
  }
}

function dopuni(izmjene) {
  try {
    localStorage.setItem(KLJUC, JSON.stringify({ ...procitajSve(), ...izmjene }))
    return true
  } catch {
    return false
  }
}

const jeIso3 = (v) => typeof v === 'string' && /^[A-Z]{3}$/.test(v)
const jeNaziv = (v) => typeof v === 'string' && v.length > 0 && v.length <= 80

// Izabrana država (ISO3) i grad; neispravna ili nepostojeća vrijednost → podrazumijevano
export function procitajMjesto() {
  const { drzava, grad } = procitajSve()
  if (!jeIso3(drzava)) return { ...PODRAZUMIJEVANO_MJESTO }
  return { drzava, grad: jeNaziv(grad) ? grad : null }
}

// Samo država koju je korisnik stvarno izabrao (bez podrazumijevane): zagonetka je koristi kao „tvoju državu" u poređenju
export function procitajIzabranuDrzavu() {
  const { drzava } = procitajSve()
  return jeIso3(drzava) ? drzava : null
}

export function sacuvajMjesto({ drzava, grad }) {
  if (!jeIso3(drzava)) return false
  return dopuni({ drzava, grad: jeNaziv(grad) ? grad : null })
}

// Izabrana kartica u „Moj dan" (G1): samo kratak ključ; stranica provjerava da li je to poznata kartica
const jeKljucKartice = (v) => typeof v === 'string' && /^[a-z_]{1,20}$/.test(v)

export function procitajKarticuMojDan() {
  const { kartica_moj_dan: k } = procitajSve()
  return jeKljucKartice(k) ? k : null
}

export function sacuvajKarticuMojDan(kartica) {
  if (!jeKljucKartice(kartica)) return false
  return dopuni({ kartica_moj_dan: kartica })
}

// Zagonetka (korak 7): dnevna igra, igra u režimu „Vježbaj", istorija dnevnih igara (statistika, niz, kolekcija)
// i koja je igra posljednja igrana (za traku na mapi). Neispravni zapisi se odbacuju (zagonetka.js).
export function procitajZagonetku() {
  const { zagonetka: z } = procitajSve()
  const o = z && typeof z === 'object' ? z : {}
  return {
    [DNEVNA]: ispravnaIgra(o[DNEVNA]) && !o[DNEVNA].vjezba ? o[DNEVNA] : null,
    [VJEZBA]: ispravnaIgra(o[VJEZBA]) && o[VJEZBA].vjezba ? o[VJEZBA] : null,
    istorija: ispravnaIstorija(o.istorija),
    aktivna: o.aktivna === VJEZBA ? VJEZBA : DNEVNA,
  }
}

// izmjene: npr. { dnevna: zapis, aktivna: 'dnevna' } ili { istorija }
export function sacuvajZagonetku(izmjene) {
  return dopuni({ zagonetka: { ...procitajZagonetku(), ...izmjene } })
}

// Kartica zagonetke na mapi (računar): skupljena u pilulu ili otvorena; podrazumijevano otvorena
export function procitajSkupljenuZagonetku() {
  return procitajSve().zagonetka_skupljena === true
}

export function sacuvajSkupljenuZagonetku(skupljena) {
  return dopuni({ zagonetka_skupljena: Boolean(skupljena) })
}

// Tema: 'light', 'dark' ili null (korisnik nije birao, prati se sistem)
export function procitajTemu() {
  try {
    const t = localStorage.getItem(KLJUC_TEME)
    return t === 'light' || t === 'dark' ? t : null
  } catch {
    return null
  }
}

export function sacuvajTemu(tema) {
  try {
    localStorage.setItem(KLJUC_TEME, tema)
    return true
  } catch {
    return false
  }
}

// „Obriši moje podatke": briše sve što aplikacija čuva u ovom pregledaču (mjesto, kartica u Moj dan, tema, zagonetka: igre, statistika i kolekcija)
export function obrisiMojePodatke() {
  try {
    localStorage.removeItem(KLJUC)
    localStorage.removeItem(KLJUC_TEME)
    return true
  } catch {
    return false
  }
}
