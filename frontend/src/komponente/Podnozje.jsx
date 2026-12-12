// Podnožje: naziv projekta i dugme „Izvori podataka ⓘ"; spisak izvora koje aplikacija koristi je u prozorčiću (Izvori.jsx)
import Izvori from './Izvori'

// Izvori vijesti kao u data/rss_izvori.csv (test testovi/podnozje.test.js provjerava da su svi tu)
export const IZVORI_VIJESTI = [
  'Balkan Green Energy News (engleski i srpski)', 'Evropska komisija', 'EEA', 'Euractiv', 'Vijesti',
  'Green Home', 'Agencija za zaštitu životne sredine', 'Ozon',
]

export default function Podnozje() {
  return (
    <footer className="podnozje">
      <div className="podnozje-unutra">
        <div>
          <div className="podnozje-naziv">Zelena Evropa</div>
          <div>Projekat iz predmeta Savremene tehnologije (UDG)</div>
        </div>
        <Izvori naslov="Izvori podataka" naslovProzora="Izvori podataka i vijesti">
          <p><b>Godišnji podaci:</b> Our World in Data · Eurostat · Svjetska banka.</p>
          <p>
            <b>Struja uživo:</b> ENTSO-E · NESO (Velika Britanija, CC BY 4.0) · Energinet (Danska, CC BY 4.0).
          </p>
          <p>
            <b>Vazduh:</b> Open-Meteo / CAMS (model) · WAQI i Agencija za zaštitu životne sredine CG (mjerenja) · EEA
            (dnevni ritam).
          </p>
          <p><b>Granice država:</b> Natural Earth.</p>
          <p><b>Vijesti</b> (RSS: naslov, kratak opis i link ka originalu): {IZVORI_VIJESTI.join(' · ')}.</p>
        </Izvori>
      </div>
    </footer>
  )
}
