import { decimaleZaKolonu, formatirajBroj, godinaTxt } from '../formati'
import { STATUSI_PUTA, VRSTE_CILJA } from '../tekstovi'

// Redosljed u tabeli: prvo države koje su najbliže cilju po statusu
const REDOSLJED = ['ispunila', 'na_putu', 'blizu_cilja', 'kasni', 'nazaduje', 'premalo_podataka', 'nema_podatka', 'nema_cilja']

export default function TabelaPuta({ podaci, naKlik }) {
  const decimale = decimaleZaKolonu(podaci.drzave.map((d) => d.posljednja_vrijednost))
  const decimaleCilja = decimaleZaKolonu(podaci.drzave.map((d) => d.cilj))
  const redovi = [...podaci.drzave].sort((a, b) =>
    REDOSLJED.indexOf(a.status) - REDOSLJED.indexOf(b.status) || a.naziv.localeCompare(b.naziv, 'sr-Latn'))
  return (
    <table className="tabela">
      <thead>
        <tr>
          <th>Država</th>
          <th>Status</th>
          <th className="broj">Udio OIE (%)</th>
          <th className="broj">Cilj 2030 (%) i vrsta</th>
          <th>Tempo udjela (od posljednjih do 10 godina)</th>
        </tr>
      </thead>
      <tbody>
        {redovi.map((d) => (
          <tr key={d.iso3} onClick={() => naKlik(d.iso3)} className="klikabilno">
            <td>{d.naziv}</td>
            <td>{STATUSI_PUTA[d.status]?.naziv ?? d.status}</td>
            <td className="broj">
              {d.posljednja_vrijednost !== null ? `${formatirajBroj(d.posljednja_vrijednost, '', decimale)} (${godinaTxt(d.posljednja_godina)})` : '–'}
            </td>
            <td className="broj">
              {d.cilj !== null ? `${formatirajBroj(d.cilj, '', decimaleCilja)} (${VRSTE_CILJA[d.vrsta_cilja]?.kratko ?? d.vrsta_cilja})` : '–'}
            </td>
            <td>{d.osnova_kratko ?? '–'}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
