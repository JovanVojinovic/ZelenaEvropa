// Poređenje sa prosjekom EU: "23,4 % ispod" + ikonica i riječ (bolje / blizu prosjeka / lošije), ne samo boja.
// Ocjena koristi prag ±10 % kao boje mape (formati.js, PRAG_BLIZU_EU), pa panel i mapa govore isto.
import { Check, Equal, X } from 'lucide-react'
import { formatirajProcenat, tekstPremaEu, tekstPremaEuUdio } from '../formati'

const OZNAKE = {
  bolje: { ikona: Check, tekst: 'bolje' },
  blizu: { ikona: Equal, tekst: 'blizu prosjeka' },
  losije: { ikona: X, tekst: 'lošije' },
}

// razlikaPosto: odstupanje od prosjeka EU u % (+ iznad, − ispod); ocjena: 'bolje' | 'blizu' | 'losije' | null.
// udio: za udjele (%) se ne piše „51,9 % iznad" nego samo ocjena (prosjek EU stoji u natpisu iznad)
export default function OcjenaEu({ razlikaPosto, ocjena, udio = false }) {
  if (razlikaPosto === null || razlikaPosto === undefined) return <span className="sporedno">nema prosjeka EU</span>
  const iznos = formatirajProcenat(Math.abs(razlikaPosto)).replace('+', '')
  const tekst = udio ? '' : razlikaPosto === 0 ? 'jednako prosjeku' : `${iznos} ${razlikaPosto > 0 ? 'iznad' : 'ispod'}`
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

// Čip ispod velike brojke u panelu: „23,4 % ispod EU · bolje" u bojama iz D1 (zelena / crvena / siva),
// uz ikonicu i riječ, da značenje ne zavisi samo od boje. Za udio (prosjekEu zadat): „EU 26,2 % · bolje".
// satEu: sat prosjeka EU kad nije isti sat kao vrijednost („91,1 % iznad EU (EU 23–24 h) · lošije")
export function CipEu({ razlikaPosto, ocjena, prosjekEu = null, satEu = null }) {
  if (razlikaPosto === null || razlikaPosto === undefined) return <span className="cip-eu">nema prosjeka EU</span>
  const oznaka = OZNAKE[ocjena]
  return (
    <span className={`cip-eu ${ocjena ?? ''}`}>
      {oznaka && <oznaka.ikona size={14} strokeWidth={2.5} aria-hidden="true" />}
      {prosjekEu !== null ? tekstPremaEuUdio(prosjekEu, ocjena) : tekstPremaEu(razlikaPosto, ocjena, satEu)}
    </span>
  )
}
