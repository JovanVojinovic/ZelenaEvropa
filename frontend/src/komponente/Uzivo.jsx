// Zajednički dijelovi prikaza podataka uživo (panel „Sada" na mapi i stranica „Moj dan")
import { Clock } from 'lucide-react'
import { useOdbrojavanje } from '../pokret'
import { decimaleZa, formatirajBroj, kadaJe, ocjenaPremaEu } from '../formati'
import OcjenaEu from './OcjenaEu'

// Poređenje sa prosjekom EU (prag ±10 % kao na mapi), uz ikonicu i riječ (ne samo bojom)
// udio: za OIE u struji se ne piše „51,9 % iznad" (procenat od procenta), samo ocjena; prosjek EU je u natpisu
export function PoredjenjeSaEu({ vrijednost, eu, veceJeBolje, udio = false }) {
  if (!eu) return <span className="sporedno">nema prosjeka EU</span>
  return <OcjenaEu razlikaPosto={((vrijednost - eu) / Math.abs(eu)) * 100} ocjena={ocjenaPremaEu(vrijednost, eu, veceJeBolje)} udio={udio} />
}

export function VelikaBrojka({ vrijednost, jedinica, decimale = null }) {
  const prikaz = useOdbrojavanje(vrijednost)
  return (
    <div className="velika-brojka">
      <span className="broj">{formatirajBroj(prikaz, '', decimale ?? decimaleZa(vrijednost))}</span>
      <span className="jedinica">{jedinica}</span>
    </div>
  )
}

// Stariji podatak (posljednji sat završen prije više od 3 h): informacija (ne greška), sa vremenom posljednjih
// potpunih podataka po lokalnom vremenu
export function StarijiPodatak({ vrijeme, zona, napomena }) {
  return (
    <p className="napomena-info">
      <Clock size={15} strokeWidth={2} aria-hidden="true" />
      <span>Posljednji potpuni podaci: <strong>{kadaJe(vrijeme, zona)}</strong>. {napomena}</span>
    </p>
  )
}
