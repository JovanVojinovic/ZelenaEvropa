import { STATUSI_PUTA } from '../tekstovi'

// Legenda za režim mape „Put do 2030": svaki status bojom i tekstom, uz broj država
export default function LegendaPuta({ podaci }) {
  const broj = {}
  podaci.drzave.forEach((d) => { broj[d.status] = (broj[d.status] ?? 0) + 1 })

  return (
    <div className="legenda">
      <p className="legenda-naslov">
        <strong>Put do 2030</strong>
        <span className="sporedno"> · udio OIE u bruto finalnoj potrošnji energije naspram cilja za 2030.</span>
      </p>
      <ul>
        {Object.entries(STATUSI_PUTA).filter(([k]) => broj[k]).map(([k, s]) => (
          <li key={k} title={s.opis}>
            <span className={`kvadrat ${s.boja ? '' : 'bez-podatka'}`} style={s.boja ? { background: `var(${s.boja})` } : undefined} />
            {s.naziv} ({broj[k]})
          </li>
        ))}
      </ul>
      <p className="izvor">
        {podaci.pretpostavka}
        <br />
        Ciljevi: ugovorne strane Energetske zajednice imaju pojedinačne ciljeve (Odluka Ministarskog savjeta
        Energetske zajednice 2022/02/MC-EnC); članice EU se porede sa zajedničkim ciljem EU od 42,5 %
        (Direktiva (EU) 2023/2413), koji važi za EU kao cjelinu, a ne posebno za svaku državu.
        <br />
        Izvor podataka: {podaci.pokazatelj.izvor}.
      </p>
    </div>
  )
}
