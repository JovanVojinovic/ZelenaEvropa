// Poređenje sa prosjekom EU: "23,4 % ispod" + ikonica i riječ (bolje / blizu prosjeka / lošije), ne samo boja.
// Ocjena koristi prag ±10 % kao boje mape (formati.js, PRAG_BLIZU_EU), pa panel i mapa govore isto.
import { Check, Equal, X } from 'lucide-react'
import { formatirajProcenat } from '../formati'

const OZNAKE = {
  bolje: { ikona: Check, tekst: 'bolje' },
  blizu: { ikona: Equal, tekst: 'blizu prosjeka' },
  losije: { ikona: X, tekst: 'lošije' },
}

// razlikaPosto: odstupanje od prosjeka EU u % (+ iznad, − ispod); ocjena: 'bolje' | 'blizu' | 'losije' | null
export default function OcjenaEu({ razlikaPosto, ocjena }) {
  if (razlikaPosto === null || razlikaPosto === undefined) return <span className="sporedno">nema prosjeka EU</span>
  const iznos = formatirajProcenat(Math.abs(razlikaPosto)).replace('+', '')
  const tekst = razlikaPosto === 0 ? 'jednako prosjeku' : `${iznos} ${razlikaPosto > 0 ? 'iznad' : 'ispod'}`
  const oznaka = OZNAKE[ocjena]
  return (
    <span className={`ocjena ${ocjena ?? ''}`}>
      {tekst}
      {oznaka && (
        <span className="ocjena-oznaka">
          <oznaka.ikona size={14} strokeWidth={2.5} aria-hidden="true" />
          {oznaka.tekst}
        </span>
      )}
    </span>
  )
}
