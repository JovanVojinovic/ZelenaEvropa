// Svijetla/tamna tema: atribut data-theme na <html> (postavlja ga već index.html prije prikaza)
import { useSyncExternalStore } from 'react'
import { procitajTemu, sacuvajTemu } from './lib/lokalno'

const slusaoci = new Set()

function obavijesti() {
  slusaoci.forEach((f) => f())
}

export function trenutnaTema() {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'
}

export function postaviTemu(tema) {
  document.documentElement.dataset.theme = tema
  // ako se ne može sačuvati (privatni prozor), tema radi, samo se ne pamti
  sacuvajTemu(tema)
  obavijesti()
}

// Dok korisnik nije sam izabrao temu, prati promjenu podešavanja sistema
function korisnikJeIzabrao() {
  return procitajTemu() !== null
}
if (typeof window !== 'undefined' && window.matchMedia) {
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
    if (korisnikJeIzabrao()) return
    document.documentElement.dataset.theme = e.matches ? 'dark' : 'light'
    obavijesti()
  })
}

// Komponente koje crtaju bojama iz JS-a (mapa, grafik) koriste ovo da se ponovo nacrtaju pri promjeni teme
export function useTema() {
  return useSyncExternalStore(
    (cb) => {
      slusaoci.add(cb)
      return () => slusaoci.delete(cb)
    },
    trenutnaTema,
  )
}

// Vrijednost CSS promjenljive (npr. '--border') za trenutnu temu
export function cssBoja(ime) {
  return getComputedStyle(document.documentElement).getPropertyValue(ime).trim()
}
