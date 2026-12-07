import { formatirajBroj, KLASE } from '../formati'

export default function Legenda({ podaci }) {
  const { pokazatelj, prosjek_eu: eu, vrijednosti } = podaci
  const godine = vrijednosti.map((v) => v.godina)
  const najstarija = Math.min(...godine)
  const najnovija = Math.max(...godine)

  return (
    <div className="legenda">
      <p className="legenda-naslov">
        <strong>{pokazatelj.naziv}</strong>
        <span className="sporedno"> · {pokazatelj.jedinica} · {pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'}</span>
      </p>
      <ul>
        {KLASE.map((k) => (
          <li key={k.kljuc}>
            <span className="kvadrat" style={{ background: `var(${k.boja})` }} />
            {k.naziv}
          </li>
        ))}
        <li>
          <span className="kvadrat bez-podatka" />
          nema podatka
        </li>
      </ul>
      <p className="izvor">
        {eu && <>Prosjek EU (EU27): <strong>{formatirajBroj(eu.vrijednost, pokazatelj.jedinica)}</strong> ({eu.godina}). </>}
        Za svaku državu posljednja dostupna godina
        {najstarija === najnovija ? ` (${najnovija})` : ` (${najstarija}–${najnovija})`}.
        <br />
        Izvor: {pokazatelj.izvor}.
      </p>
    </div>
  )
}
