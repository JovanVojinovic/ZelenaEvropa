// „Moj dan" (G1): tri kartice-sažeci (role="tablist"). Svaka je dugme (role="tab") sa nazivom, velikom vrijednošću
// i jednim redom ispod; izabrana se prikazuje preko cijele širine ispod (role="tabpanel", u StranicaMojDan).
// Tastatura kao u panelu države (D3): strelice lijevo/desno u krug, Home/End; fokus samo na izabranoj (tabIndex 0).
import { useRef } from 'react'
import { Plug, Wind, Zap } from 'lucide-react'
import { formatirajBroj } from '../formati'
import { idKartice, idSadrzaja, sazetakKadUkljuciti, sazetakStruje, sazetakVazduha } from '../mojDanKartice'
import { indeksPoTipki } from '../tastaturaKartica'
import { BOJE_AQI } from '../tekstovi'

// Sadržaj kartica iz podataka; dok se podaci učitavaju (podaci = null), vrijednosti su „…"
function sazeci(podaci, grad) {
  const zona = podaci?.vremenska_zona
  const s = podaci ? sazetakStruje(podaci.struja, zona) : null
  const k = podaci ? sazetakKadUkljuciti(podaci.struja, zona) : null
  const v = podaci ? sazetakVazduha(podaci.vazduh, zona) : null
  return [
    {
      id: 'struja', ikona: Zap, naziv: 'Struja sada', kratko: 'Struja',
      vrijednost: s ? formatirajBroj(s.vrijednost, '', 0) : '…', jedinica: s?.vrijednost != null ? 'g CO₂/kWh' : null,
      tekst: s?.tekst, ton: s?.ocjena,
    },
    {
      id: 'uticnica', ikona: Plug, naziv: 'Kad uključiti', kratko: 'Kad uključiti',
      vrijednost: k ? (k.vrijednost ?? 'nema podatka') : '…', tekst: k?.tekst, ton: k?.ton,
    },
    {
      id: 'vazduh', ikona: Wind, naziv: `Vazduh · ${podaci?.grad.naziv ?? grad ?? ''}`.replace(/ · $/, ''), kratko: 'Vazduh',
      vrijednost: v ? formatirajBroj(v.vrijednost, '', 0) : '…', kategorija: v?.kategorija, nazivKategorije: v?.naziv,
      tekst: v?.tekst,
    },
  ]
}

// izabrana: id; naIzbor(id); podaci: odgovor /api/moj-dan ili null; grad: izabrani grad (dok podaci ne stignu)
export default function KarticeMojDan({ izabrana, naIzbor, podaci, grad }) {
  const dugmad = useRef({})
  const kartice = sazeci(podaci, grad)

  const naTipku = (e) => {
    const indeks = indeksPoTipki(kartice.findIndex((k) => k.id === izabrana), e.key, kartice.length)
    if (indeks === null) return
    e.preventDefault()
    const k = kartice[indeks]
    naIzbor(k.id)
    dugmad.current[k.id]?.focus()
  }

  return (
    <div className="kartice-md" role="tablist" aria-label="Moj dan" onKeyDown={naTipku}>
      {kartice.map((k) => {
        const aktivna = k.id === izabrana
        return (
          <button
            key={k.id}
            ref={(el) => { dugmad.current[k.id] = el }}
            type="button"
            role="tab"
            id={idKartice(k.id)}
            aria-selected={aktivna}
            aria-controls={idSadrzaja(k.id)}
            tabIndex={aktivna ? 0 : -1}
            className={`kartica-md ${aktivna ? 'aktivna' : ''}`}
            onClick={() => naIzbor(k.id)}
          >
            <span className="kartica-md-naziv">
              <k.ikona size={16} strokeWidth={2} aria-hidden="true" />
              <span className="naziv-dugi">{k.naziv}</span>
              <span className="naziv-kratki" aria-hidden="true">{k.kratko}</span>
            </span>
            <span className="kartica-md-vrijednost">
              <span className="broj">{k.vrijednost}</span>
              {k.jedinica && <span className="jedinica">{k.jedinica}</span>}
              {k.kategorija && (
                <span className="kartica-md-kategorija">
                  <span className="kruzic" style={{ background: `var(${BOJE_AQI[k.kategorija]})` }} aria-hidden="true" />
                  {k.nazivKategorije}
                </span>
              )}
            </span>
            {k.tekst && <span className={`kartica-md-tekst ${k.ton ?? ''}`}>{k.tekst}</span>}
          </button>
        )
      })}
    </div>
  )
}
