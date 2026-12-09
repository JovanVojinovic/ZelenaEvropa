// Dugme „Kako računamo?" (ⓘ): izvori, metode i ograničenja se ne brišu, samo se ne prikazuju odmah (D4).
// Pristupačno: obično dugme sa aria-expanded i aria-controls; sadržaj je u DOM-u i kad je skriven (atribut hidden).
import { useId, useState } from 'react'
import { ChevronDown, Info } from 'lucide-react'

export default function KakoRacunamo({ naslov = 'Kako računamo?', children }) {
  const [otvoreno, setOtvoreno] = useState(false)
  const id = useId()
  return (
    <div className="kako-racunamo">
      <button type="button" className="dugme-kako" aria-expanded={otvoreno} aria-controls={id}
        onClick={() => setOtvoreno((o) => !o)}>
        <Info size={15} strokeWidth={2} aria-hidden="true" />
        {otvoreno ? 'Sakrij objašnjenje' : naslov}
        <ChevronDown className="strelica-kako" size={15} strokeWidth={2} aria-hidden="true" />
      </button>
      <div id={id} className="kako-tekst" hidden={!otvoreno}>
        {children}
      </div>
    </div>
  )
}
