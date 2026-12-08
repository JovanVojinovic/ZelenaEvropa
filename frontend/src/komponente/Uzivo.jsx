// Zajednički dijelovi prikaza podataka uživo (panel „Sada" na mapi i stranica „Moj dan")
import { Check, Clock, X } from 'lucide-react'
import { useOdbrojavanje } from '../pokret'
import { decimaleZa, formatirajBroj, formatirajProcenat, kadaJe, prednostNadEu } from '../formati'

// "23 % niže od prosjeka EU", uz ikonicu i riječ bolje/lošije (ne samo bojom)
export function PoredjenjeSaEu({ vrijednost, eu, veceJeBolje }) {
  const prednost = prednostNadEu(vrijednost, eu, veceJeBolje)
  if (prednost === null) return <span className="sporedno">nema prosjeka EU</span>
  const iznad = vrijednost > eu
  const iznos = formatirajProcenat(Math.abs(((vrijednost - eu) / eu) * 100)).replace('+', '')
  const bolje = Math.abs(prednost) < 0.5 ? null : prednost > 0
  return (
    <span className={`ocjena ${bolje === true ? 'bolje' : bolje === false ? 'losije' : ''}`}>
      {bolje === null ? 'jednako prosjeku' : `${iznos} ${iznad ? 'iznad' : 'ispod'}`}
      {bolje !== null && (
        <span className="ocjena-oznaka">
          {bolje ? <Check size={14} strokeWidth={2.5} aria-hidden="true" /> : <X size={14} strokeWidth={2.5} aria-hidden="true" />}
          {bolje ? 'bolje' : 'lošije'}
        </span>
      )}
    </span>
  )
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

// Država kasni: informacija (ne greška), sa vremenom posljednjih potpunih podataka po lokalnom vremenu
export function Kasnjenje({ vrijeme, zona, napomena }) {
  return (
    <p className="napomena-info">
      <Clock size={15} strokeWidth={2} aria-hidden="true" />
      <span>Posljednji potpuni podaci: <strong>{kadaJe(vrijeme, zona)}</strong>. {napomena}</span>
    </p>
  )
}
