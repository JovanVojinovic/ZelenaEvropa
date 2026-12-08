import { formatirajBroj, KLASE } from '../formati'

// Kratki nazivi klasa za malu legendu na mapi (puni opis je u title, za prelaz mišem)
const KRATKO = {
  mnogo_bolje: 'mnogo bolje (> 30 %)',
  bolje: 'bolje (10–30 %)',
  blizu: 'blizu prosjeka (± 10 %)',
  losije: 'lošije (10–30 %)',
  mnogo_losije: 'mnogo lošije (> 30 %)',
}

// Mala legenda u donjem lijevom uglu mape
export default function Legenda({ podaci }) {
  const { pokazatelj } = podaci
  return (
    <div className="legenda-kartica" aria-label={`Legenda: ${pokazatelj.naziv}`}>
      <p className="legenda-naslov">
        <strong>{pokazatelj.naziv}</strong>
        <span className="sporedno">
          naspram prosjeka EU · {pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'}
        </span>
      </p>
      <ul>
        {KLASE.map((k) => (
          <li key={k.kljuc} title={k.naziv}>
            <span className="kvadrat" style={{ background: `var(${k.boja})` }} />
            {KRATKO[k.kljuc]}
          </li>
        ))}
        <li>
          <span className="kvadrat bez-podatka" />
          nema podatka
        </li>
      </ul>
    </div>
  )
}

// Sitan red ispod mape: prosjek EU, godine i izvor
export function OpisMape({ podaci }) {
  const { pokazatelj, prosjek_eu: eu, vrijednosti } = podaci
  const godine = vrijednosti.map((v) => v.godina)
  const najstarija = Math.min(...godine)
  const najnovija = Math.max(...godine)
  return (
    <>
      {eu && <>Prosjek EU (EU27): <strong>{formatirajBroj(eu.vrijednost, pokazatelj.jedinica)}</strong> ({eu.godina}). </>}
      Za svaku državu posljednja dostupna godina
      {najstarija === najnovija ? ` (${najnovija})` : ` (${najstarija}–${najnovija})`}. Izvor: {pokazatelj.izvor}.
    </>
  )
}
