// Podnožje sa izvorima podataka koje aplikacija trenutno koristi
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
        <div className="podnozje-izvori">
          Izvori podataka: Our World in Data · Eurostat · Svjetska banka · ENTSO-E (struja uživo) · NESO (struja, Velika Britanija, CC BY 4.0) · Energinet (struja, Danska, CC BY 4.0) · Open-Meteo / CAMS (vazduh, model) · WAQI i Agencija za zaštitu životne sredine CG (mjerenja vazduha) · EEA (dnevni ritam vazduha) · Natural Earth (granice država).
          <br />
          Vijesti (RSS, naslov, kratak opis i link ka originalu): {IZVORI_VIJESTI.join(' · ')}.
        </div>
      </div>
    </footer>
  )
}
