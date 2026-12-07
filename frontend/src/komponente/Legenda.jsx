import { formatirajBroj, KLASE } from '../formati'

export default function Legenda({ podaci }) {
  const { pokazatelj, prosjek_eu: eu, vrijednosti } = podaci
  const godine = vrijednosti.map((v) => v.godina)
  const najstarija = Math.min(...godine)
  const najnovija = Math.max(...godine)

  return (
    <div className="legenda">
      <p className="legenda-naslov">
        <strong>{pokazatelj.naziv}</strong> ({pokazatelj.jedinica}) ·{' '}
        {pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'}
      </p>
      <ul>
        {KLASE.map((k) => (
          <li key={k.kljuc}>
            <span className="kvadrat" style={{ background: k.boja }} />
            {k.naziv}
          </li>
        ))}
        <li>
          <span className="kvadrat bez-podatka" />
          nema podatka
        </li>
      </ul>
      <p className="izvor">
        {eu && <>Prosjek EU (EU27): {formatirajBroj(eu.vrijednost, pokazatelj.jedinica)} ({eu.godina}). </>}
        Za svaku državu posljednja dostupna godina
        {najstarija === najnovija ? ` (${najnovija})` : ` (${najstarija}–${najnovija})`}.
        <br />
        Izvor: {pokazatelj.izvor}.
      </p>
    </div>
  )
}
