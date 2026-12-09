// Pristupačne kartice (tabs): role="tablist" / "tab" / "tabpanel".
// Tastatura: strelice lijevo/desno idu na susjednu karticu (u krug), Home i End na prvu i posljednju.
// Fokus je samo na izabranoj kartici (tabIndex 0, ostale -1), pa Tab odmah prelazi na sadržaj kartice.
import { useRef } from 'react'
import { indeksPoTipki } from '../tastaturaKartica'

// kartice: [{ id, naziv }]; izabrana: id; naIzbor(id); prefiks: jedinstven za stranicu (id-jevi za aria-controls)
export function ListaKartica({ kartice, izabrana, naIzbor, prefiks, oznaka }) {
  const dugmad = useRef({})

  const naTipku = (e) => {
    const indeks = indeksPoTipki(kartice.findIndex((k) => k.id === izabrana), e.key, kartice.length)
    if (indeks === null) return
    e.preventDefault()
    const k = kartice[indeks]
    naIzbor(k.id)
    dugmad.current[k.id]?.focus()
  }

  return (
    <div className="kartice" role="tablist" aria-label={oznaka} onKeyDown={naTipku}>
      {kartice.map((k) => {
        const aktivna = k.id === izabrana
        return (
          <button
            key={k.id}
            ref={(el) => { dugmad.current[k.id] = el }}
            type="button"
            role="tab"
            id={`${prefiks}-kartica-${k.id}`}
            aria-selected={aktivna}
            aria-controls={`${prefiks}-sadrzaj-${k.id}`}
            tabIndex={aktivna ? 0 : -1}
            className={aktivna ? 'aktivna' : ''}
            onClick={() => naIzbor(k.id)}
          >
            {k.naziv}
          </button>
        )
      })}
    </div>
  )
}

// Sadržaj izabrane kartice (prikazuje se samo izabrana)
export function SadrzajKartice({ id, prefiks, className = '', children }) {
  return (
    <div
      role="tabpanel"
      id={`${prefiks}-sadrzaj-${id}`}
      aria-labelledby={`${prefiks}-kartica-${id}`}
      tabIndex={0}
      className={`sadrzaj-kartice ${className}`}
    >
      {children}
    </div>
  )
}
