import { Link } from 'react-router-dom'
import { Clock } from 'lucide-react'
import Pojava from '../komponente/Pojava'

// Prazna stranica za dio aplikacije koji još nije napravljen
export default function StranicaUskoro({ natpis, naslov, opis, bezOznake = false }) {
  return (
    <section className="stranica-uskoro">
      <Pojava className="naslov-stranice">
        <div className="natpis">{natpis}</div>
        <h1>{naslov}</h1>
      </Pojava>
      <Pojava red={1} className="kartica uskoro-kartica">
        {!bezOznake && (
          <span className="oznaka oznaka-akcenat">
            <Clock size={14} strokeWidth={2} aria-hidden="true" /> uskoro
          </span>
        )}
        <p>{opis}</p>
        {!bezOznake && <p className="sporedno">Ovaj dio aplikacije je u izradi.</p>}
        <Link to="/" className="dugme dugme-glavno">Nazad na početnu</Link>
      </Pojava>
    </section>
  )
}
