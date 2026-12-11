// Polje za pogađanje države: pretraga sa prijedlozima (samo naših 41, bez već pogađanih).
// Pristupačno kao combobox: strelice gore/dolje biraju prijedlog, Enter pogađa, Esc zatvara listu.
import { useId, useState } from 'react'
import { Send } from 'lucide-react'
import { predlozi, tacanNaziv } from '../zagonetka.js'

// kompaktno: bez vidljive oznake polja (kartica i donji list na mapi); children: dugme iza „Pogodi" (npr. Pomoć)
export default function PoljePogadjanja({ drzave, pogadjane, naPokusaj, onemoguceno = false, kompaktno = false, children }) {
  const [upit, setUpit] = useState('')
  const [aktivan, setAktivan] = useState(0)
  const [otvoreno, setOtvoreno] = useState(false)
  const id = useId()
  const lista = predlozi(drzave, upit, pogadjane)
  const prikaziListu = otvoreno && lista.length > 0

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
        <div className="polje-omot">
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
            <ul id={`${id}-lista`} role="listbox" className="prijedlozi" aria-label="Prijedlozi">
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
