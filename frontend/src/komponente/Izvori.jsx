// Dugme „Izvori ⓘ": nazivi izvora, kodovi skupova, metode i ograničenja u malom prozorčiću (popover) uz dugme (E2).
// Ništa se ne briše, samo se ne prikazuje odmah; vrijeme podatka ostaje vidljivo uz brojke, van prozorčića.
// - otvara se klikom (ne prelazom mišem, zbog telefona); zatvara se klikom van njega, ponovnim klikom na dugme,
//   dugmetom X i tasterom Esc;
// - <button aria-expanded aria-controls>; fokus ide u prozorčić i vraća se na dugme pri zatvaranju;
// - crta se u <body> (portal) sa position: fixed, jer roditelji (kartice, animacija pojave) imaju transform,
//   a položaj računa src/prozorcic.js (na uskom ekranu pune širine ispod dugmeta, nikad van ekrana).
import { useCallback, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { Info, X } from 'lucide-react'
import { polozajProzorcica } from '../prozorcic'

const ekran = () => ({ sirina: document.documentElement.clientWidth, visina: window.innerHeight })

// samoIkona: dugme je samo ⓘ (vidljivo 32×32, zona za klik 44×44), npr. u okviru sitnih čestica u zaglavlju panela (F1)
// naslovProzora: naslov u prozorčiću (podrazumijevano „Izvori i napomene"); oznaka: natpis ⓘ dugmeta za čitače ekrana
// klasa: dodatna klasa dugmeta (npr. drugačiji izgled ⓘ u zaglavlju Moj dan, G1)
export default function Izvori({ naslov = 'Izvori', samoIkona = false, naslovProzora, oznaka, klasa = '', children }) {
  const naslovP = naslovProzora ?? `${naslov} i napomene`
  const [otvoreno, setOtvoreno] = useState(false)
  const [polozaj, setPolozaj] = useState(null)
  const id = useId()
  const dugme = useRef(null)
  const prozor = useRef(null)

  const zatvori = useCallback((vratiFokus) => {
    setOtvoreno(false)
    setPolozaj(null)
    if (vratiFokus) dugme.current?.focus()
  }, [])

  // Prvo širina (ne zavisi od visine), pa visina sadržaja na toj širini, pa konačan položaj
  const postavi = useCallback(() => {
    if (!dugme.current || !prozor.current) return
    const r = dugme.current.getBoundingClientRect()
    const e = ekran()
    prozor.current.style.width = `${polozajProzorcica(r, 0, e).sirina}px`
    setPolozaj(polozajProzorcica(r, prozor.current.scrollHeight, e))
  }, [])

  useLayoutEffect(() => {
    if (otvoreno) postavi()
  }, [otvoreno, postavi])

  // Fokus u prozorčić tek kad ima položaj: dok je nevidljiv (visibility: hidden, prije mjerenja) ne može dobiti fokus
  const imaPolozaj = polozaj !== null
  useEffect(() => {
    if (otvoreno && imaPolozaj) prozor.current?.focus({ preventScroll: true })
  }, [otvoreno, imaPolozaj])

  useEffect(() => {
    if (!otvoreno) return
    const naPritisak = (e) => {
      if (prozor.current?.contains(e.target) || dugme.current?.contains(e.target)) return
      zatvori(false)
    }
    const naTipku = (e) => {
      if (e.key === 'Escape') {
        e.preventDefault()
        zatvori(true)
      }
    }
    document.addEventListener('pointerdown', naPritisak)
    document.addEventListener('keydown', naTipku)
    window.addEventListener('resize', postavi)
    window.addEventListener('scroll', postavi, true)
    return () => {
      document.removeEventListener('pointerdown', naPritisak)
      document.removeEventListener('keydown', naTipku)
      window.removeEventListener('resize', postavi)
      window.removeEventListener('scroll', postavi, true)
    }
  }, [otvoreno, postavi, zatvori])

  // Tab iz prozorčića: naprijed ide na element posle dugmeta (fokus se vrati na dugme, pa Tab nastavi),
  // nazad (Shift+Tab sa prvog) se vrati na dugme. Prozorčić je na kraju <body>, pa bez ovoga fokus „pobjegne".
  const naTabu = (e) => {
    if (e.key !== 'Tab') return
    const elementi = [...prozor.current.querySelectorAll('a[href], button')]
    const aktivni = document.activeElement
    if (!e.shiftKey && (elementi.length === 0 || aktivni === elementi.at(-1))) {
      zatvori(true)
    } else if (e.shiftKey && (aktivni === prozor.current || aktivni === elementi[0])) {
      e.preventDefault()
      zatvori(true)
    }
  }

  return (
    <>
      <button ref={dugme} type="button"
        className={`${samoIkona ? 'dugme-izvori-ikona' : 'dugme-kako dugme-izvori'} ${klasa}`.trim()}
        aria-expanded={otvoreno} aria-controls={id} aria-label={samoIkona ? (oznaka ?? naslovP) : undefined}
        onClick={() => (otvoreno ? zatvori(false) : setOtvoreno(true))}>
        {!samoIkona && naslov}
        <Info size={15} strokeWidth={2} aria-hidden="true" />
      </button>
      {createPortal(
        <div ref={prozor} id={id} role="dialog" aria-label={naslovP} tabIndex={-1}
          className="prozorcic-izvori" hidden={!otvoreno} onKeyDown={naTabu}
          style={polozaj
            ? { top: polozaj.top, left: polozaj.left, width: polozaj.sirina, maxHeight: polozaj.maxVisina }
            : { visibility: 'hidden', top: 0, left: 0 }}>
          <div className="prozorcic-vrh">
            <strong>{naslovP}</strong>
            <button type="button" className="dugme-ikona mala" onClick={() => zatvori(true)} aria-label="Zatvori">
              <X size={16} strokeWidth={2} />
            </button>
          </div>
          {children}
        </div>,
        document.body,
      )}
    </>
  )
}

// Link ka izvoru u prozorčiću: uvijek nova kartica, rel="noopener"
export function LinkIzvora({ href, children }) {
  return <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>
}
