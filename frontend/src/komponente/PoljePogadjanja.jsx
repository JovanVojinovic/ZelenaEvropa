// Polje za pogađanje države: pretraga sa prijedlozima (samo naših 41, bez već pogađanih).
// Pristupačno kao combobox: strelice gore/dolje biraju prijedlog, Enter pogađa, Esc zatvara listu.
import { useId, useLayoutEffect, useRef, useState } from 'react'
import { Send } from 'lucide-react'
import { predlozi, tacanNaziv } from '../zagonetka.js'

const NAJVISA_LISTA = 260
const RAZMAK_LISTE = 8

// kompaktno: bez vidljive oznake polja (kartica i donji list na mapi); children: dugme iza „Pogodi" (npr. Pomoć)
export default function PoljePogadjanja({ drzave, pogadjane, naPokusaj, onemoguceno = false, kompaktno = false, children }) {
  const [upit, setUpit] = useState('')
  const [aktivan, setAktivan] = useState(0)
  const [otvoreno, setOtvoreno] = useState(false)
  const id = useId()
  const lista = predlozi(drzave, upit, pogadjane)
  const prikaziListu = otvoreno && lista.length > 0
  // Lista ne smije izaći iz okvira koji je siječe (kartica mape ima overflow: hidden) ni sa ekrana:
  // otvara se ispod polja ako ima mjesta, inače iznad; visina najviše koliko ima prostora (i 260 px)
  const omot = useRef(null)
  const listaRef = useRef(null)
  const [polozaj, setPolozaj] = useState({ gore: false, visina: NAJVISA_LISTA })
  useLayoutEffect(() => {
    if (!prikaziListu || !omot.current) return
    const polje = omot.current.getBoundingClientRect()
    const okvir = omot.current.closest('.mapa-kartica')?.getBoundingClientRect()
    const vrh = Math.max(okvir?.top ?? 0, 0)
    const dno = Math.min(okvir?.bottom ?? window.innerHeight, window.innerHeight)
    const potrebno = Math.min(NAJVISA_LISTA, listaRef.current?.scrollHeight ?? NAJVISA_LISTA)
    const ispod = dno - polje.bottom - RAZMAK_LISTE
    const iznad = polje.top - vrh - RAZMAK_LISTE
    const gore = ispod < potrebno && iznad > ispod
    setPolozaj({ gore, visina: Math.max(80, Math.min(NAJVISA_LISTA, gore ? iznad : ispod)) })
  }, [prikaziListu, lista.length])

  const pogodi = (d) => {
    if (!d || onemoguceno) return
    setUpit('')
    setOtvoreno(false)
    setAktivan(0)
    naPokusaj(d.iso3)
  }

  const naTaster = (e) => {
    if (e.key === 'ArrowDown' && lista.length) {
      e.preventDefault()
      setOtvoreno(true)
      setAktivan((a) => (a + 1) % lista.length)
    } else if (e.key === 'ArrowUp' && lista.length) {
      e.preventDefault()
      setAktivan((a) => (a - 1 + lista.length) % lista.length)
    } else if (e.key === 'Escape') {
      setOtvoreno(false)
    } else if (e.key === 'Enter') {
      e.preventDefault()
      pogodi(prikaziListu ? lista[aktivan] : tacanNaziv(drzave, upit, pogadjane))
    }
  }

  return (
    <form className={`polje-pogadjanja${kompaktno ? ' kompaktno' : ''}`} onSubmit={(e) => e.preventDefault()}
      role="search" aria-label="Pogodi državu">
      <label htmlFor={`${id}-unos`} className={kompaktno ? 'vidljivo-samo-citacu' : 'polje-oznaka'}>Tvoj odgovor</label>
      <div className="polje-red">
        <div className="polje-omot" ref={omot}>
          <input
            id={`${id}-unos`}
            type="text"
            role="combobox"
            aria-expanded={prikaziListu}
            aria-controls={`${id}-lista`}
            aria-autocomplete="list"
            aria-activedescendant={prikaziListu ? `${id}-p${aktivan}` : undefined}
            autoComplete="off"
            spellCheck="false"
            placeholder="Upiši državu…"
            value={upit}
            disabled={onemoguceno}
            onChange={(e) => { setUpit(e.target.value); setOtvoreno(true); setAktivan(0) }}
            onFocus={() => setOtvoreno(true)}
            onBlur={() => setTimeout(() => setOtvoreno(false), 120)}
            onKeyDown={naTaster}
          />
          {prikaziListu && (
            <ul id={`${id}-lista`} role="listbox" className={`prijedlozi${polozaj.gore ? ' gore' : ''}`}
              aria-label="Prijedlozi" ref={listaRef} style={{ maxHeight: polozaj.visina }}>
              {lista.map((d, i) => (
                <li
                  key={d.iso3}
                  id={`${id}-p${i}`}
                  role="option"
                  aria-selected={i === aktivan}
                  className={i === aktivan ? 'aktivan' : ''}
                  onMouseDown={(e) => { e.preventDefault(); pogodi(d) }}
                  onMouseEnter={() => setAktivan(i)}
                >
                  {d.naziv}
                </li>
              ))}
            </ul>
          )}
        </div>
        <button type="button" className="dugme dugme-glavno" disabled={onemoguceno || !upit.trim()}
          onClick={() => pogodi(prikaziListu ? lista[aktivan] : tacanNaziv(drzave, upit, pogadjane))}>
          {!kompaktno && <Send size={16} strokeWidth={2} aria-hidden="true" />} Pogodi
        </button>
        {children}
      </div>
    </form>
  )
}
