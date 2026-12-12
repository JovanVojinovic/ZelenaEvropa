// Početna stranica (D5): naslov, dva ulaza (Mapa, Moj dan), tri brojke, animirana mapa i tri kartice-ulaza.
// Sve osim bojenja mape se prikazuje odmah, bez čekanja backenda.
import { Link, Navigate, useLocation } from 'react-router-dom'
import { ArrowRight, Map, Puzzle, Sun } from 'lucide-react'
import MapaPocetne from '../komponente/MapaPocetne'
import { adresaMapeIzStare } from '../staraAdresa'

// Brojke ispod naslova: 41 država i 8 prikaza koje korisnik bira na mapi: 4 godišnja pokazatelja (na_mapi u
// /api/pokazatelji), „Put do 2030" i 3 uživo (OIE u struji, intenzitet, vazduh). Ostali godišnji pokazatelji se
// koriste u zagonetki i nisu na mapi, pa se ne broje. Konstante, da se početna ne bi čekala na backend.
const BROJKE = [
  { broj: '41', opis: 'država' },
  { broj: '8', opis: 'pokazatelja na mapi', title: '4 godišnja pokazatelja, Put do 2030 i 3 pokazatelja uživo' },
  { broj: 'svaki sat', opis: 'struja i vazduh uživo' },
]

const ULAZI = [
  { do: '/mapa', ikona: Map, naslov: 'Mapa Evrope', opis: 'Uporedi 41 državu, pogledaj trend i Put do 2030.' },
  { do: '/moj-dan', ikona: Sun, naslov: 'Moj dan', opis: 'Struja u tvojoj državi i vazduh u tvom gradu, sat po sat.' },
  // Zagonetka još nije gotova: kartica vodi na postojeću stranicu („uskoro")
  { do: '/zagonetka', ikona: Puzzle, naslov: 'Pogodi državu', opis: 'Nova zagonetka svakog dana, šest pokušaja.' },
]

export default function StranicaPocetna() {
  // Stari linkovi na mapu (/?drzava=MNE&rezim=sada) vode na /mapa sa istim parametrima
  const { search } = useLocation()
  const staraAdresa = adresaMapeIzStare(search)
  if (staraAdresa) return <Navigate to={staraAdresa} replace />

  return (
    <div className="pocetna">
      <section className="pocetna-prvi">
        <div className="pocetna-tekst">
          <div className="natpis">Zelena agenda · 41 evropska država</div>
          <h1>Gdje je tvoja država na putu ka zelenoj Evropi?</h1>
          {/* &nbsp; iza „u": jednoslovni predlog ne ostaje sam na kraju reda */}
          <p className="pocetna-uvod">
            Uporedi emisije, obnovljive izvore, otpad i vazduh. Pogledaj koliko je struja čista baš sada,
            a u&nbsp;dnevnoj zagonetki pogodi državu istražujući mapu.
          </p>
          <div className="pocetna-dugmad">
            <Link to="/mapa" className="dugme dugme-glavno dugme-veliko">
              Otvori mapu <ArrowRight size={18} strokeWidth={2} aria-hidden="true" />
            </Link>
            <Link to="/moj-dan" className="dugme dugme-obrubljeno dugme-veliko">Moj dan</Link>
          </div>
          <dl className="pocetna-brojke">
            {BROJKE.map((b) => (
              <div key={b.opis} title={b.title}>
                <dt>{b.broj}</dt>
                <dd>{b.opis}</dd>
              </div>
            ))}
          </dl>
        </div>
        <MapaPocetne />
      </section>

      <nav className="pocetna-ulazi" aria-label="Glavni dijelovi aplikacije">
        {ULAZI.map(({ do: adresa, ikona: Ikona, naslov, opis }) => (
          <Link key={adresa} to={adresa} className="kartica ulaz">
            <span className="blok-ikona"><Ikona size={18} strokeWidth={2} aria-hidden="true" /></span>
            <span className="ulaz-tekst">
              <strong>{naslov}</strong>
              <span className="sporedno">{opis}</span>
            </span>
            <ArrowRight className="ulaz-strelica" size={18} strokeWidth={2} aria-hidden="true" />
          </Link>
        ))}
      </nav>
    </div>
  )
}
