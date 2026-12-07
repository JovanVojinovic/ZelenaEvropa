// Podnožje sa izvorima podataka koje aplikacija trenutno koristi
export default function Podnozje() {
  return (
    <footer className="podnozje">
      <div className="podnozje-unutra">
        <div>
          <div className="podnozje-naziv">Zelena Evropa</div>
          <div>Projekat iz predmeta Savremene tehnologije (UDG)</div>
        </div>
        <div className="podnozje-izvori">
          Izvori podataka: Our World in Data · Eurostat · Svjetska banka · Natural Earth (granice država).
        </div>
      </div>
    </footer>
  )
}
